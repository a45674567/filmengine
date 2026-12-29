# Film sequence controls

[Milestone 1](../) · [Reproduction](../../../validation/m1/) · [Video manifest](../../../validation/m1/motion.json)

## A six-second 5219 chart take

**The neutral adjustment helped Epic and hurt Alexa on all 143 evaluation frames.** The comparison holds the digital file and correction fixed while varying the film frame. This extends the [single-frame study](../registration/) within one shot. It cannot tell us whether the same result will hold for another scene, stock batch or scanner.

| Digital reference | Delivered MAE | Corrected MAE | Mean change | Range of changes across frames | Mean change with clipping |
|---|---:|---:|---:|---:|---:|
| Alexa ProRes | 31.58 | 35.41 | +3.84 | +2.21 to +4.94 | +3.73 |
| Epic | 71.44 | 67.87 | −3.57 | −5.29 to −1.83 | −3.70 |

Mean absolute differences cover RGB on 18 colored patches in 10-bit code units. Changes use unrounded values. Negative changes favor the correction. [Frame scores](scores.csv) include six consecutive one-second blocks for inspecting time dependence. The 143 frames are correlated observations from one take. The source cameras recorded different performances.

![Mean absolute RGB error increased for Alexa and decreased for Epic across the evaluation window.](change.png)

### What the source establishes

[Daniel Henríquez Ilic's 2013 Válvula demo hosted by CML](https://www.cinematography.net/Valvula/valvula.html) includes a [public MXF](https://www.cinematography.net/Valvula/valvulafilms_demo2013.mxf). The slate at zero-based frame 55 identifies an Arri 435 ES, Kodak Vision3 500T 5219, normal ECN-2, a Scanity 4K 16-bit RGB TIFF scan, Carl Zeiss MkII 35 mm, T5.6, 24 fps and a 180° shutter. CML describes the Resolve grade and film-emulation LUT. The actual download is 1920 × 1080 DNxHD 4:4:4, 10-bit video-range BT.709.

The published copy ends early. Its header describes 185.42 seconds, but the pinned 518,586,368 bytes contain 282 complete video packets of 1,835,008 bytes followed by a short packet of 720,896 bytes. The next camera's slate appears by frame 268. Use complete frames 96–239, safely inside the opening chart take. FFmpeg runs with decoding errors fatal for this window. Do not use the nominal duration as evidence of more frames.

### Validation steps

1. **Identify the frame.** The MXF starts at timecode 01:00:00:00 (86,400 at 24 fps). The standalone 5219 DPX ends in 086552. The implied offset of 152 was also the only match above 0.95 using horizontal differences of luma inside 23 chart patches. [Correlation](identity.csv) was 0.99847 there and at most 0.02569 elsewhere. Maximum inter-frame detail correlation was 0.03242. This rules out exact repeated crops within the selected window. Each is a different film frame. No physical frame has a documented second scan.
2. **Check geometry.** Fit a translation against MXF frame 152 on a 560 × 392 chart crop at (110,108). The [maximum displacement](geometry.csv) was 0.457 px with minimum ECC 0.99588. Keep the native grid. Use the [DPX patch centers](../registration/chart.csv) with 32 × 32 interiors and exclude the weak black patch. Small motion can still affect measured texture.
3. **Check delivery differences.** Convert video-range Y′CbCr to RGB using the BT.709 matrix. The same-frame DPX and MXF differ by 3.22 codes per sample on average and 2.11 codes for patch means. The compressed delivery adds a measurable discrepancy. There is no calibrated conversion from these values to negative density.
4. **Freeze the calibration.** Fit each digital channel's slope and offset once from the five usable neutral patches in the standalone digital and film DPX files. Compare fixed predictions and original digital means to the 18 chromatic MXF patch means on all frames except 152. Preserve excursions in the primary comparison. Patch 13 has 11.90% of decoded channel samples outside 0–1023. Clamping all decoded samples before averaging left the direction unchanged for both cameras on every frame.
5. **Measure texture.** For each of the 23 patches subtract each frame's spatial mean, then the temporal mean image. Divide summed RGB cross-products by 143 × 32². Report the square roots of diagonal entries and normalized off-diagonals alongside the temporal SD of patch means in [patches.csv](patches.csv). The [radial spectra](spectrum.csv) average orthonormal Fourier powers over annuli, summing over time and dividing by 143. Frequencies are in cycles per delivered pixel. Above 0.5 the annuli have partial angular support. PhysicsNeMo 2.3.0 and NumPy agree to within 0.000005% of each curve's peak over 1,035 values.

On the five retained neutrals, blue spatial RMS rose from 27.79 to 60.07 codes from light to dark. Red–blue correlation moved from −0.073 to −0.422. These values include exposure variation, scanner response, grade, resizing and compression. Keep them as delivered-image benchmarks. No 5219 density or scanner noise parameter was fitted.

## Does a second delivery supply more observations?

[Free Film Grain's 16 mm 500T](https://freefilmgrain.org/grain/16mm-500t/) supplies a neutral grain plate in several sizes. The publisher describes one take and specifies a grey overlay base. Its film code, process, transfer and scanner settings are unconfirmed. This is a processed 16 mm control. Count the take once and keep all resolutions on the same side of any training split.

[All 240 HD crops](delivery.csv) independently selected their corresponding 4K frame by maximum spatial Pearson correlation. The weakest correct match was 0.9970 and the strongest of 57,360 wrong matches was 0.0306. The frame index was used only to score the match. The test requires registered texture and cannot exclude transformed or heavily filtered duplicates.

| Delivered or computed grid | Mean spatial RMS | SD of frame means | Mean adjacent-frame correlation |
|---|---:|---:|---:|
| 4K | 34.25 | 0.59 | 0.00052 |
| Area reduction of 4K | 30.82 | 0.59 | 0.00064 |
| Publisher's HD | 33.49 | 0.59 | 0.00051 |

[Grid statistics](grids.csv) use luma on a 10-bit code scale. HD has 8.66% higher spatial RMS than the area reduction and 2.23% lower RMS than 4K. The same take gives different texture statistics under different delivery paths. The exact filters and compression contributions are unknown. Low temporal correlation alone cannot establish separate scans of any physical frame.

### Method

Decode only the Y′ plane with FFmpeg. Both ProRes 4444 streams decode to 12-bit samples, so divide by four without expanding range. The publisher lists 10-bit HD. Decoder precision does not establish original bit depth. Compare central crops at (1792,896) of size 512² and (840,420) of size 240². Both span the same normalized area. Use OpenCV INTER_AREA for the computed HD grid. Compare mean-subtracted normalized crops across all frame pairs. Spatial RMS uses each crop's population standard deviation. The SD of means uses the sample divisor across frames.

Film grain by [freefilmgrain.org](https://freefilmgrain.org/). The [license](https://freefilmgrain.org/license/) excludes redistribution of source footage. Only derived statistics are included.
