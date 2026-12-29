"""Measure held-out geometric agreement of delivered film scans and camera frames."""
import argparse
import hashlib
import io
from pathlib import Path
import sys
import zipfile

import cv2 as cv
import numpy as np

from sources import ROOT, verified
sys.path.insert(0, str(ROOT.parents[1] / "film5219"))
from scan_qc import write_csv


def features(x):
    # Limit the cost and report the scale explicitly. Never use previews for noise.
    h, w = x.shape
    scale = min(1, 1920/max(h, w))
    image = cv.resize(x.astype('f'), (round(w*scale), round(h*scale)), interpolation=cv.INTER_AREA)
    low, high = np.percentile(image, [.2, 99.8])
    if high <= low:
        raise ValueError("No usable contrast")
    gray = np.clip((image-low)*(255/(high-low)), 0, 255).astype('uint8')
    gray = cv.createCLAHE(clipLimit=2.).apply(gray)
    key, desc = cv.SIFT_create(nfeatures=5000, contrastThreshold=.02).detectAndCompute(gray, None)
    if len(key) < 2:
        raise ValueError("Too few features")
    return np.array([p.pt for p in key]), desc, np.array(gray.shape[::-1]), w/gray.shape[1]


def matches(a, b):
    def ratio(src, dst):
        return {m.queryIdx: m.trainIdx for m, n in cv.BFMatcher().knnMatch(src, dst, k=2)
                if m.distance < .75*n.distance}
    rev = ratio(b[1], a[1])
    pairs = [(i, j) for i, j in ratio(a[1], b[1]).items() if rev.get(j) == i]
    # SIFT can return multiple orientations for the same landmark.
    seen_a, seen_b, points = set(), set(), []
    for i, j in pairs:
        p, q = tuple(a[0][i]), tuple(b[0][j])
        if p not in seen_a and q not in seen_b:
            seen_a.add(p)
            seen_b.add(q)
            points.append([p, q])
    return np.array(points).reshape(-1, 2, 2)


def score(group, source, target, pairs, size, scale):
    p, q = pairs[:, 0], pairs[:, 1]
    cells = np.floor(4*q/size).astype(int)
    held = cells.sum(axis=1) % 2 == 1
    fit = ~held
    row = dict(group=group, source=source, reference=target, width=size[0], height=size[1],
               native_px_per_work_px=scale, train=int(fit.sum()), held=int(held.sum()),
               train_cells=len(np.unique(cells[fit], axis=0)),
               held_cells=len(np.unique(cells[held], axis=0)), inliers=0,
               median_px='', p95_px='', within_2px='', status='insufficient')
    if fit.sum() < 8 or held.sum() < 5 or min(row['train_cells'], row['held_cells']) < 3:
        return row
    H, mask = cv.findHomography(p[fit], q[fit], cv.RANSAC, 2., maxIters=5000)
    if H is None:
        return row
    row['inliers'] = int(mask.sum())
    if row['inliers'] < 8:
        return row
    proj = cv.perspectiveTransform(p[held, None], H)[:, 0]
    error = np.linalg.norm(proj-q[held], axis=1)
    row.update(median_px=np.median(error), p95_px=np.percentile(error, 95),
               within_2px=int((error <= 2).sum()), status='measured')
    return row


def compare(group, source, target, a, b):
    return score(group, source, target, matches(a, b), b[2], b[3])


def photos():
    def read(name):
        return features(cv.imread(str(verified(name)), cv.IMREAD_GRAYSCALE))
    ref = read('_MG_9631-full.jpg')
    for name in ('PhotoWarehouse-5-dollar-scan.JPG', 'WPS-15-dollar-scan.JPG'):
        yield compare('holdaway', name, 'DSLR', read(name), ref)
    yield compare('perkins', 'Sprintscan', 'PhotoCD', read('psswf.jpg'), read('pcdwf.jpg'))


def cml():
    from compare import frame, charts
    target, *digital = charts
    ref = features(frame(target).mean(2))
    for name in digital:
        yield compare('valvula', name, target, features(frame(name).mean(2)), ref)


def gold(path):
    import rawpy
    from data import manifest
    with path.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != manifest['gold.zip']['sha256']:
            raise ValueError("Unexpected Gold archive")
    with zipfile.ZipFile(path) as archive:
        def green(key):
            name, = [n for n in archive.namelist() if key in n and n.lower().endswith('.arw')]
            with rawpy.imread(io.BytesIO(archive.read(name))) as raw:
                if raw.color_desc != b'RGBG' or not np.array_equal(raw.raw_pattern, [[0, 1], [3, 2]]):
                    raise ValueError("Unexpected CFA")
                v = raw.raw_image_visible
                black = raw.black_level_per_channel
                return (v[::2, 1::2].astype('f') + v[1::2, ::2] - black[1] - black[3]) / 2
        flat = green('clear-base-green')
        for frame, num in [(13, 2715), (17, 2735), (18, 2736)]:
            digital = np.log1p(np.maximum(green(f'UPS0{num}'), 0))
            neg = green(f'frame{frame}-green')
            proxy = -np.log(np.maximum(neg, 1)/np.maximum(flat, 1))
            source = features(digital)
            # The green LED negatives are horizontally mirrored relative to the RAW.
            for group, image in [('gold_original', proxy), ('gold_flipped', proxy[:, ::-1])]:
                yield compare(group, f'UPS0{num}', f'frame{frame}-green', source, features(image))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--cml', action='store_true')
    parser.add_argument('--gold', type=Path)
    args = parser.parse_args()
    cv.setNumThreads(1)
    sys.path.insert(0, str(ROOT.parent))
    if (args.cml or args.gold) and Path.cwd() != ROOT.parent:
        parser.error('Run from validation/ to use the CML or Gold archives')
    args.output.mkdir(exist_ok=True, parents=True)
    jobs = {'photos': photos()}
    if args.cml:
        jobs['cml'] = cml()
    if args.gold:
        jobs['gold'] = gold(args.gold)
    for name, rows in jobs.items():
        write_csv(args.output / (name+'.csv'), list(rows))
