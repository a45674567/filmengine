# Paired capture and blind validation

[Roadmap](../../README.md) / [Research library](../) / [Acquisition survey](../../validation/README.md)

## Milestone 1 decision

**Partial.** The public data now establish the process and scan path for one 5219 take, local chart geometry and variation across neighboring exposures. The delivered HD grade cannot support a physical 5219 scanner fit. Rendering defaults remain unchanged.

| Requirement | Evidence and limit |
|---|---|
| File identity and grouping | [16 pinned files from three sources](../../validation/m1/). The authors identify two photographic negatives. Dosepy grouping is inferred from naming and geometry. No eligible 5219 repeat group. |
| Stock and process | The [Válvula slate](motion/) documents normal ECN-2, 5219, 24 fps, 180° shutter, T5.6 and a Scanity 4K scan. The transfer into the delivered HD grade is not calibrated. |
| Consecutive film frames | [144 frames](motion/geometry.csv) of the same chart. DPX 086552 matches frame 152. A frozen five-neutral fit helped Epic and hurt Alexa on all 143 remaining frames. These are separate exposures in one shot. |
| Duplicate delivery control | [Two 16 mm 500T deliveries](motion/delivery.csv) match frame for frame despite different texture amplitude. Count them as one take. |
| Quantified alignment | [Three cross-device pairs](registration/) had median errors of 0.35–0.40 working pixels. On the separate real 5219 chart, 12 held centers per camera had p95 below one pixel. Restrict those comparisons to chart regions. |
| Scanner repeatability | [11 radiochromic scans](scanner/public/) exercised drift, spatial RMS, spectra and RGB covariance. The last B pass showed a large level change. Log means before removing DC. No 5219 noise parameters follow from this control. |
| Synchronized native RAW and physical 5219 | Open. The [Gold RAW control](registration/gold.csv) required mirroring and has substantial remaining geometric error. CML distributes processed pictures. Require matching frame IDs, timing, exposure, stock, backing, process and scanner logs. |
| Instrument transfer, flare and resolution | Open. Need a calibrated wedge, dark, open path or clear base, flat, point sources, slanted edge, film-plane pitch and fixed scanner settings on the delivery path. |
| Separate grain from scanner variation | Open on film. The [nested estimator](scanner/) has synthetic recovery evidence. It needs independently exposed flats and rescans of each flat, with matched references. |

**Smallest useful next capture.** Pair one static chart with its digital RAW. For a pilot at three exposure levels, expose two independent uniform 5219 frames per level and scan each three times on one locked scanner (18 flat scans). Repeat dark and reference captures and record scanner settings, orientation and order. Measure the wedge, edges and point targets separately. This tests acquisition feasibility. Reserve separate rolls and scenes for validation.

## Existing evidence

[CML Válvula](../../validation/compare.txt) includes real 5219 and two digital cameras. A neutral correction changed mean absolute error on 18 colored patches from 30.98 to 33.67 codes for Alexa and 72.15 to 62.78 for Epic. The [Skin comparison](../../validation/texture.csv) contains processed variants of shared captures. These are useful checks on delivered pictures. The [Gold 200 control](../../validation/gold_control.txt) demonstrates digital RAW and negative-scan ingestion on a different stock. None of these sources supplies the required paired 5219 density target.

## Proposed pilot protocol

1. **Qualify a single pair.** Use one 35 mm 5219 batch, normal ECN-2, a digital RAW body and a scanner with documented linear output. Log backing, lot, lab, processing delay, temperature, scanner, pitch, lens, filters, aperture, shutter, gain, chart ID and measured illuminant. Record original file hashes and usage rights. Reject ambiguous frame IDs or unknown transfer curves from density fitting.
2. **Measure the instrument.** Capture dark, clear base, wedge, flat and slanted-edge references. Disable automatic grading, sharpening and noise reduction. Repeat each scan three times. Record flare, clipping and scan alignment residuals. Establish whether the scanner returns absolute path transmission or a base-relative signal.
3. **Expose the targets.** Use a fixed camera position and registered framing for static scenes. For motion use synchronized cameras with calibrated optical paths. Start with tungsten and daylight. Shoot a neutral wedge and color patches at −4 through +4 EV in one-stop steps. Include repeated flats at toe, middle and shoulder, center and corner point sources, skin, foliage and mixed night lights. Repeat selected exposures three times. Retain all brackets.
4. **Split before fitting.** Use roll A for fitting, B for choices and C from another process run for the frozen blind test. Reserve distinct scenes for each split. Keep every crop, bracket and rescan of a scene together. A three-roll pilot estimates feasibility. Additional independent rolls are needed for generalization claims.
5. **Score the negative.** Normalize dark-corrected signals to a defined reference and use −log10 transmission. Compare the same target with matrix plus curves, LUT and spectral predictions. Report signed bias, median absolute error, worst-channel p95, radial energy, edge profiles and cross-channel power. Estimate uncertainty across scenes and rolls. Define practical margins from pilot repeatability before opening the blind set.
6. **Score the view.** Randomize left/right presentation and hide method names. Ask colorists and general viewers which result matches the physical reference. Collect preference separately. Use pilot disagreement to size a later study. Report intervals by viewer and scene.
7. **Decide.** Promote a change only if its advantage clears measurement variation and the predeclared practical threshold. Keep the cheaper baseline for unresolved differences. Archive exclusions, failed runs and frozen configurations alongside successful comparisons.

A minimum-cost session can qualify one static pair and a repeated wedge. A full lab study adds measured spectra, scanner response, multiple batches, a 48 µm microdensitometer and independently characterized lens and print paths.

The [repeat-scan analysis](scanner/) accepts registered dark, reference and flat stacks and estimates separate scanner and film variation. The [repeat-only path](scanner/public/) also accepts real 16-bit code measurements without a known density reference.
