# 08 · Statistical grain calibration

[Roadmap](../../README.md) / [Research library](../)

## Findings

The [digitized granularity curve](../../validation/granularity.csv) describes diffuse density variation at a 48 µm circular aperture. The renderer uses seeded independent Gaussian fields, 5 µm smoothing and a discrete aperture normalization. The [nine aperture checks](../../film5219/public_checks.txt) fall within 0.75% of the targets at −4, 0 and +3 EV. Run `cd film5219 && python check_public.py`. These simulations test an assumed spectrum before dye mixing and scanner blur.

On the Válvula background, diagonal detail standard deviations in delivered 10-bit codes were 17.30, 14.00 and 34.78 for film versus 3.61, 2.51 and 3.13 for Alexa. [Region measurements](../../validation/texture.csv) include scene detail, optics, grading and scanner sampling. Use them as diagnostics only.

## Next experiment

Acquire independent exposures of the same uniform patch plus repeat scans of each frame. Estimate scanner variation from registered same-frame differences. Compare independent frames at matched density, then estimate the 3 × 3 cross-power matrix by frequency. Check positive semidefiniteness, all channel pairs and dependence on aperture. Test the model on separate rolls before fitting microscopic parameters. See [numerical sampling checks](../01-grain/) and the [capture plan](../validation/).

The [repeat-scan tool](../validation/scanner/) implements the per-channel part of this experiment with PhysicsNeMo and NumPy. The synthetic recovery check is complete. The [public repeat controls](../validation/scanner/public/) measure cross-channel covariance on radiochromic film. The [5219 sequence](../validation/motion/) adds temporal RGB correlations and spectra for 23 chart patches in delivered HD codes. Physical 5219 grain covariance still needs matched flats and calibrated scans.
