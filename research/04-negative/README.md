# 04 · Sensitometry and inverse calibration

[Roadmap](../../README.md) / [Research library](../)

## What is fitted?

The [builder](../../film5219/build_public.py) combines 239 characteristic-curve samples with 5 nm spectral data, minimum density, a signed CMY basis, empirical blur and grain targets. The [source manifest](../../film5219/sources/manifest.json) pins each input. [Integration notes](../../film5219/README.md#public-inputs-and-integration-decisions) explain which secondary traces fill gaps.

1. Use −1.50 log lux-seconds as chart zero. The [overlap check](../../validation/sheets.txt) gives RGB density errors of 0.0114, 0.0147 and 0.0137 against the prototype conventions. These are transcription comparisons.
2. Fit diagonal dye scales to the neutral spectrum. The [fit log](../../film5219/profile_fit.txt) gives 1.046, 0.844 and 0.963 with 0.00556 D RMS residual.
3. Apply the characteristic curves and density noise, then mix dyes. Integrate spectral transmission with the proxy scanner and apply its 6 µm blur.
4. Run `cd film5219 && python build_public.py && python check_public.py && python -m unittest`. Inspect [the checks](../../film5219/public_checks.txt) and [the frozen profile](../../film5219/public_5219.npz).

## What remains unidentified?

A single neutral spectrum cannot separate cross-layer chemistry from scanner response. Measure dark and clear references, a calibrated wedge and selective-color exposures on the same roll. Fit scanner response independently and hold complete rolls out. Retain extra coupling only when it improves density residuals beyond the [repeatability floor](../validation/).
