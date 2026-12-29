"""Detect reuse of one 16 mm grain take across two public deliveries."""
import argparse
from pathlib import Path

import cv2 as cv
import numpy as np
from motion import decode, save, unit_vectors


def identify(reference, candidates):
    sim = unit_vectors(reference) @ unit_vectors(candidates).T
    ids = np.arange(len(sim))
    matched = sim.diagonal().copy()
    best = sim.argmax(1)
    sim[ids, ids] = -np.inf
    return best, matched, sim.max(1)


def run(output):
    cv.setNumThreads(1)
    hd = decode('plate_hd', (840, 420, 240, 240), 0, 240)
    native = decode('plate_4k', (1792, 896, 512, 512), 0, 240)
    reduced = np.stack([cv.resize(p, (240, 240), interpolation=cv.INTER_AREA) for p in native])
    best, matched, wrong = identify(hd, reduced)
    save(output, 'delivery', [
        dict(frame=i, closest_4k=int(best[i]), matched_r=matched[i], other_max_r=wrong[i],
             native_rms=native[i].std(), area_rms=reduced[i].std(), hd_rms=hd[i].std(),
             difference_rms=(hd[i]-reduced[i]).std()) for i in range(len(hd))])
    summary = []
    for name, x in [('native', native), ('area', reduced), ('hd', hd)]:
        norm = unit_vectors(x)
        corr = norm @ norm.T
        pairs = corr[np.triu_indices(len(x), 1)]
        summary.append(dict(grid=name, frames=len(x), size=x.shape[1], mean=x.mean(dtype=float),
                            mean_spatial_rms=x.std(axis=(1, 2)).mean(),
                            sd_of_means=x.mean(axis=(1, 2)).std(ddof=1),
                            mean_adjacent_r=corr.diagonal(1).mean(),
                            min_pair_r=pairs.min(), max_pair_r=pairs.max()))
    save(output, 'grids', summary)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    run(parser.parse_args().output)
