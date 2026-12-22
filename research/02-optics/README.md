# 02 · Emulsion optics, halation and adjacency

[Roadmap](../../README.md) / [Research library](../)

![Published and fitted modulation transfer](../../validation/mtf.png)

At 8 µm pitch we fitted nonnegative mixtures of discrete Gaussian kernels at 10 through 60 cycles/mm in steps of ten. At interleaved frequencies the pooled RGB RMSE fell from 0.1742 to 0.0635. At 60 cycles/mm the chart reports 0.499, 0.430 and 0.255. The fit predicts 0.547, 0.504 and 0.266. A positive blur cannot model a response above unity.

Run `cd validation && python sheets.py && python plot.py`. Inspect [samples](../../validation/mtf.csv), [channel-order checks](../../validation/sheets.txt) and [stock revision comparison](../../validation/revisions.txt). The same printed curves in two sheet revisions do not identify a backing change.

## Measurement gate

The [critical-angle calculation](../../film5219/audit.txt) estimates a geometric displacement under assumed thickness and index. It cannot determine halo energy. Measure scanner and lens blur independently. Capture bracketed points at center and corners plus slanted edges at multiple contrasts. Estimate encircled energy, asymmetry and overshoot by channel. Keep AHU and remjet separate. Add volumetric transport only if a repeatable residual survives an empirical field-dependent kernel on unseen frames.
