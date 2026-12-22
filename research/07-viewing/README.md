# 07 · Viewing, inversion and photographic prints

[Roadmap](../../README.md) / [Research library](../)

## Pink highlight diagnosis

The previous positive transform used a matrix derived near middle gray. Its neutral response drifted as exposure increased. [The viewer](../../film5219/develop.py) now measures 257 flat exposures and removes the chromatic residual above gray while preserving weighted log exposure. Both views reuse the same negative and grain.

| Test | Previous peak RGB spread | Updated peak spread |
|---|---:|---:|
| [3200 K](highlights/wedge_3200.csv) | 12.5525 | 0.0107 |
| [5500 K](highlights/wedge_5500.csv) | 11.8705 | 0.0103 |

Values use a floating-point 0–255 sRGB scale over 501 neutral samples. [Patch coordinates and means](highlights/regions.csv) and [verification log](highlights/verification.txt) show the real scenes. [The report](../../film5219/HIGHLIGHTS.md) explains why colored highlights also shift. Rebuild with the [Sony workflow](../../README.md#5-develop-camera-originals-and-diagnose-the-viewer). The [night study](../03-camera/tungsten/) adds portraits and practical lights.

## Print branches still require measurements

For a projected positive, measure printer lights, positive stock response and projection spectrum. For reflective paper, measure spectral reflectance, paper white, illumination geometry and any fluorescence under different UV content. Compare each output against its own held-out target under a defined white point. A display shoulder provides no evidence of a match to 2383 or RA-4.
