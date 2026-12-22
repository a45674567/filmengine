# 03 · Camera RGB, spectra and film exposure

[Roadmap](../../README.md) / [Research library](../) / [Tungsten and night study](tungsten/)

## How much information survives?

The [metamer experiment](../../film5219/metamers.csv) found two smooth reflectances that matched a synthetic camera yet differed by 0.705 EV in the red film layer at 3200 K. That bound depends on the camera proxy and reflectance constraints. Run `cd film5219 && python metamers.py`.

The [Sony study](../../validation/transfer.csv) integrates measured camera sensitivity and film traces for 1,269 Munsell training reflectances and 100 held-out skin spectra. Mean absolute layer errors in EV for the OwlMightyCh trace follow.

| Source | White scaling | Matrix | Root polynomial |
|---|---:|---:|---:|
| 3200 K blackbody | 0.164 | 0.106 | 0.116 |
| 5500 K blackbody | 0.173 | 0.116 | 0.127 |

The matrix wins on these samples. The blue channel alone still averages 0.188 EV at 3200 K. Review the [source terms](../../validation/README.md) and run `cd validation && python data.py spectral && python transfer.py`. See the [RAW ingestion control](../../validation/gold_control.csv) for sensor ranges and clipping on a separate stock.

The [night study](tungsten/) uses a different RGB approximation for several camera bodies. Assess mixed emitters with measured spectra, clipped-channel masks and paired captures before training a spectral estimator. Score prediction of film exposure on complete held-out scenes.
