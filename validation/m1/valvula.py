"""Delivered-image variation in consecutive frames of the CML Válvula 5219 take."""
import argparse
from pathlib import Path

import cv2 as cv
import numpy as np
from motion import ROOT, decode, save, unit_vectors
from chart import localize
from scan_qc import radial

START, COUNT = 96, 144
BOX = (110, 108, 560, 392)
ANCHOR = 86552 - 86400
LUMA = np.array([.2126, .7152, .0722])


def rgb(video):
    """Invert BT.709 limited-range coding without clipping out-of-gamut values."""
    y, cb, cr = np.moveaxis(video.astype(float), -1, 0)
    y = (y-64)*(1023/876)
    r = y + (cr-512)*(1.5748*1023/896)
    b = y + (cb-512)*(1.8556*1023/896)
    g = (y-.2126*r-.0722*b)/.7152
    return np.stack([r, g, b], -1)


def crops(frames, centers, offset=(0, 0)):
    tiles = []
    for patch in centers:
        x, y = round(patch['x'])-offset[0], round(patch['y'])-offset[1]
        tiles.append(frames[:, y-16:y+16, x-16:x+16])
    return np.stack(tiles, 1)


def texture_vectors(y):
    # Each patch has a different tone. Match horizontal detail inside patches only.
    return unit_vectors(np.diff(y, axis=-1))


def geometry(y, ref, frames, matches):
    out = []
    for i, plane, corr in zip(frames, y, matches):
        ecc, matrix = cv.findTransformECC(ref, plane, np.eye(2, 3, dtype='f'),
                                         cv.MOTION_TRANSLATION, (3, 100, 1e-6))
        dx, dy = matrix[:, 2]
        if not (ecc >= .98 and np.hypot(dx, dy) <= 3):
            raise ValueError(f'Chart moved or cut at {i}')
        out.append(dict(frame=int(i), dx=dx, dy=dy, ecc=ecc, dpx_detail_r=corr))
    return out


def statistics(patches, backend):
    """One temporal stack per static patch, retaining DC drift separately."""
    records, spectra = [], []
    for j, series in enumerate(patches.transpose(1, 0, 2, 3, 4)):
        mean = series.mean(axis=(1, 2))
        spatial = series - mean[:, None, None]
        residual = spatial - spatial.mean(axis=0)
        pixels = residual.reshape(-1, 3)
        cov = pixels.T @ pixels / ((len(series)-1)*32**2)
        sd = np.sqrt(cov.diagonal())
        corr = cov / np.outer(sd, sd)
        k, power = radial(residual.transpose(0, 3, 1, 2), backend)
        key = dict(patch=j+1, row=j//6+1, col=j%6+1)
        records.append(dict(**key, rg=corr[0, 1], rb=corr[0, 2], gb=corr[1, 2],
                            outside_fraction=np.mean((series < 0) | (series > 1023))))
        for c, channel in enumerate('RGB'):
            records[-1].update({f'mean_{channel}': mean[:, c].mean(),
                                f'sd_of_means_{channel}': mean[:, c].std(ddof=1),
                                f'rms_{channel}': sd[c]})
            for freq, p in zip(k/32, power[:, c].sum(axis=0)/(len(series)-1)):
                spectra.append(dict(**key, channel=channel, cycles_per_pixel=freq, power_code2=p))
    return records, spectra


def score(digital, film, series):
    """Fit once on five neutrals in the DPX. Score only the 18 chromatic tiles."""
    fitted = np.stack([np.polyval(np.polyfit(x[18:], y[18:], 1), x[:18])
                       for x, y in zip(digital.T, film.T)], axis=1)
    before = np.abs(series[:, :18]-digital[:18]).mean(axis=(1, 2))
    after = np.abs(series[:, :18]-fitted).mean(axis=(1, 2))
    return before, after


def run(output, backend):
    if Path.cwd() != ROOT.parent:
        raise ValueError('Run from validation/ to use the CML manifest')
    from compare import frame, charts
    cv.setNumThreads(1)
    frames = np.arange(START, START + COUNT)
    centers, dpx = {}, {}
    for name, bounds in charts.items():
        image = frame(name)
        centers[name] = localize(image, bounds)[:23]
        if min(min(p['min_step'], p['clearance_px']) for p in centers[name]) < 5:
            raise ValueError('Check patch edges and clearance')
        dpx[name] = crops(image[None], centers[name])[0]
    film, *digital = charts
    video = decode('valvula', BOX, START, COUNT, y_only=False)
    tiles = crops(video.transpose(0, 2, 3, 1), centers[film], BOX[:2])
    detail = texture_vectors(tiles[..., 0])
    matches = detail @ texture_vectors((dpx[film] @ LUMA)[None])[0]
    pairs = detail @ detail.T
    if frames[matches.argmax()] != ANCHOR or matches.max() < .95 or np.sum(matches > .95) != 1:
        raise ValueError('Ambiguous film DPX correspondence')
    if pairs[np.triu_indices(COUNT, 1)].max() > .95:
        raise ValueError('Likely duplicated frame')
    checks = geometry(video[:, 0], video[ANCHOR-START, 0], frames, matches)
    del video
    series = rgb(tiles)
    means = series.mean(axis=(2, 3))
    film_means = dpx[film].mean(axis=(1, 2))
    delta = series[ANCHOR-START]-dpx[film]
    info = dict(anchor=ANCHOR, detail_r=matches.max(), other_max_r=np.delete(matches, ANCHOR-START).max(),
                max_pair_r=pairs[np.triu_indices(COUNT, 1)].max(),
                mean_adjacent_r=pairs.diagonal(1).mean(), pixel_mae=np.abs(delta).mean(),
                patch_mean_mae=np.abs(delta.mean(axis=(1, 2))).mean())
    records, spectra = statistics(series, backend)
    clipped_means = series.clip(0, 1023).mean(axis=(2, 3))
    scores = []
    for name in digital:
        before, after = score(dpx[name].mean(axis=(1, 2)), film_means, means)
        cb, ca = score(dpx[name].mean(axis=(1, 2)), film_means, clipped_means)
        for i, b, a, clipped in zip(frames, before, after, ca-cb):
            if i != ANCHOR:
                scores.append(dict(source=name, frame=i, block=(i-START)//24+1,
                                   delivered_mae=b, fixed_affine_mae=a, change=a-b,
                                   clipped_change=clipped))
    for name, rows in [('identity', [info]), ('geometry', checks), ('patches', records),
                       ('spectrum', spectra), ('scores', scores)]:
        save(output, name, rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--backend', choices=['numpy', 'physicsnemo'], default='numpy')
    run(**vars(parser.parse_args()))
