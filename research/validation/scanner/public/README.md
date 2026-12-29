# Repeatability on physical radiochromic films

[Sources](../../../../validation/m1/) · [Acquisition checks](../../../../validation/m1/repeats.py) · [Estimator](../../../../film5219/repeat_qc.py)

Eleven real TIFFs support a test of the measurement method. Their transfer curve is unknown. One digital number (DN) is one step of the delivered unsigned 16-bit value. These results cannot be converted into 5219 grain, scanner read noise or optical density.

| Group | Passes | Sampled rows | Spatial RMS (DN) | Range of scan means (DN) |
|---|---:|---:|---:|---:|
| CAL | 3 | 6 | 70.02–91.75 | 3.61–37.18 |
| A | 4 | 3 | 74.12–83.57 | 10.96–27.45 |
| B | 4 | 3 | 74.36–84.11 | 172.78–370.90 |

![Spatial repeatability is similar across the three groups, while B has much larger changes in scan means.](repeatability.png)

Ranges span all row and channel combinations within a group. [Group B, green, y=125](offsets.csv) shifted by 370.90 DN between passes 003 and 005. Its [spatial RMS](levels.csv) was 76.31 DN. Keep both measurements in future capture reports. The last scan accounts for most of this change. The files cannot distinguish electronic gain, processing, illumination and film changes. Keep that pass in the analysis.

## Acquisition and measurement

1. Verify file hashes, RGB layout and both resolution tags. The nominal grid is 25.4/75 mm per sample. The six strips have distinct signals. No known neutral wedge density is assumed.
2. Fit translations with enhanced correlation coefficient (ECC) on top and bottom halves separately, using columns [110,785) and each group's 002 as the fixed reference. Require ECC ≥ 0.99, shift ≤ 0.25 px and disagreement ≤ 0.10 px. These are exploratory screening limits. The [eight comparisons](alignment.csv) reached at most 0.095 px shift and 0.018 px disagreement. This cannot exclude local warping.
3. Leave pixels on their native grid to avoid smoothing the noise. For each zero-based y in [levels](levels.csv), sample [y−16,y+16) × [248,632), split into twelve 32 × 32 tiles. Background has some clipping. No selected tile touches a code rail. Reject identical passes. Residual motion on textured regions contributes to the measurements.
4. At each pixel subtract its across-pass mean. Save each pass's offset averaged over the row of tiles. Remove each tile's per-pass DC separately. Sum the RGB outer products over passes, tiles and pixels and divide by (passes − 1) × 12 × 32². Square roots of diagonal entries yield spatial RMS. [Off-diagonal correlations](covariance.csv) range from −0.0121 to 0.0387. The extrema from RMS of pair differences divided by √2 show pair sensitivity. Pairs share scans and provide no independent confidence interval.
5. [Radial powers](spectra.csv) use PhysicsNeMo 2.3.0 with the same repeat divisor, mean across tiles and nominal sample area. Maximum discrepancy from the NumPy implementation over 540 values was below 0.000008% of each curve's peak. Bands above 1.476 cycles/mm have partial angular support. This comparison checks implementation agreement only.

There is one target per group. Separating film from scan variation requires independent exposures at each level, known dark and reference signals, and calibrated linear counts. Use the [nested analysis](../) once those are available.
