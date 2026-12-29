# Kodak 5219 validation and reusable public data

**Keep the prototype experimental.** Two public tests give real 5219 and digital comparisons. Neither supplies native digital RAW paired with an ungraded, characterized 5219 negative. The strongest match I found for sale is a set of separately sold digital and film chart packs. I did not buy them. The included experiments reduce uncertainty about the numerical grain model, chart transcription and camera projection. They leave actual RAW-to-5219 fidelity unmeasured.

## Milestone 1 measurements

The [public scan audit](m1/) covers two photographic negatives scanned on different devices and three groups of likely repeated radiochromic film scans. See the [registration study](../research/validation/registration/), [repeat measurements](../research/validation/scanner/public/) and [open capture requirements](../research/validation/). Run `python m1/verify.py` for the offline record checks.

The [motion study](../research/validation/motion/) adds six seconds of normal ECN-2 Kodak 5219 from the CML reel plus a separate 16 mm grain comparison. Use `python m1/verify_motion.py` for offline checks. See the [video instructions](m1/#consecutive-kodak-5219-exposures) for the optional downloads.

## Milestone 0 extension

The [expanded CPU reference](m0/) tests six grain models, four densities, sampling, a sharp edge and reproducibility. Run `python m0/verify.py` from this directory. See the [decision and results](../research/01-grain/) for the independent replication. The numerical study below records the earlier fixed-radius experiment.

## Which files are worth acquiring?

| Source | What I could verify | Appropriate use |
|---|---|---|
| [CML • Daniel Henríquez Ilic, Válvula](https://www.cinematography.net/Valvula/valvula.html) | 5219 Scanity 4K to 16-bit TIFF, Alexa ProRes and Epic REDcode RAW 3:1 at 3200 K. The first three downloadable frames are HD 10-bit DPX after Resolve processing. | Real chart and texture comparison below. The acquisition label on the Epic does not describe the downloadable file. |
| [CML • Skin](https://cinematography.net/Skin/skin.html) | 435/5219 and Alexa ProRes, matched position, lens and lighting, different filters. Northlight scan, resized and matched in Resolve. Six DPX including noise reduction and +4 stops graded back. | Test sensitivity to processing. The variants share captures. |
| [DeMystify Color • ARRI / RED RAW](https://www.demystify-color.com/product-page/arri-alexa-mini-lf-red-raptor-8k-raw-color-chart-pack) and [Motion Picture Mega Pack](https://www.demystify-color.com/product-page/motion-picture-color-charts-mega-pack) | Seller advertises matching charts, native .ari and .r3d, a daylight exposure bracket and film including 5219 with normal ECN-2 and additional processes. Only some film material is described as linear negative. | Highest-priority purchase lead for chart calibration. Matching charts do not guarantee identical illumination, paired frame IDs or linear 5219 coverage. No verified independent scenes, repeated scans or roll split. |
| [Separate 5219 charts](https://www.demystify-color.com/product-page/kodak-500t-5219-color-charts) | Cintel, Scanity and ARRISCAN versions of one negative. | Useful for scanner dependence. Confirm the exact digital counterpart before combining with the RAW pack. |
| [FSU • Benjamin Verhulst](https://cinematography.net/edited-pages/RED_vs_Film.htm) | The discussion records a RED and 35 mm 5219 comparison. I could not verify an accessible archive of the camera originals and matching scans. | A lead for a direct request to the producers. Exclude 16 mm 7219 from a 35 mm test. |
| [DhaliwalX • Gold 200](https://github.com/DhaliwalX/gold200-dataset) | Three matched scenes with Sony A7C II captures, separate red, green and blue RAW negative scans and blank-film flats. | A real RAW ingestion control, kept entirely outside the 5219 data. |

**Before buying**, request a frame manifest mapping a normal ECN-2 35 mm 5219 frame to its .ari or .r3d, target layout, actual illumination, filters, exposure, backing, scan settings, bit depth, encoding and any correction. Ask for a clear-base frame, a dark frame, any independent rescans and permission for local parameter fitting, benchmarking and distributing derived profiles. Ask separately about machine learning and team access. A positive Frontier render or a vendor LUT cannot establish negative transmission.

## Public data incorporated

- [Film Scan Calibration by OwlMightyCh](https://github.com/OwlMightyCh/film-scan-calibration/tree/f1275a95585284a965754cac5cd6f0826815cac5/data/films), © 2026 OwlMightyCh, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Four unmodified digitizations and the data notice are in `sources/`. I resampled the characteristic, sensitivity and MTF curves, fitted a spatial candidate and computed comparison tables. The dye file is included for reference. It does not establish measured scanner dye separation. The project excludes manufacturer PDFs, camera profiles and standards data from this license.
- [Spectral Film LUT by Jan Lohse](https://github.com/JanLohse/spectral_film_lut/blob/dd6b3ff2131c3c52ffabcc72196d71d73e717a2c/src/spectral_film_lut/data/negative_film/kodak_5219.py), © 2026 Jan Lohse, MIT. The unmodified data module and license are included. I parsed numeric literals, compared channel order and resampled the diffuse granularity and density tables together.
- [OpenFilm](https://github.com/xanderlzy/OpenFilm/blob/0c08af05a9348a72f929c26a7faf4e97d0a2278a/data/stocks/kodak-5219-type.json) has a 5219-type profile based on earlier Kodak charts. [Spektrafilm](https://github.com/andreavolpato/spektrafilm/blob/3bb2c2d2801ff68b92019cf1dbcbb133d60832bc/src/spektrafilm/data/profiles/kodak_vision3_500t.json) has a modeled 500T profile with its own CC BY-SA notice. I inspected these references and excluded them from fitting and redistribution. Counting multiple transcriptions as independent film measurements would inflate the evidence.

The input manifest records exact URLs and SHA-256 digests. The bundle omits CML media, external RAW captures, Kodak publications, camera and reflectance source files. Source-specific terms continue to apply. The repository contains the attributed digitizations and derived measurements described above.

## What changed in the prototype assessment

### 1. Real paired scenes reveal the limits of neutral calibration

I decoded nine big-endian 1920 × 1080 packed RGB 10-bit DPX files from the two CML tests. On the first Válvula setup I located the 24-patch chart separately in each image and averaged a central 32 × 32 region per patch. A per-channel slope and intercept fitted to the six neutrals were evaluated on the 18 chromatic patches. All values below are mean absolute RGB differences in delivered codes on a 0–1023 scale.

| Digital compared to 5219 | Delivered | After neutral fit |
|---|---:|---:|
| Alexa | 30.98 | 33.67 |
| Epic | 72.15 | 62.78 |

The fit helped Epic and hurt Alexa. The comparison covers one scene and includes every creative and technical transformation upstream. It is unsuitable for ΔE, transfer-curve recovery or scoring the negative renderer. Hold out complete scenes for that decision.

On a low-detail backdrop the standard deviations of diagonal detail coefficients were RGB **17.30, 14.00, 34.78** for 5219, **3.61, 2.51, 3.13** for Alexa and **3.35, 1.82, 5.85** for Epic. Each coefficient is (top left + bottom right − top right − bottom left) / 2 on disjoint 2 × 2 cells. The separate Skin setup gave blue detail of 27.27 for normally exposed film and 27.64 at +4 stops graded back, on pose-specific forehead regions. Skin texture, focus, scanner sampling, grading and sharpening all contribute. See `texture.csv` for windows and endpoint counts. No film noise parameters were fitted from these results.

### 2. The synthetic profile retained too much high-frequency detail

![Published response against synthetic and fitted spatial models](mtf.png)

I used the explicitly RGB-labeled OwlMightyCh trace of Kodak's ECN-2 chart and the actual discrete Gaussian operator at the example profile's 8 µm pitch. I fitted nonnegative unit-sum mixtures of 0, 3, 5, 8 and 13 µm widths at 10, 20, …, 60 cycles/mm. On interleaved 5, 15, …, 55 cycles/mm, pooled RGB response RMSE fell from **0.1742 to 0.0635**. At 60 cycles/mm the chart gives about 0.499, 0.430 and 0.255. The original gave 0.620, 0.650 and 0.630. The candidate gives 0.547, 0.504 and 0.266.

This measures interpolation of the same printed chart. It compares an effective linear filter to developed-film MTF, before scanner blur. A nonnegative blur cannot reproduce responses above unity or identify a separate halation tail. Use `sheets.candidate_render` only as a comparison branch. It preserves constant fields and changes an impulse. The original engine and profile remain unchanged.

**Channel check.** Reading the three Lohse MTF arrays as RGB gave 0.1901 RMSE against the labeled trace, versus 0.0308 with the endpoints exchanged. Kodak's plotted high-frequency labels also put red above blue. Check conventions for each table separately. The sensitivity and granularity tables have different evidence about ordering.

**Exposure check.** On overlapping 10 nm samples, the prototype's mean absolute log sensitivity differences from OwlMightyCh were 0.0149, 0.0121 and 0.0107. At −7 through +7 stops, mapping chart zero to −1.50 log lux-seconds gave density MAE 0.0114, 0.0147 and 0.0137. Using the external file's −1.59176 zero gave 0.0373, 0.0444 and 0.0426. Retain the chart convention until exposure is tied to a measured wedge.

**Stock generations.** I compared the decoded figure pixels from pages 3–4 of the [March 2022 sheet](https://www.kodak.com/content/products-brochures/Film/VISION3_5219_7219_Technical-data.pdf) and [March 2026 sheet](https://www.kodak.com/content/products-brochures/motion-picture/KODAK-VISION3-5219-7219-technical-information.pdf). The five major charts and one smaller image were identical. This provides no independent estimate of the [AHU change](https://www.kodak.com/content/pdfs/AHU-talking-points.pdf). Keep backing and manufacturing lot separate.

### 3. A real camera response changes the RGB baseline

I used the [Academy RAW to ACES Sony ILCE-7CM2 response](https://github.com/AcademySoftwareFoundation/rawtoaces-data/blob/main/data/camera/Sony_ILCE-7CM2_380_780_5.json) via [OwlMightyCh's camera tables](https://github.com/OwlMightyCh/film-scan-calibration/tree/f1275a95585284a965754cac5cd6f0826815cac5/data/cameras) and [reflectance tables](https://github.com/OwlMightyCh/film-scan-calibration/tree/f1275a95585284a965754cac5cd6f0826815cac5/data/standards/reflectance). The camera values carry the upstream Apache 2.0 notice. I trained on 1,269 [UEF Munsell matte reflectances](https://zenodo.org/records/3269912) and evaluated on 100 separate [NIST skin reflectances](https://doi.org/10.6028/jres.122.026), each averaged over replicates. There are no subject images in this test.

The table gives mean absolute log₂ exposure error over subjects and RGB channels for the OwlMightyCh sensitivity trace. The last column gives the 95th percentile across subjects of their largest absolute channel error with the matrix. Units are stops.

| Blackbody | White scaling only | 3×3 matrix | Six-term root polynomial | Matrix p95 |
|---|---:|---:|---:|---:|
| 3200 K | 0.164 | **0.106** | 0.116 | 0.234 |
| 5500 K | 0.173 | **0.116** | 0.127 | 0.209 |

With the Lohse trace the matrix gave 0.109 and 0.118 stops. Keep the matrix as a baseline. At 3200 K, blue still averaged 0.188 stops of error for the first trace. Do not turn the test into a skin-specific correction without new validation subjects.

Both sides are modeled integrations over 400–700 nm at 5 nm intervals with trapezoidal weights, zero sensitivity outside traced support and per-channel normalization to a perfect diffuser under the same illuminant. No noise, lens, clipping or RAW processing was simulated. The matrices use row vectors and are fitted separately per illuminant. Polynomial features are R, G, B, √RG, √GB, √BR. The model predicts relative reflectance responses. It requires a separate exposure reference before use with the renderer. A 5500 K Planckian source differs from CIE daylight. The results describe spectral projection on these samples, with no measured 5219 ground truth.

### 4. A genuine paired RAW control

[DhaliwalX, Kodak Gold 200](https://github.com/DhaliwalX/gold200-dataset/releases/tag/v1.0), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Use the unchanged ZIP from the upstream release. The derived summaries `gold_control.csv` and `gold_control.txt` are provided under the same CC BY-SA 4.0 terms, credited to DhaliwalX. I decoded all **15 ARWs** at 7028 × 4688 visible pixels, checked the Bayer arrangement and subtracted photosite black levels. Three digital scenes correspond to frames 13, 17 and 18. Each negative has three LED scans and the roll has three clear-base references.

For the scan under each LED I selected matching sites, averaged the two greens when applicable, divided by the normalized flat and estimated the clear reference from the side borders of that same frame. The center-crop median relative densities spanned 0.242–0.679. For digital frame 13, **0.826% of green sites reached white**. Retain saturation masks through registration and fitting. Some scan pixels also reached white, including possible border areas. These are ingestion diagnostics. Camera alignment, spectral calibration and absolute densitometry remain open. Gold 200 contributes no 5219 calibration parameters.

### 5. Numerical grain checks now pass

The new experiment used **265,500** independent periodic 16 × 16 tiles on a 128 × 128 grid. The fixed cloud radius was 1, peak optical depth 2.72356, radial exponent −2.5r² and cutoff one radius. Counts were Poisson, positions continuous, precision FP64. Each tile was shifted half a pixel in both axes for a paired comparison. The table uses pooled transmission, between-tile uncertainty and first-order 95% intervals for each statistic. The thresholds were ±0.005 D, ±2% variance and ±0.002 D shift. Every interval lies inside its threshold.

| D | Tiles | Density error ± half-width | Relative variance error ± half-width |
|---:|---:|---:|---:|
| 0.2 | 2,000 | +0.000215 ± 0.001127 | −0.027 ± 0.158% |
| 1 | 6,500 | +0.000040 ± 0.001651 | −0.009 ± 0.570% |
| 2 | 32,000 | +0.000090 ± 0.001414 | −0.173 ± 0.710% |
| 3 | 225,000 | −0.000356 ± 0.000943 | +0.143 ± 0.713% |

At D = 1, the first 4,096 fields were compared with sampled analytical covariance. All **16/16** Bonferroni-adjusted 95% intervals for radial power lay within ±5%. The lowest band excluding DC gave +0.007% ± 1.808%. The largest absolute point error was 0.420%. In a separate family of five simultaneous checks, square averages with sides 1, 2, 4, 8 and 16 samples all gave variance intervals within ±2% of theory. These windows share the same tiles.

**Physical target.** Kodak specifies a 48 µm microdensitometer aperture. The sampled Lohse chart in `granularity.csv` gives approximate diffuse σD values of 0.00631, 0.00775 and 0.01953 at chart-relative log exposure 2.5, where densities are 0.918, 1.454 and 1.728. This granularity chart uses its own horizontal scale. Compare transmission integrated over the actual aperture before taking density. The simulated square windows have no established conversion to µm. Neither the cloud reference nor the prototype's separate FFT texture renderer has passed a real-grain equivalence test.

### 6. Performance remains an engineering constraint

I ran the unmodified Python renderer with grain on a synthetic 3840 × 2160 three-layer exposure ramp on Linux, AMD EPYC 9V45, four CPU quota equivalents, one OpenBLAS thread. Three timed frames after warmup took 25.75, 11.46 and 10.05 s, with process peak RSS about 2.22 GiB. The spread limits precision. This excludes RAW decoding, spectral input conversion and grading. No GPU was exposed for shader performance or seam testing.

## The next experiment that can change the decision

1. **Confirm one viable pair first.** Verify native digital data, independent step-wedge exposures, a normal ECN-2 5219 scan with known transfer, dark and clear references and an unambiguous scene ID. Reject display-only pairs from density calibration. Preserve black/white levels, gain, lens, filters, measured illuminant, exposure, scanner ID and pitch. Keep missing backing information explicitly unknown.
2. **Separate the causes of error.** Collect repeat scans of the same uniform patches across the toe, middle and shoulder plus different film frames exposed identically. Use differences between rescans to estimate scanner noise and independent film frames to estimate film variation. Check fixed-pattern noise and registration. Measure the scanner response independently, then acquire edges and bracketed points at the center and corners for halation. Include physical 48 µm measurements if testing Kodak granularity.
3. **Hold out complete rolls and scenes.** For each backing, fit on roll A, select models on B and evaluate a frozen profile on C from another processing run. Keep all crops, grades and rescans of a scene together. Three rolls per generation support a pilot. More blind rolls are needed for population claims. Do not pool AHU and remjet until a joint fit has survived a separate transfer test.
4. **Compare the same target.** Score the simple matrix plus tone curves, a LUT and the spectral renderer against linear negative measurements converted to the same calibrated density space. Report bias, median absolute error, worst-channel tails, repeatability and uncertainty by scene and roll. Score print, display, visual preference and GPU timing separately. Require improvement beyond predeclared practical tolerances and repeat noise before replacing a cheaper model.

## Reproduce

Use the validation directory as the working directory. The scripts were tested on Linux with Python 3.12. The supplied summary tables and the fitted comparison branch work offline. Run these commands for the local checks.

```sh
python -m pip install -r prototype/requirements.txt
python data.py
python sheets.py
python summarize.py
python plot.py
python verify.py
```

Optional downloads use curl, check file hashes and stay under `cache/`. Review the source terms first. The Gold archive is about 555 MB. You can place the separate, unchanged ZIP at `cache/gold.zip` to skip its download. The optional group `other` contains the two unused project references.

```sh
python -m pip install rawpy==0.28.0 PyMuPDF==1.26.6
python data.py spectral cml kodak gold
python transfer.py
python compare.py
python revisions.py
python gold_control.py
OPENBLAS_NUM_THREADS=1 python benchmark.py
```

Regenerate the simulation to recompute frequency and aperture results. This writes a 512 MiB temporary map and replaces the local tile table. The C++ standard library can change random draws across platforms.

```sh
g++ -O3 -std=c++17 -fopenmp tiles.cpp -o tiles
OMP_NUM_THREADS=4 ./tiles > tiles.csv
python summarize.py
python spectrum.py
python aperture.py
```

The optional spatial candidate uses the same synthetic scanner and grain fixtures as the prototype. From the validation directory, supply a nonnegative H × W × 3 array of relative film-layer exposures at 8 µm pitch.

```python
import numpy as np
from sheets import candidate_render
profile = dict(np.load('prototype/example_profile.npz'))
layers = np.ones((128, 192, 3))
scan = candidate_render(layers, profile, grain=False)
```
