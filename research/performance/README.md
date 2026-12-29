# Runtime and deployment

[Roadmap](../../README.md) / [Research library](../)

The [archived CPU test](../../validation/benchmark.py) rendered a 3840 × 2160 synthetic exposure ramp with the original grain model on an AMD EPYC 9V45 host, four CPU quota equivalents and one OpenBLAS thread. The [log](../../validation/benchmark.txt) records a 26.85 s warm-up followed by 25.75, 11.46 and 10.05 s. Median time was 11.46 s and peak process RSS about 2.22 GiB. Three timed samples cannot characterize tail latency.

Run `cd validation && OPENBLAS_NUM_THREADS=1 python benchmark.py`. RAW decoding and display conversion are excluded. Treat the current public profile as a separate workload.

For the next benchmark, freeze a single profile, input set and output target. Time decoding, exposure, blur, density, noise, scanner and viewer separately. Compare FP64 reference, production and interactive output on the same scenes. Report backend, precision, warm-up, sample count, median, p95, memory and numerical deviations. Verify borders and seed behavior before making a GPU claim.

See the [PhysicsNeMo comparison](physicsnemo/) for an executed test of the current public profile on Sony RAW sources, with model weights, timing and per-patch density errors.
