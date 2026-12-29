"""Measure spatial repeatability and film variation from registered linear scans."""
import argparse
import csv
from pathlib import Path

import numpy as np

CHANNELS = "RGB"


def density(scans, dark, reference, saturation):
    """Convert detector counts to optical density relative to the chosen reference."""
    scans = np.asarray(scans, dtype=np.float64)
    dark = np.asarray(dark, dtype=np.float64)
    reference = np.asarray(reference, dtype=np.float64)
    if scans.ndim != 6 or scans.shape[-1] != 3:
        raise ValueError("Expected [levels, frames, repeats, height, width, RGB]")
    levels, frames, repeats, h, w, _ = scans.shape
    if not levels or min(frames, repeats) < 2 or h != w or h < 16 or h % 2:
        raise ValueError("Use at least two frames and two repeats, even square crops >= 16")
    for field in (dark, reference):
        if field.ndim != 4 or field.shape[0] < 2 or field.shape[1:] != scans.shape[-3:]:
            raise ValueError("Need repeated dark and reference maps matching the scan grid")
    if not np.isfinite(saturation) or saturation <= 0:
        raise ValueError("Invalid detector limit")
    for field in (dark, reference, scans):
        if not np.isfinite(field).all() or np.any(field >= saturation):
            raise ValueError("Nonfinite or saturated samples. Select an unclipped region")
    black = dark.mean(0)
    span = reference.mean(0) - black
    if np.any(span <= 0) or np.any(scans <= black):
        raise ValueError("Nonpositive reference span or corrected signal")
    return -np.log10((scans - black) / span)


def radial(fields, backend):
    """Return annular mean powers, preserving every leading index."""
    if backend == "physicsnemo":
        import torch
        from physicsnemo.metrics.general.power_spectrum import power_spectrum
        with torch.no_grad():
            k, power = power_spectrum(torch.from_numpy(np.ascontiguousarray(fields)))
        return k.numpy(), power.numpy().astype(float)
    if backend != "numpy":
        raise ValueError("Unknown spectrum backend")
    n = fields.shape[-1]
    # Match PhysicsNeMo 2.3.0's integer-radius histogram, including corner bins.
    k = np.arange(n) - n // 2
    radius = np.hypot(k[:, None], k).astype(np.float32)
    bins = n // 2 - 1
    stop = radius.max() + np.float32(1)
    groups = (radius * bins // stop).astype(int).ravel()
    counts = np.bincount(groups, minlength=bins)
    fft = np.fft.fft2(fields, norm="ortho")
    power = np.fft.fftshift(abs(fft)**2, axes=(-2, -1))
    means = [np.bincount(groups, weights=x) / counts for x in power.reshape(-1, n*n)]
    return (np.arange(bins) + .5) * stop / bins, np.array(means).reshape(*fields.shape[:-2], bins)


def components(d, backend):
    """Nested variance components in D². Remove each crop's DC before analysis."""
    frames, repeats = d.shape[:2]
    d = d.transpose(0, 1, 4, 2, 3)
    d = d - d.mean((-2, -1), keepdims=True)
    mean_frame = d.mean(1)
    within = d - mean_frame[:, None]
    between = mean_frame - mean_frame.mean(0)
    fields = np.concatenate([within.reshape(-1, *within.shape[2:]), between])
    k, power = radial(fields, backend)

    def separate(values):
        scanner = values[:-frames].sum(0) / (frames * (repeats - 1))
        film = values[-frames:].sum(0) / (frames - 1) - scanner / repeats
        return scanner, film

    return k, separate(power), separate((fields**2).mean((-2, -1)))


def analyze(scans, dark, reference, saturation, pitch_um, backend="physicsnemo"):
    if not np.isfinite(pitch_um) or pitch_um <= 0:
        raise ValueError("Pixel pitch must be positive")
    d = density(scans, dark, reference, saturation)
    summary, bands = [], []
    for level, data in enumerate(d):
        k, (read, film), (read_var, film_var) = components(data, backend)
        mm = float(pitch_um) / 1000
        freq = k / (data.shape[-2] * mm)
        for j, channel in enumerate(CHANNELS):
            summary.append(dict(level=level, channel=channel, mean_D=data[..., j].mean(),
                                scanner_rms_D=np.sqrt(read_var[j]), film_variance_D2=film_var[j],
                                negative_bins=int((film[j] < 0).sum())))
            for f, s, g in zip(freq, read[j], film[j]):
                bands.append(dict(level=level, channel=channel, cycles_per_mm=f,
                                  scanner_D2_mm2=s*mm**2, film_D2_mm2=g*mm**2))
    return summary, bands


def write_csv(path, rows):
    with path.open("w") as stream:
        writer = csv.DictWriter(stream, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def fixture(size=64, frames=8, repeats=3, seed=5219):
    """Simulated independent negatives with known scanner variation for a recovery test."""
    from engine import ROOT, render
    profile = dict(np.load(ROOT / "public_5219.npz"))
    rng = np.random.default_rng(seed)
    offsets = rng.normal(1000., 10., (size, size, 3))
    span = rng.uniform(46000., 48000., offsets.shape)
    noise = np.array([.001, .0015, .002])
    truth = np.array([[render(np.full(offsets.shape, 2.**ev), profile,
                              seed=seed+level*frames+i) for i in range(frames)]
                      for level, ev in enumerate((-4, 0, 3))])
    read = rng.normal(size=(3, frames, repeats, *offsets.shape))*noise
    scans = offsets + span * truth[:, :, None] * 10**(-read)
    refs = rng.normal(size=(2, repeats, *offsets.shape)) * .5
    return dict(scans=scans, dark=offsets+refs[0], reference=offsets+span+refs[1],
                saturation=65535., pitch_um=8.), -np.log10(truth), noise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", type=Path)
    source.add_argument("--synthetic", action="store_true")
    parser.add_argument("output", type=Path)
    parser.add_argument("--backend", choices=["physicsnemo", "numpy"], default="physicsnemo")
    opts = parser.parse_args()
    if opts.synthetic:
        inputs, truth, noise = fixture()
    else:
        with np.load(opts.input, allow_pickle=False) as files:
            inputs = {key: files[key] for key in ("scans", "dark", "reference")}
            for key in ("saturation", "pitch_um"):
                inputs[key] = files[key].item()
    summary, bands = analyze(**inputs, backend=opts.backend)
    if opts.synthetic:
        centered = truth - truth.mean((2, 3), keepdims=True)
        expected = centered.var(1, ddof=1).mean((1, 2))
        for row in summary:
            j = CHANNELS.index(row["channel"])
            row.update(injected_rms_D=noise[j], true_film_variance_D2=expected[row["level"], j])
    opts.output.mkdir(parents=True, exist_ok=True)
    write_csv(opts.output / "levels.csv", summary)
    write_csv(opts.output / "spectra.csv", bands)


if __name__ == "__main__":
    main()
