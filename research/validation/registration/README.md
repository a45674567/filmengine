# Does registration hold away from the fit points?

[Public sources and commands](../../../validation/m1/) · [Matching](../../../validation/m1/register.py) · [Chart analysis](../../../validation/m1/chart.py)

**Use local chart regions for the current 5219 comparison.** Same-negative photographic scans register well at preview scale. A single projective transform is unreliable across the separate camera captures. These exploratory checks use one image per camera and scene. Feature counts describe coverage within a pair and cannot stand in for independent frames.

## Different scans of the same negative

| Source → reference | Held matches within 2 px | Median / p95 error in reference working pixels |
|---|---:|---:|
| Photo Warehouse → DSLR | 1,054 / 1,079 | 0.39 / 1.42 |
| Wellington Photographic Supply → DSLR | 1,034 / 1,053 | 0.40 / 1.34 |
| Sprintscan → PhotoCD | 53 / 56 | 0.35 / 1.50 |

[Measurements](photos.csv) come from two negatives. Both cat comparisons share the same DSLR image. A pixel here spans about 2.78 source DSLR pixels or one pixel in the small published PhotoCD image. The scans are processed JPEGs. These results support a geometric check at the stated scale. They cannot justify pixelwise subtraction for grain or density fitting.

## Local and global checks on actual 5219

On [CML Válvula](https://www.cinematography.net/Valvula/valvula.html), global feature matching against the 1920 × 1080 5219 DPX gave [large tail errors](cml.csv). Alexa had 152/182 held matches within two pixels and Epic had 74/106. The p95 values of 113 and 465 px include false matches. They indicate that the automatic procedure cannot safely register the whole frame. They do not directly measure camera motion.

The flat chart supplies identified correspondences. Starting at the [original patch seeds](../../../validation/compare.py), average 28-pixel strips across each axis on the RGB mean. Smooth with a normalized 1–2–1 kernel. Search for each signed edge about 0.30–0.59 patch spacings from its seed. Use opposite edge midpoints and require all four two-pixel steps to reach five delivered codes in both images. The darkest patch has weak contrast against its surround in both digital files. Keep it flagged and excluded. For the 23 remaining patches the prior 32 × 32 sampling windows had at least 16 pixels of clearance along the measured axes.

Fit the plane from 11 alternating patch centers, evaluate the other 12 without outlier removal. [Per-patch errors](chart.csv) are in the film DPX grid. The weak patch's diagnostic residual never enters either statistic.

| Digital source | Median / p95 error (px) | Mean absolute RGB difference over 18 colors (10-bit codes) | After five-neutral affine correction |
|---|---:|---:|---:|
| Alexa | 0.44 / 0.88 | 30.96 | 33.98 |
| Epic | 0.43 / 0.94 | 72.18 | 66.67 |

[Recentered patch measurements](neutral.csv) use a separate slope and offset per channel from the five usable neutral patches. The [earlier six-neutral result](../../../validation/README.md) reached 33.67 and 62.78. The direction holds for both cameras after dropping the weak patch, with less benefit for Epic. This is a sensitivity check on graded frames. It says nothing about physically calibrated 5219 color error.

The [six-second film sequence](../motion/) tests this five-neutral fit without refitting across the next set of measurements. It identifies the same film DPX inside the video and excludes it from scoring.

## RAW and film camera control

The original [DhaliwalX Gold 200](https://github.com/DhaliwalX/gold200-dataset/releases/tag/v1.0) negatives are mirrored horizontally relative to the digital images in stored sensor orientation. All three failed the initial feature support check. Inspection identified the reversal. We retain [both runs](gold.csv), derived measurements by this project under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

Average the black-subtracted Bayer greens. Use log-compressed digital green and the negative log of the green scan divided by its clear-base image, flooring values to avoid invalid logs. These are matching previews only. After flipping the film preview horizontally, frames 13, 17 and 18 had 299/543, 14/161 and 2/21 held matches within two pixels. Median errors were 1.52, 11.50 and 18.59 working pixels. Parallax, subject changes and feature errors are all possible. These pairs remain unsuitable for whole-frame pixel comparisons.

## Automatic matching procedure

1. Cap the long dimension at 1,920 with area resampling. Stretch the 0.2–99.8 percentile range and apply local contrast equalization for detection. The CSV records working dimensions and horizontal scale relative to the input plane.
2. Extract up to 5,000 SIFT features. Require mutual nearest matches and a distance ratio below 0.75 both ways. Deduplicate exact locations.
3. Split the reference into a 4 × 4 checkerboard. Fit on even cells with two-pixel RANSAC and retain every match in odd cells for evaluation. Require at least three occupied cells on each side, eight fitting inliers and five held matches. Missing results mean insufficient support.
4. Measure Euclidean reprojection error against feature matches. The split tests spatial transfer inside an image. Limits are exploratory and image content affects which points can be detected. A small median cannot establish registration of blank regions or coverage at the film grain scale.
