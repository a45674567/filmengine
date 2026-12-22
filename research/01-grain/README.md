# 01 · Grain formation and optical sampling

[Roadmap](../../README.md) / [Research library](../)

## Milestone 0

Compute the mean transmission first, then take its negative base-ten logarithm. For Poisson-distributed cloud centers, mean transmission is exp(−λ E[A]), where A integrates the fractional absorption over one cloud. Using mean optical depth instead changes the prediction. The [area audit](../../film5219/audit.txt) found E[r²] = 1.24505 for the clamped example. The larger experiment below uses fixed radius.

| Test | Evidence | Interpretation |
|---|---|---|
| Mean density | [Four density levels](../../validation/results.txt) | Individual 95% intervals inside ±0.005 D |
| Zero-lag variance | [Same trials](../../validation/tiles.csv) | Relative intervals inside ±2% |
| Radial power | [16 bands](../../validation/spectrum.csv) | At D = 1 the largest point error was 0.420%. All simultaneous intervals fit within ±5%. |
| Position | [Paired half-pixel shifts](../../validation/summarize.py) | Within ±0.002 D. GPU cell boundaries remain untested. |
| Aperture | [Five square windows](../../validation/aperture.csv) | Simultaneous intervals inside ±2%. This is an explicit equivalence margin in place of a sample-size-dependent standard error. |
| Determinism | [Seed tests](../../film5219/test_engine.py) | Same-environment renderer checks only. Cross-backend reproduction remains open. |

## Reproduce and extend

Run `cd validation && python verify.py` from the repository root. For regeneration, follow the [OpenMP instructions](../../validation/README.md#reproduce) and inspect [the sampler](../../validation/tiles.cpp). The initial [smaller pilot](../../film5219/REVIEW.md#independent-grain-experiment) lacked precision in dense regions. The updated sample includes 225,000 tiles at D = 3 alone.

Before a GPU port, repeat with opaque disks, both peak depths, variable radii, a density step and explicit seams. Compare phase shifts, aliasing and identical seeds. See [track 8](../08-statistics/) for the separate question of resemblance to physical film.
