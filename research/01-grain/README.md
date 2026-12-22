# 01 · Grain formation and optical sampling

[Roadmap](../../README.md) / [Research library](../) / [Methods and reproduction](../../validation/m0/) / [Result tables](../../validation/m0/results_m0/)

## Milestone 0 decision

**The FP64 CPU reference passes the six numerical criteria.** The experiment covers opaque disks and truncated Gaussian optical depths with peaks 1 and 2.72356. Each uses fixed unit radii and clamped log-normal radii. The four density levels are 0.2, 1, 2 and 3. A separate [metamer experiment](../../film5219/metamers.csv) addresses the brief’s question beyond grain.

Use these results to test future implementations. The original standalone reference was unavailable, so this work independently implements the equations. No GPU hardware was available for shader validation. The [physical calibration study](../08-statistics/) still needs measured film and repeat scans.

| Criterion | Evidence | Result |
|---|---|---|
| Mean density | [1,532,640 independent fields](../../validation/m0/results_m0/moments.csv) | 24/24 inside ±0.005 D. Worst bound 0.003107 D. |
| Transmission variance | [Point statistics](../../validation/m0/results_m0/moments.csv) | 24/24 inside ±2%. Worst bound 1.577%. |
| Radial noise power | [16 bands per case](../../validation/m0/results_m0/spatial.csv) | 96/96 inside ±5% at D = 1. Worst bound 2.191%. |
| Grid position | [Paired translations](../../validation/m0/results_m0/moments.csv) and [tile boundaries](../../validation/m0/results_m0/seams.csv) | 24/24 inside ±0.002 D. Worst bound 0.000406 D. All 12 assemblies were bitwise exact. |
| Aperture and resolution | [First run](../../validation/m0/results_m0/spatial.csv) and [independent replication](../../validation/m0/results_m0/confirmation.csv) | 29/30 initial apertures passed. The repeat resolved the remaining interval. All 96 folded-spectrum checks passed. |
| Reproducibility | [Thread and backend replay](../../validation/m0/results_m0/replay.csv) | 192 fields repeated exactly across one and four threads. C++ and NumPy agreed within 3.34 × 10⁻¹⁶ per pixel on matched events. |

Bounds include the absolute observed error and the 95% half-width. Spatial checks also include a quadrature sensitivity allowance. The density, variance and translation intervals are individual. The spatial checks use Bonferroni adjustment within each case and measurement family. The [pilot](../../validation/m0/results_m0/pilot.csv) used independent seeds for sample sizing.

## Why the extra run mattered

![Density step and square aperture variance intervals](../../validation/m0/results_m0/edge_and_aperture.png)

The initial variable-radius opaque-disk result for the largest aperture was −0.926% ± 1.225%. Its interval crossed −2%. A fresh 32,768-field replication measured +0.043% ± 0.621%. All five replication intervals fell inside the original tolerance. Both runs remain in the record.

The [density-step experiment](../../validation/m0/results_m0/step.csv) generated 787,456 independent profiles across a 0.2 to 1.0 transition. Grain overlap alone spreads the edge. At the boundary the expected density is 0.6 D. All 54 profile positions passed the 0.005 D criterion. Independent nonperiodic and periodic samplers also agreed at all 12 homogeneous endpoints. Account for this spread when fitting optical and chemical blur.

For the [seam control](../../validation/m0/results_m0/seams.csv), removing the overlap deliberately changed at least 407 pixels per image. Restoring the maximum-radius overlap brought the mismatch count to zero.

## Reproduce

Run from the checkout root with the [engine requirements](../../film5219/requirements.txt) installed.

```sh
python validation/m0/verify.py
```

The offline audit recomputes analytical targets and confidence intervals from the checked-in statistics. To generate fresh samples and replay hashes on Linux, install GCC with OpenMP, reserve 7 GiB of working space, and run the following command.

```sh
bash validation/m0/run.sh
```

The [early pilot](../../film5219/REVIEW.md#independent-grain-experiment) and [265,500-tile fixed-radius study](../../validation/README.md#5-numerical-grain-checks-now-pass) remain as historical controls. Their samples are excluded from the new counts.
