"""Experimental PhysicsNeMo surrogate for the clean 5219 density operator on 48² patches."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter

from engine import ROOT, render

PROFILE = ROOT / "public_5219.npz"
PATCH = 48
SEED = 5219
CONFIG = dict(in_channels=9, out_channels=3, dimension=2, num_fno_layers=2,
              latent_channels=16, num_fno_modes=6, decoder_layers=1,
              decoder_layer_size=24, padding=4, padding_type="reflect", coord_features=False)


def patches(seed, count):
    """Smooth fields, edges, spots and colored texture in relative linear exposure."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[-1:1:complex(PATCH), -1:1:complex(PATCH)]
    for i in range(count):
        base = rng.uniform(-5, 4) + rng.uniform(-2, 2, 3)
        slope = x*rng.normal() + y*rng.normal()
        contrast = rng.uniform(-3, 3, 3) + rng.uniform(-2, 2)
        if i % 4 == 0:
            signal = np.tanh(slope)
        elif i % 4 == 1:
            signal = (slope > rng.uniform(-.5, .5)).astype(float)
        elif i % 4 == 2:
            r2 = (x-rng.uniform(-.8, .8))**2 + (y-rng.uniform(-.8, .8))**2
            signal = np.exp(-r2 / rng.uniform(.001, .25))
        else:
            signal = gaussian_filter(rng.normal(size=x.shape), rng.uniform(.5, 4))
            signal = signal / signal.std()
        ev = base + signal[..., None]*contrast
        ev += rng.normal(size=ev.shape)*rng.uniform(0, .8)
        yield np.exp2(np.clip(ev, -8, 8))


def network():
    import torch
    import torch.nn.functional as F
    from physicsnemo.models.fno import FNO

    class DensityOperator(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.fno = FNO(**CONFIG)

        def forward(self, layers):
            # Average in linear exposure before taking logarithms. Pooling gives
            # the model local spatial context alongside its Fourier channels.
            inputs = [layers]
            for size in (3, 5):
                inputs.append(F.avg_pool2d(layers, size, stride=1, padding=size//2,
                                           count_include_pad=False))
            features = torch.cat(inputs, 1).clamp_min(2.**-8).log2()/4
            return F.softplus(self.fno(features))

    return DensityOperator()


def tensor(x):
    import torch
    return torch.from_numpy(np.ascontiguousarray(np.moveaxis(x, -1, 1), dtype=np.float32))


def train(output, steps=800):
    import torch
    import torch.nn.functional as F
    torch.manual_seed(SEED)
    torch.use_deterministic_algorithms(True)
    profile = dict(np.load(PROFILE))
    layers = np.stack(list(patches(SEED, 256)))
    targets = -np.log10(np.stack([render(a, profile, grain=False) for a in layers]))
    x, y = tensor(layers), tensor(targets)
    model = network()
    optimizer = torch.optim.AdamW(model.parameters(), lr=.004)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, steps, eta_min=.0001)
    for i in range(steps):
        ids = torch.randint(len(x), (8,))
        pred, target = model(x[ids]), y[ids]
        loss = F.smooth_l1_loss(pred, target, beta=.02)
        for dim in (2, 3):
            loss = loss + .2*F.l1_loss(pred.diff(dim=dim), target.diff(dim=dim))
        if not torch.isfinite(loss):
            raise ArithmeticError("Nonfinite training loss")
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        optimizer.step()
        schedule.step()
        if (i+1) % 100 == 0 or i == 0:
            print(i+1, float(loss.detach()), flush=True)
    output.mkdir(parents=True, exist_ok=True)
    metadata = dict(profile_sha256=hashlib.sha256(PROFILE.read_bytes()).hexdigest(),
                    seed=SEED, steps=steps, config=CONFIG, patch=PATCH)
    # Numeric arrays only. Keep experiment weights out of pickle files.
    np.savez_compressed(output/"weights.npz", metadata=json.dumps(metadata),
                        **{k:v.detach().cpu().numpy() for k,v in model.state_dict().items()})


def load_model(checkpoint):
    import torch
    model = network()
    with np.load(checkpoint, allow_pickle=False) as f:
        metadata = json.loads(str(f["metadata"]))
        if (metadata["profile_sha256"] != hashlib.sha256(PROFILE.read_bytes()).hexdigest()
                or metadata["config"] != CONFIG or metadata["patch"] != PATCH):
            raise ValueError("Checkpoint does not match this profile or architecture")
        model.load_state_dict({k:torch.from_numpy(f[k]) for k in f if k != "metadata"})
    return model.eval()


def predict(model, layers):
    """One patch at the training grid and pitch. Return linear scan transmission."""
    import torch
    a = np.asarray(layers)
    if (a.shape != (PATCH, PATCH, 3) or not np.isfinite(a).all()
            or np.any(a < 0) or np.any(a > 256)):
        raise ValueError("Expected one finite 48 x 48 x 3 exposure patch in [0, 256]")
    with torch.inference_mode():
        density = model(tensor(a[None]))[0].numpy().transpose(1, 2, 0)
    if not np.isfinite(density).all():
        raise ArithmeticError("Invalid density")
    return 10.**(-density.astype(float))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    commands.add_parser("train").add_argument("output", type=Path)
    infer = commands.add_parser("predict")
    for key in ("weights", "input", "output"):
        infer.add_argument(key, type=Path)
    args = cli.parse_args()
    if args.command == "train":
        train(args.output)
    else:
        np.save(args.output, predict(load_model(args.weights), np.load(args.input, allow_pickle=False)))
