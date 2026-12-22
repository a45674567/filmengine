# 5219 highlight balance • same-negative comparison

**Before** is the previously delivered public 5219 profile. **After** uses the identical negative with a new neutral calibration in the positive viewing transform. Each scene was developed from the same digital Sony A7C II ARW. Both views use the recorded white balance, 5500 K projection, the previous gain and the same grain seed (5219, 5220 and 5221 respectively). The archived public negatives match the recomputed float32 arrays exactly. The before PNGs match the earlier public renderings pixel for pixel.

## Cause and correction

The old inversion balanced the negative at middle gray and used one local matrix averaged across the synthetic and published profiles. The channels diverged above gray even when the input layers received identical exposure. At +2 EV, a uniform, grain-free patch read RGB 216.67, 204.81, 211.06 on a floating 0–255 sRGB scale. Substituting the public profile's own local slopes alone reduced the channel spread from 11.86 to about 1.16 codes. Some error remained because the response varies with exposure.

The new viewer measures the public profile on 257 equal-layer, grain-free flat fields from zero stops to the end of its characteristic curve. Before the highlight shoulder it subtracts the interpolated color offset of a neutral patch at the same weighted log exposure. It preserves that exposure coordinate, and applies no correction at or below middle gray. The same curve applies to every image for a given profile and camera transform. No image-region mask, per-scene white adjustment or manual tint was used. Bright colored pixels can also change slightly.

## Results

The 501-point neutral check spans 0 to +5 stops. At 5500 K the maximum RGB channel spread fell from 11.87 to 0.011 codes or less before 8-bit rounding. At 3200 K it fell from 12.55 to 0.011 codes or less. The +2 EV patch at 5500 K now reads RGB 208, 208, 208.

| Region | Before mean sRGB | After mean sRGB | Weighted encoded brightness before → after |
|---|---|---|---|
| Barn siding | 206.1, 193.8, 189.1 | 197.7, 196.7, 186.3 | 196.08 → 196.16 |
| Sunflower petals | 214.2, 155.0, 19.5 | 211.7, 156.4, 16.2 | 157.83 → 158.05 |
| Gladiolus sky | 218.2, 215.4, 229.4 | 208.8, 218.4, 226.9 | 216.96 → 216.96 |

Brightness here uses weights 0.2126, 0.7152 and 0.0722 on encoded RGB. It is a display statistic. The real scene regions are not certified neutral targets. The correction tests neutrality in this viewer. Fidelity to real 5219 still needs a matched negative.

Folders 13, 17 and 18 correspond to Barn, Sunflowers and Gladiolus. Each contains raw.png, public_before.png, public.png, sensor_clip.png and settings.json. The linear negative files are unchanged and omitted from this archive. The root CSV files contain neutral ramps and exact crop positions. The separate offline Compare.html uses JPEG previews. Use the lossless PNGs for pixel analysis.

Source photographs by [DhaliwalX](https://github.com/DhaliwalX/gold200-dataset). The digital ARWs were developed, color transformed, cropped and assembled into comparative images. The photos and adaptations are distributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
