# 5219 negative engine and RAW comparisons

The new profile `public_5219.npz` runs in the same Python renderer as the original synthetic `example_profile.npz`. It combines published 5219 curves with explicitly modeled scanner and grain components. Both profiles can be loaded offline. The original profile remains available for comparison. See [original usage](ORIGINAL.md) for the synthetic measurement fixture.

## Highlight correction

See [the diagnosis and results](HIGHLIGHTS.md). The default public positive now compensates for neutral drift above middle gray. The display-ready public_before.png reproduces the prior public profile rendering, public.png is the correction, and original.png remains the earlier synthetic model. For the gallery the columns show RAW, public before and public after. The optional linear negatives and grain seeds remain unchanged.

## Run

Use Python 3.12 on Linux in this directory. Dependencies include LibRaw through rawpy. The optional labeled gallery uses the DejaVu Sans fonts.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python build_public.py
python check_public.py
OPENBLAS_NUM_THREADS=1 python develop.py ../Gold200_DhaliwalX_original.zip results --negatives
python gallery.py results
python highlight_check.py results
```

Use the [unchanged DhaliwalX release](https://github.com/DhaliwalX/gold200-dataset/releases/tag/v1.0) for the three ARWs. The ZIP is read in place. Only the digital photographs are used. The gallery expects all three original scenes. A single compatible ARW can be developed with the following command.

```sh
python develop.py frame17-UPS02735.ARW output --kelvin 5500 --ev 0 --seed 5220
```

Choose 3200 or 5500 K for the camera projection. Use `--clean` to disable grain. The Sony decoder is intentionally restricted to the tested Bayer layout, dimensions and camera matrix. Each scene takes two passes through the film engine. The optional linear negative output uses about 144 MiB per pair. Preserve the output directory per experiment because rerunning to the same directory replaces its results.

### Scanner options

Spectral integration remains the default. To accelerate repeated renders, add `--scanner-lut` to either scan command. This approximates the dye-to-scanner integral and preserves the grain seed and spatial calculations. The table has a setup cost. When using the Python API, build it once with `table = ScannerLUT(profile)` from engine and pass `scanner_lut=table` to render.

```sh
python run.py scan public_5219.npz input.npy negative.npy --scanner-lut
python develop.py frame17-UPS02735.ARW output --scanner-lut
```

The Sony development command applies the table to the public profile and records the method in settings.json. The original profile and viewer calibration remain exact. Consult the [preview benchmark](../research/performance/physicsnemo/) for error, timing and domain limits.

For physical TIFF series with unknown transfer, [repeat_qc.py](repeat_qc.py) estimates native-code spatial covariance and spectra alongside pass offsets. See the [public acquisition checks](../validation/m1/) for the required input layout and screening.

For a separate repeat-scan experiment run `python scan_qc.py --synthetic --backend numpy results/scanner`. The [PhysicsNeMo setup](../research/validation/scanner/#use-it) enables the NVIDIA power-spectrum backend and the experimental Fourier model. The ordinary renderer and NumPy analysis require only requirements.txt.

### Direct scan API

```python
import numpy as np
from engine import render
profile = dict(np.load("public_5219.npz"))
layers = np.ones((128,192,3))
negative = render(layers, profile, grain=True, seed=5219)
```

Three input channels are relative linear film-layer exposures, with 1 at chart zero. Feed camera photosites through `camera.py` first. Spectral radiant exposure can instead use 31 or 61 samples across 400–700 nm inclusive. Unit-peak 3200 K Planck radiation defines chart zero. The legacy profile accepts the original 31-sample grid. The command `python run.py scan public_5219.npz input.npy output.npy` also works. The linear scanner output precedes inversion, print and display rendering.

## How the comparisons were made

- **Input.** Decode each original Sony A7C II ARW with rawpy, crop the active 7008 × 4672 region, subtract the per-site black level, normalize by white range, average the two greens per Bayer cell, apply the recorded white balance and rotate according to metadata. A cell containing any saturated green site is marked in the green mask channel. The mask is resampled alongside the image for review. No missing highlight detail is reconstructed.
- **Exposure.** Resize the linear camera image to 3072 pixels on the long edge for an assumed 24.576 mm image width at 8 µm pitch. Set the 99.8th percentile of estimated luminance to 0.95 per scene. One gain and the same projected exposure array drive both film versions. Set 18% reflectance to chart zero. This is a relative exposure convention. The original camera was not metered against a matched 5219 wedge.
- **Projection.** Use the Sony matrix fitted to Munsell reflectances and the film trace for each reference illuminant. Normalize each column to preserve white. This is an approximation under the recorded camera balance. Clamp negative layer predictions to zero and retain their frequencies in settings.json. The RAW view instead uses a D65-normalized conversion from LibRaw's camera matrix, followed by gamut handling and sRGB encoding.
- **Viewing.** Balance each negative on a rendered zero-stop gray. Estimate one density-to-log-exposure matrix by inverting the mean of the two profiles' local slopes near gray. Apply the shared matrix, then correct the measured neutral offset above gray for the new public view. All positive film views then use a shared highlight shoulder above 0.55, the reverse camera projection, neutral gamut compression and sRGB encoding to both. Save the matrix, gray anchors and public correction table in settings.json. To reproduce the prior view with the Python API use positive(scan, "public", view, legacy=True). The neutral balance removes the orange mask at gray. Color differences away from gray remain visible. This viewing transform is for comparison and is not a calibrated film print. The RAW view bypasses the film shoulder.
- **Grain.** The seed is shared within each pair, with different seeds for the three scenes. The two models use different random fields, so pixel differences include noise. Run with `--clean` to isolate the deterministic profiles. The original scanner-grain method is unchanged for legacy profiles.

## Public inputs and integration decisions

1. [Film Scan Calibration](https://github.com/OwlMightyCh/film-scan-calibration/tree/f1275a95585284a965754cac5cd6f0826815cac5/data/films), © 2026 OwlMightyCh, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We used four digitizations of Kodak curves. The 239-point RGB exposure table is monotone and uses −1.5 log lux-seconds as chart zero. A 5 nm sensitivity grid drives direct spectral integration. Signed CMY density curves and minimum density drive spectral transmission. A nonnegative least-squares fit of the midscale neutral spectrum sets three diagonal dye scales. The fit residual is 0.00556 D RMS. It constrains a single neutral and leaves interlayer coupling open. We fitted effective Gaussian mixtures at 8 µm pitch to labeled RGB MTF at 10 through 60 cycles/mm in steps of ten. Interleaved-frequency RMSE was 0.0635 versus 0.1742 for the original, both against one printed chart. See [Kodak H-1-5219](https://www.kodak.com/content/products-brochures/motion-picture/KODAK-VISION3-5219-7219-technical-information.pdf).
2. [Spectral Film LUT](https://github.com/JanLohse/spectral_film_lut/blob/dd6b3ff2131c3c52ffabcc72196d71d73e717a2c/src/spectral_film_lut/data/negative_film/kodak_5219.py), © 2026 Jan Lohse, MIT. Literal numeric values fill missing sensitivity and dye trace edges and provide diffuse granularity paired with its own density axis. We excluded the ambiguous MTF ordering. Missing sensitivity outside both traces is modeled as zero.
3. [OpenFilm](https://github.com/xanderlzy/OpenFilm/blob/0c08af05a9348a72f929c26a7faf4e97d0a2278a/data/stocks/kodak-5219-type.json), © 2026 OpenFilm contributors, MIT. We used its chart-zero convention and aperture diameter, and averaged the two granularity transcriptions in overlapping density ranges. We omitted the assumed remjet reflection coefficients. The two traces sample one source and do not increase the number of measured rolls.
4. [Spektrafilm](https://github.com/andreavolpato/spektrafilm/blob/3bb2c2d2801ff68b92019cf1dbcbb133d60832bc/src/spektrafilm/data/profiles/kodak_vision3_500t.json), Andrea Volpato, profile CC BY-SA 4.0. Used for an optional numerical cross-check only. Base and midscale spectral MAE were 0.0020 and 0.0022 D over overlapping samples. Its modeled response is excluded from fitting and redistribution. Run `python check_public.py path/to/spektrafilm_kodak_vision3_500t.json` with the pinned file.
5. [CML Válvula](https://www.cinematography.net/Valvula/valvula.html) and [CML Skin](https://cinematography.net/Skin/skin.html) supply real 5219 comparisons in graded DPX. The separate diagnostic script and measurements in `sources/` preserve them in their delivered code space. Treating graded images as scanner transmission would contaminate calibration.
6. The [RAW to ACES camera response](https://github.com/AcademySoftwareFoundation/rawtoaces-data) and [UEF Munsell matte spectra](https://zenodo.org/records/3269912) were used for the two precomputed Sony projection matrices. The [NIST skin measurements](https://doi.org/10.6028/jres.122.026) provide a spectral simulation holdout. The third-party camera and reflectance arrays are excluded from the bundle. Their source-specific terms apply. To reproduce the fit and CML diagnostic from the pinned inputs, run inside `sources/` after reviewing the source terms.

```sh
python data.py spectral cml
python transfer.py
python cml_diagnostics.py
```

These optional commands use curl and verify SHA-256 digests. Source URLs and checksums are in [the manifest](sources/manifest.json). The bundled data retain their notices in [OwlMightyCh's data license](sources/film-scan-calibration_LICENSE-DATA), [Jan Lohse's license](sources/spectral_film_lut_LICENSE) and [OpenFilm's license](sources/OpenFilm_LICENSE). The derived public profile is supplied under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) with the above attributions and transformations. Other incorporated materials retain their own terms.

## Remaining limitations

The new grain branch uses independent Gaussian density fields with an assumed 5 µm smoothing width. Their amplitude is normalized using the discrete weights of a 48 µm circular aperture. The first-order calibration operates in density. `check_public.py` then averages transmission and converts back to density at three exposures. Maximum absolute relative error in these nine simulated checks was 0.75% or less. This tests the effective density perturbation before dye mixing and scanner blur. Its spatial spectrum and interchannel covariance remain unmeasured. The scanner keeps the prototype's Gaussian sensitivities and 6 µm blur. The public branch adds no independent read noise. A single MTF curve cannot separate emulsion scattering, adjacency and halation. The backing is unspecified. The existing 5219 documentation and public frames do not establish end-to-end agreement on these three digital scenes.
