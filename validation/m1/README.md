# Milestone 1 · Real repeat acquisitions

[Roadmap](../../) · [Capture protocol](../../research/validation/) · [File manifest](manifest.json)

The still-image audit covers five targets, 16 distinct files and three public sources. See the separate [motion study](../../research/validation/motion/) for 5219 frame-to-frame measurements. Only two targets are photographic negatives. Neither author documents 5219. Treat the photographic scans as cross-device registration controls and the dosimetry scans as within-series repeatability controls. None establishes the noise floor of a motion-picture scanner.

## Source audit

| Source and provenance | Material | Permitted inference |
|---|---|---|
| [Stephen Holdaway, 35 mm scanning](https://hackaday.io/project/162842-35mm-flim-negative-scanning) and [second lab visit](https://hackaday.io/project/162842-35mm-flim-negative-scanning/log/158406-professional-scan-comparison-part-ii) | One cat negative, DSLR, Wellington Photographic Supply Fuji SP-3000 (EXIF confirmed), Wellington Photo Warehouse (device unknown). Three full-size JPEGs. | Different framing, tone and sampling of one negative. Count the DSLR capture once. A second conversion of it is excluded. |
| [Philip Perkins, PhotoCD vs Sprintscan](https://www.astrocruise.com/articles/film/scanner2.htm) | Same galaxy negative on Kodak PhotoCD and Polaroid Sprintscan 35 Plus, adjusted by the author. Two Figure 1 JPEGs at 35% scale. | Registration with sparse features. Figure 2 crops reuse the scans. JPEG resolution tags cannot recover film pitch. |
| [Luis Alfonso Olivares Jimenez, Dosepy fixtures](https://github.com/LuisOlivaresJ/Dosepy/tree/77f91f872ea86b08c7b36bad26f999ee71adc4e4/tests/unit/fixtures) | Radiochromic calibration strips (002–004) and two dose maps A and B (002–005 each), 16-bit RGB TIFF, 75 dpi. | Probable rescans per [source averaging convention](https://github.com/LuisOlivaresJ/Dosepy/blob/77f91f872ea86b08c7b36bad26f999ee71adc4e4/src/Dosepy/image.py) and [tutorial](https://github.com/LuisOlivaresJ/Dosepy/blob/77f91f872ea86b08c7b36bad26f999ee71adc4e4/docs/web_documentation/film_dosimetry.ipynb). Shared prefixes and matching marks support grouping. No signed acquisition log, verified fixed settings, transfer or scanner ID. |

Other leads excluded from repeat statistics

- [CML Skin and Válvula](../README.md) include real 5219. Processed variants, different cameras and exposure changes do not establish independent passes of an unchanged negative.
- [DhaliwalX Gold 200](../gold_control.py) uses separate LED channels. Switching illumination changes the measurement.
- [Williams radiochromic films](https://github.com/ckswilliams/radiochromic-film/blob/20f1c1e28bc38ffd0c63a603c889d6b2e542698e/readme.txt) number individual film pieces. Pre/post irradiation changes the sample.
- [Demystify Color 5219 charts](https://www.demystify-color.com/product-page/kodak-500t-5219-color-charts) are commercial. Different scanner deliveries alone would still leave within-device repeatability unknown.

## Verify the sources

From this directory run `python sources.py --fetch` once (56,612,165 bytes), then `python sources.py` offline. The manifest pins URLs, lengths, SHA-256 and width × height. A mismatch stops the run. Files stay in the ignored local cache. Respect each author's terms. Dosepy publishes an [MIT license](https://github.com/LuisOlivaresJ/Dosepy/blob/77f91f872ea86b08c7b36bad26f999ee71adc4e4/LICENSE). We distribute measurements and code only.

## Reproduce the [physical repeat measurements](../../research/validation/scanner/public/)

Use Python 3.12 in a virtual environment. From this directory run the following after fetching the inputs.

```sh
python -m pip install -r requirements.txt
python repeats.py results/numpy
```

For the published spectra, install the [optional PhysicsNeMo environment](../../research/validation/scanner/#use-it) as well and run `python repeats.py --backend physicsnemo results/nemo`. There is no resizing or tone correction. A separate repeat-only estimator avoids inventing dark frames, references or independent exposures.

## Reproduce the [registration checks](../../research/validation/registration/)

Run `python register.py results/registration` here for the two photographic controls. Run `python -m unittest test_m1` for geometric failure cases. The following optional extension uses the [existing input manifest](../manifest.json) and upstream licenses. From the parent `validation` directory run these commands.

```sh
python -m pip install rawpy==0.28.0
python data.py cml gold
python m1/register.py m1/results/registration --cml --gold cache/gold.zip
python m1/chart.py m1/results/registration
```

If the unchanged Gold ZIP is already present elsewhere, omit `gold` from the download and pass the existing path to `--gold`. The color checks reuse the 10-bit DPX reader. Only the registration previews are contrast enhanced.

## Verify the report

Run `python verify.py` here to check the published records offline. Use `python verify.py --replay results/numpy` to compare all five repeat tables after a new run. The verifier requires NumPy only. With Matplotlib 3.10.8 installed, `python plot.py` redraws the [repeatability figure](../../research/validation/scanner/public/repeatability.png) from the published data.

## Reproduce the [film sequence controls](../../research/validation/motion/)

Use the M1 Python environment above plus FFmpeg and ffprobe on PATH (tested with FFmpeg 7.1.5). The motion files have a [separate manifest](motion.json). Run from this directory. The 16 mm comparison downloads 1.97 GB under the [source license](https://freefilmgrain.org/license/). Files stay in the ignored cache.

```sh
python motion.py --fetch plate_hd plate_4k
python plate.py results/plate
```

Omit `--fetch` to verify the cache offline. Analysis checks byte lengths, digests and decoded stream formats before use.

### Consecutive Kodak 5219 exposures

The [CML sequence](../../research/validation/motion/#a-six-second-5219-chart-take) uses a separate 519 MB MXF and the original three CML DPX files. The public reel is truncated beyond the measured window. Its hash pins that exact copy. If the host replaces it, verify the slate, timecode and frame correspondence before updating the manifest. Use the [CML page](https://www.cinematography.net/Valvula/valvula.html) for attribution. The repository excludes all video and DPX media.

From the parent `validation` directory run the following. Skip `data.py cml` if the three Válvula DPX files are already cached. For an optional PhysicsNeMo replay use the [scanner environment](../../research/validation/scanner/#use-it) plus the M1 requirements and append `--backend physicsnemo` to the valvula.py command.

```sh
python data.py cml
python m1/motion.py --fetch valvula
python m1/valvula.py m1/results/motion
python m1/plate.py m1/results/motion
python m1/verify_motion.py --replay m1/results/motion
```

The last two commands compare both studies and require the two plate files described above. To verify published records offline without any footage run `python m1/verify_motion.py`. The optional test suite runs from `validation/m1` with `python -m unittest test_motion test_m1`.

Run `python plot_motion.py` from this directory with Matplotlib 3.10.8 to redraw the [chart](../../research/validation/motion/change.png) from published scores.
