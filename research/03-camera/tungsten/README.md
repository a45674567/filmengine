# Tungsten portraits and night photography

[Roadmap](../../../README.md) / [Camera studies](../)

Two portrait crops come from one controlled [CML–CMIR UWE camera test](https://cinematography.net/edited-pages/cml-uwe-2015.html). Five independent nighttime DNGs come from [MIT–Adobe FiveK](https://data.csail.mit.edu/graphics/fivek/). They test the display pipeline. No scene has a paired 5219 scan.

| View | Source | White balance | Added EV | Interpretation |
|---|---|---:|---:|---|
| Left and right portraits | ARRI Alexa 148 | 3200 K | 0 | Controlled tungsten setup |
| Dancers | a4883 · Nikon D80 | 3219 K | 0 | Stage lighting, fixture type unverified |
| Storefront | a3205 · Nikon D700 | 2920 K | +1 | Warm street lighting, fixture type unverified |
| Las Vegas sign | a0596 · Canon 40D | 3569 K | 0 | Mixed. [UNLV](https://special.library.unlv.edu/ark%3A/62930/d14j0b49w?page=1) documents incandescent border lamps. |
| Dinner portrait | a4283 · Canon 5D Mark II | 3593 K | +1.25 | Interior lighting, fixture type unverified |
| Lanterns | a3068 · Nikon D700 | 3649 K | +0.5 | Mixed street lighting, fixture type unverified |

## Source audit

The [CML download labels](https://www.cinematography.net/edited-pages/CML-UWE-RAW.html) appear reversed. The archive named Alexa-Day contains the 3200 K frame matching the [tungsten still](https://www.cinematography.net/UWE-2015/T-STILLS/ARRI_ALEXA/ALEXA_1.1.1_result.jpg). Alexa-Tung contains 5600 K frames with a DAYLIGHT slate matching the [daylight still](https://www.cinematography.net/UWE-2015/D-STILLS/ARRI_ALEXA/ALEXA_1.1.1_result.jpg). We excluded the daylight frames. DNG temperatures are estimates from as-shot neutrals and interpolated color matrices. A camera white point cannot prove the spectrum of a fixture.

## Method

1. Verify [original file hashes](inputs.json). Unpack 12-bit Alexa samples, reversing each group of four bytes. Estimate the inverse response from eight gray patches across 17 frames from +4 to −4 EV. The fitted model has a 0.091 EV training residual. Demosaic on the native grid, balance on a bright patch set to 0.90, and approximate camera color with ARRI Wide Gamut 3. The custom decode has no independent SDK verification.
2. Develop DNGs with rawpy using recorded white balance, linear 16-bit sRGB and automatic brightening disabled. Resize to 2048 pixels on the long edge. Apply the listed viewing gains equally to both branches. Clipped channels cannot be recovered.
3. Fit a neutral-preserving matrix from D65 linear RGB to 3200 K layer responses on 1,269 Munsell reflectances. Divide by 0.18 to set chart zero. Negative predicted layer values are clamped. The model approximates surfaces under a single illuminant. Emissive sources can deviate substantially.
4. Run the public 5219 profile once per capture with grain. Compare the direct RAW development, previous positive and updated positive. Reuse the identical scan for both positives. Crop portraits after full-frame rendering. The 8 µm profile pitch implies a modeled width of 23.04 mm for Alexa and a modeled long edge of 16.384 mm for DNGs. Grain size is relative to these grids.
5. Inspect [measurements](measurements.json). Mean absolute differences use all encoded 8-bit RGB values in each view. The viewer correction changes the left portrait by 1.287 codes on average and the darker right portrait by less than 0.001. Dancers change by 0.377. These values measure rendering changes, not film accuracy.

## Reproduction

Review CML permissions and the FiveK [Adobe](https://data.csail.mit.edu/graphics/fivek/legal/LicenseAdobe.txt) and [Adobe–MIT](https://data.csail.mit.edu/graphics/fivek/legal/LicenseAdobeMIT.txt) research licenses first. The FiveK images are for noncommercial research. Original photographs and rendered comparisons are excluded from Git. Use the [experiment script](../../../film5219/tungsten.py) with the precise files listed in the manifest.

After installing the main requirements, run from the checkout root. The fetcher downloads the licensed input files into an ignored cache. To use existing downloads, place the inputs and the two license texts named LicenseAdobe and LicenseAdobeMIT in that cache first.

```sh
python -m pip install colour-science==0.4.7 tifffile==2026.12.12
(cd validation && python data.py spectral)
cd film5219
python tungsten_fetch.py cache
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 python tungsten.py cache ../validation/cache results/tungsten
python tungsten_gallery.py results/tungsten
```

Open the generated Compare.html locally. The slider starts with RAW on the left. Select Previous 5219 for the highlight-only comparison. For pixel analysis use raw.png, previous.png and updated.png in each scene directory. The static panels and embedded previews are for visual review.
