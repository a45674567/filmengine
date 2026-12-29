# Film sequence controls

[Milestone 1](../) · [Reproduction](../../../validation/m1/) · [Video manifest](../../../validation/m1/motion.json)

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
