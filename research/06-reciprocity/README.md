# 06 · Reciprocity and latent-image stability

[Roadmap](../../README.md) / [Research library](../)

**Deferred.** The [current negative model](../../film5219/engine.py) depends on integrated exposure. The observed night scenes lack duration-matched film controls. They cannot identify a reciprocity correction.

## Proposed experiment

Use one illuminant with measured spectral output. Hold radiant exposure constant while changing irradiance and duration. Verify shutter timing, source flicker and filtration. Repeat across toe, midscale and shoulder, interleaving a reference exposure. Randomize order within each roll. Vary processing delay in a separate series with temperature and humidity recorded.

Measure changes in per-channel density and contrast against repeat frames and scans. Fit an empirical duration correction first. Test a kinetics model only if systematic errors persist on unseen durations and rolls. The [capture design](../validation/) defines the holdout and scanner controls.

[Questions and proposed methods](../brief.md#6-reciprocity-failure-and-latent-image-stability)
