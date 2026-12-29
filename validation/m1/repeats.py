"""Check repeat geometry and measure native DN variation in Dosepy scans."""
import argparse
from pathlib import Path
import sys

import cv2
import numpy as np
import tifffile

from sources import MANIFEST, verified, ROOT
sys.path.insert(0, str(ROOT.parents[1] / "film5219"))
from repeat_qc import repeat_stats
from scan_qc import CHANNELS, write_csv

ROWS = {"film20240620": [94, 187, 282, 377, 470, 573],
        "Film_a_20240711": [125, 220, 315], "Film_b_20240711": [125, 220, 315]}


def read_tiff(name):
    with tifffile.TiffFile(verified(name)) as file:
        page, = file.pages
        tags = page.tags
        if (page.photometric != 2 or tags["ResolutionUnit"].value != 2 or
                any(tags[axis+"Resolution"].value != (75, 1) for axis in "XY")):
            raise ValueError(f"Expected RGB at 75 dpi in {name}")
        pixels = page.asarray()
        if pixels.shape != (*MANIFEST[name]["size"][::-1], 3) or pixels.dtype != np.uint16:
            raise ValueError(f"Unexpected layout in {name}")
        return pixels


def geometry(reference, scan):
    """Match target edges in each half separately. Positive dx is to the right."""
    shifts = []
    scores = []
    for half in np.array_split(np.stack([reference, scan]), 2, axis=1):
        a, b = (half[:, :, 110:785].mean(axis=-1)/65535).astype(np.float32)
        score, matrix = cv2.findTransformECC(a, b, np.eye(2, 3, dtype='f'),
                                            cv2.MOTION_TRANSLATION, (3, 100, 1e-7))
        shifts.append(matrix[:, 2])
        scores.append(score)
    max_shift = np.linalg.norm(shifts, axis=1).max()
    disagreement = np.linalg.norm(shifts[0]-shifts[1])
    if not (min(scores) >= .99 and max_shift <= .25 and disagreement <= .10):
        raise ValueError("Failed same-grid screening. Inspect acquisition before pooling")
    return dict(dx_top=shifts[0][0], dy_top=shifts[0][1], dx_bottom=shifts[1][0],
                dy_bottom=shifts[1][1], min_ecc=min(scores), disagreement_px=disagreement)


def run(output, backend):
    cv2.setNumThreads(1)
    alignment, levels, drift, spectra, covariance = [], [], [], [], []
    for group, centers in ROWS.items():
        names = sorted(n for n, meta in MANIFEST.items() if meta["group"] == group)
        x = np.stack([read_tiff(name) for name in names])
        for name, scan in zip(names[1:], x[1:]):
            alignment.append(dict(reference=names[0], scan=name, **geometry(x[0], scan)))
        for cy in centers:
            # Twelve disjoint native-grid tiles along the interior of each strip.
            tiles = np.stack([x[:, cy-16:cy+16, col:col+32] for col in range(248, 632, 32)], 1)
            s = repeat_stats(tiles, 25.4/75, backend)
            key = dict(group=group, center_y=cy)
            cov = s["covariance"]
            for i, c in enumerate(CHANNELS):
                row = dict(**key, channel=c)
                levels.append(dict(**row, repeats=len(x), mean_DN=s["mean"][i],
                                   rms_DN=np.sqrt(cov[i, i]), drift_range_DN=np.ptp(s["offsets"][:, i]),
                                   pair_min_DN=s["pair_rms"][:, i].min(),
                                   pair_max_DN=s["pair_rms"][:, i].max()))
                for name, delta in zip(names, s["offsets"][:, i]):
                    drift.append(dict(**row, scan=name, offset_DN=delta))
                for f, p in zip(s["frequency"], s["spectrum"][i]):
                    spectra.append(dict(**row, cycles_per_mm=f, power_DN2_mm2=p))
                for j in range(i+1, 3):
                    covariance.append(dict(**key, pair=c+CHANNELS[j], covariance_DN2=cov[i, j],
                                           correlation=cov[i, j]/np.sqrt(cov[i, i]*cov[j, j])))
    output.mkdir(exist_ok=True, parents=True)
    for name, rows in [("alignment", alignment), ("levels", levels), ("offsets", drift),
                       ("spectra", spectra), ("covariance", covariance)]:
        write_csv(output / (name+".csv"), rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backend", choices=["numpy", "physicsnemo"], default="numpy")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run(args.output, args.backend)
