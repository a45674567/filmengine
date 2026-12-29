"""Compare density error and CPU cost against the exact public-profile renderer."""
import argparse
import hashlib
import json
import time
from pathlib import Path

import numpy as np

from camera import SCENES, load, prepare
from engine import ROOT, ScannerLUT, render
from nemo_preview import PATCH, PROFILE, patches, load_model, predict
from scan_qc import write_csv


def compare(reference, approx):
    delta = np.log10(reference) - np.log10(approx)
    if not np.isfinite(delta).all():
        raise ValueError("Non-finite prediction")
    error = abs(delta)
    return dict(bias_D=delta.mean(), mae_D=error.mean(), p95_D=np.percentile(error, 95),
                max_D=error.max())


def trial(name, data, model, profile, lut):
    # Rotate order. Warm each method before collecting per-patch wall times.
    methods = dict(exact=lambda a: render(a, profile, grain=False),
                   lut=lambda a: render(a, profile, grain=False, scanner_lut=lut),
                   fno=lambda a: predict(model, a))
    rows = []
    for method in methods.values():
        method(data[0])
    for i, a in enumerate(data):
        outputs, times = {}, {}
        for j in range(3):
            key = list(methods)[(i+j) % 3]
            start = time.perf_counter()
            outputs[key] = methods[key](a)
            times[key] = (time.perf_counter()-start)*1000
        for key in methods:
            rows.append(dict(source=name, patch=i, method=key, ms=times[key],
                             **compare(outputs["exact"], outputs[key])))
    return rows


def sample(raw):
    h, w = raw.shape[:2]
    for y in range(1, 8, 2):
        for x in range(1, 8, 2):
            i, j = y*h//8-PATCH//2, x*w//8-PATCH//2
            yield raw[i:i+PATCH, j:j+PATCH]


def benchmark(weights, output, gold=None):
    model = load_model(weights)
    profile = dict(np.load(PROFILE))
    start = time.perf_counter()
    lut = ScannerLUT(profile)
    build_ms = (time.perf_counter()-start)*1000
    rows = trial("synthetic", list(patches(8219, 48)), model, profile, lut)
    frames = []
    if gold:
        manifest = json.loads((ROOT/"sources/manifest.json").read_text())
        with gold.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != manifest["gold.zip"]["sha256"]:
                raise ValueError("Use the pinned DhaliwalX Gold 200 archive")
        for index, (number, name) in enumerate(SCENES.items()):
            rgb, clip, inv, _ = load(gold, number)
            _, layers, stats = prepare(rgb, inv, 3072, 0, 5500)
            del rgb, clip, _
            rows += trial(name, list(sample(layers)), model, profile, lut)
            scans, elapsed = {}, {}
            for key in (("exact","lut") if index%2 == 0 else ("lut","exact")):
                start = time.perf_counter()
                scans[key] = render(layers, profile, seed=5219+index, grain=True,
                                    scanner_lut=lut if key=="lut" else None)
                elapsed[key] = time.perf_counter()-start
            frames.append(dict(scene=name, seed=5219+index, gain=stats["gain"],
                               exact_s=elapsed["exact"], lut_s=elapsed["lut"],
                               **compare(scans["exact"], scans["lut"])))
            del scans, layers
            print(frames[-1], flush=True)
    output.mkdir(parents=True, exist_ok=True)
    write_csv(output/"patches.csv", rows)
    if frames:
        write_csv(output/"frames.csv", frames)
    summary = []
    for source in dict.fromkeys(row["source"] for row in rows):
        for method in ("exact","lut","fno"):
            group = [r for r in rows if r["source"]==source and r["method"]==method]
            ms = [r["ms"] for r in group]
            worst = max(r["p95_D"] for r in group)
            summary.append(dict(source=source, method=method, patches=len(group),
                                median_ms=np.median(ms), p95_ms=np.percentile(ms,95),
                                mae_D=np.mean([r["mae_D"] for r in group]), worst_patch_p95_D=worst,
                                within_0_005_D=worst<=.005))
    write_csv(output/"summary.csv", summary)
    print("LUT setup ms",build_ms)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("weights", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--gold", type=Path)
    args = parser.parse_args()
    benchmark(**vars(args))
