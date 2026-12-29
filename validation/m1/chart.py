"""Localize physical patch boundaries independently on all three Válvula deliveries."""
import sys
from pathlib import Path

import cv2 as cv
import numpy as np

from sources import ROOT
sys.path.insert(0, str(ROOT.parent))
sys.path.insert(0, str(ROOT.parents[1] / "film5219"))
from scan_qc import write_csv


def edges(profile, seed, pitch):
    # Search inside a patch-sized window, with known gradient sign on each side.
    edges, strengths = [], []
    smooth = np.convolve(profile, [1, 2, 1], mode='same')/4
    for sign in (-1, 1):
        candidates = seed + sign*np.arange(round(.30*pitch), round(.59*pitch))
        gradients = -sign*(smooth[candidates+1]-smooth[candidates-1])
        index = gradients.argmax()
        edges.append(candidates[index])
        strengths.append(gradients[index])
    return np.mean(edges), min(strengths), min(abs(seed-np.array(edges)))


def localize(frame, bounds):
    x0, x1, y0, y1 = bounds
    x = frame.mean(axis=2)
    points = []
    for row, v in enumerate(np.rint(4*np.linspace(y0, y1, 4)).astype(int)):
        for col, u in enumerate(np.rint(4*np.linspace(x0, x1, 6)).astype(int)):
            a, dx, mx = edges(x[v-14:v+14].mean(0), u, 4*(x1-x0)/5)
            b, dy, my = edges(x[:, u-14:u+14].mean(1), v, 4*(y1-y0)/3)
            points.append(dict(row=row, col=col, x=a, y=b, min_step=min(dx, dy),
                               clearance_px=min(mx, my)-16))
    return points


def run(output):
    from compare import frame, charts
    ref, *sources = charts
    found, patches, checks = {}, {}, []
    for name, bounds in charts.items():
        image = frame(name)
        found[name] = localize(image, bounds)
        means = []
        for point in found[name]:
            u, v = round(point['x']), round(point['y'])
            means.append(image[v-16:v+16, u-16:u+16].mean(axis=(0, 1)))
        patches[name] = np.array(means)
    rows = []
    for name in sources:
        p, q = [np.array([[r['x'], r['y']] for r in found[n]]) for n in [name, ref]]
        usable = np.array([min(a['min_step'], b['min_step']) >= 5
                           for a, b in zip(found[name], found[ref])])
        fit = np.array([(r['row']+r['col']) % 2 == 0 for r in found[name]])
        if (fit & usable).sum() < 4 or not usable[:18].all():
            raise ValueError('Insufficient well-defined chart edges')
        # Recheck the earlier affine calibration with the weak neutral omitted.
        x, y = patches[name], patches[ref]
        neutral = usable & (np.arange(len(x)) >= 18)
        pred = np.stack([np.polyval(np.polyfit(u[neutral], v[neutral], 1), u[:18])
                         for u, v in zip(x.T, y.T)], -1)
        checks.append(dict(source=name, neutrals=int(neutral.sum()),
                           as_delivered_mae=np.abs(x[:18]-y[:18]).mean(),
                           affine_mae=np.abs(pred-y[:18]).mean()))
        H, _ = cv.findHomography(p[fit & usable], q[fit & usable], 0)
        pred = cv.perspectiveTransform(p[:, None], H)[:, 0]
        for i, (a, b) in enumerate(zip(found[name], found[ref])):
            rows.append(dict(source=name, **a, film_x=b['x'], film_y=b['y'],
                             film_min_step=b['min_step'], film_clearance_px=b['clearance_px'],
                             subset=('train' if fit[i] else 'held') if usable[i] else 'weak',
                             error_px=np.linalg.norm(pred[i]-q[i])))
    output.mkdir(exist_ok=True, parents=True)
    write_csv(output/'chart.csv', rows)
    write_csv(output/'neutral.csv', checks)


if __name__ == '__main__':
    if Path.cwd() != ROOT.parent:
        sys.exit('Run from validation/ with a destination folder')
    run(Path(sys.argv[1]))
