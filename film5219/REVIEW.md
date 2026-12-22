# 5219 film engine | Technical review and build decision

**Fund the paired capture study and a negative-scan prototype. Keep the claim of a calibrated 5219 match open.** The agent's strongest decision was to prioritize measurable sensitometry, spatial response and grain. Its biggest evidence gap is that neither baseline has been scored on real paired scenes. The submitted text names scripts and files but contains summaries only. The accompanying experiments are independent of those scripts.

## What changes the build decision

**Backings and halation.** Keep legacy and AHU profiles separate in the data, then test whether sharing fitted parameters degrades predictions. Kodak documents the construction change in its [AHU bulletin](https://www.kodak.com/content/pdfs/AHU-talking-points.pdf) and [2026 5219 technical data](https://www.kodak.com/content/products-brochures/motion-picture/KODAK-VISION3-5219-7219-technical-information.pdf). Construction alone establishes neither a measurable change in halo amplitude nor a change in speed.

For a ray scattered inside a parallel base, the round-trip lateral displacement is
$2t\tan\theta$. At the critical angle for an ideal base–air interface this becomes $2t/\sqrt{n^2-1}$. It is already a radial distance from the source. The pasted table halves it a second time. The two example acetate cases yield **232.8 and 236.1 µm**. Neither is a measured 5219 radius, a guaranteed peak or an upper bound. More oblique rays travel further. A direct ray entering from air through parallel interfaces also needs redirection to exceed the rear critical angle. Fit whole profiles and compare encircled energy plus azimuthal residuals. No ring is hard-coded in the prototype.

**Grain normalization.** In the given scale family, effective cloud area scales as radius squared. For log radius distributed normally with mean 0 and standard deviation 0.35, clamping draws to [0.4, 2] yields E[r²] = 1.2450464. At peak optical depth 2.72356 the effective area is **2.16865**, up **24.50%** from 1.74182. Rejection truncation instead gives a ratio of 1.18243. The reported 21.0% may reflect a small subsample. Check the sampler and averaging code before using its value to set density.

**Metamerism.** Three known, fixed emitter basis spectra determine three amplitudes only if the camera response matrix on that basis has full rank, usable conditioning and unclipped data. That test says little about unknown emitters. The pasted +0.84 stop example uses proxy curves. It establishes possibility, not typical 5219 error. In my separate linear-programming test, reflectances between zero and one with adjacent 10 nm samples differing by at most 0.03 matched the same synthetic RGB gray, yet the extreme red-layer exposures differed by 0.705 stops at 3200 K and 0.865 at 5500 K. These bounds depend on the synthetic camera, blackbody spectra, approximate film curves and imposed reflectance constraints. Each channel has its own optimizing pair. Test real scene prevalence separately. Bracket clipping-sensitive scenes and preserve saturation masks.

**Measurement standards.** [ISO 9236-3](https://www.iso.org/standard/24296.html) covers mammography. A 0.02 D decision threshold or processing delay borrowed from it requires independent justification for motion-picture film. Start with the lab's process controls and measured repeatability. Do not infer a specific color or contrast benefit from the scalar paper density ratio. Require measured print spectra and distinguish relative paper-white density from absolute density. At zero relative density the table's ratio is undefined.

## Independent grain experiment

Each sample unit was an independent periodic 16 × 16 tile at 128 × 128 resolution. Grain radius was one, peak optical depth 2.72356, and the Gaussian was cut at one radius. Centers were continuous, with Poisson counts and paired half-pixel shifts in both axes. The estimator takes minus log base ten of pooled transmission. Uncertainty uses between-tile variation and a first-order delta approximation. Figures below give individual 95% intervals, with no simultaneous claim across metrics or densities.

| Target D | Tiles | Density error ± half-width | Variance error ± half-width | Both intervals inside ±0.005 D and ±2%? |
|---:|---:|---:|---:|---|
| 0.2 | 300 | −0.00056 ± 0.00303 | −0.19 ± 0.39% | Yes |
| 1 | 1,500 | −0.00146 ± 0.00341 | +0.56 ± 1.19% | Yes |
| 2 | 4,400 | +0.00123 ± 0.00373 | −0.87 ± 1.86% | Density only |
| 3 | 12,000 | +0.00291 ± 0.00409 | −2.91 ± 3.04% | Inconclusive |

All four half-shift comparisons were comfortably within 0.002 D. A global translation test cannot certify a cell-based shader's seams. Test that implementation separately.

**250 trials are insufficient for the proposed precision at D ≥ 1.** Integrating the sampled covariance predicts approximate 95% half-widths of 0.0084, 0.0160 and 0.0283 D at D = 1, 2 and 3 with 250 such tiles. About 713, 2,559 and 8,000 tiles respectively yield a half-width near 0.005 D. Demonstrating equivalence requires room for the observed offset too. Choose a precision target and stopping rule before the next trial.

**Spatial spectrum.** Parseval's identity checks total power. A spectrum with the wrong shape can still pass. I compared 500 independent D = 1 fields against sampled analytical covariance in 16 radial bands, excluding DC and frequencies at or beyond 4 cycles per radius. Maximum observed band error was 1.86%. Fifteen of sixteen Bonferroni-adjusted intervals lay inside ±5%. The lowest band still needs more evidence. These are simulated point-sample results. The box-aperture variance reduction depends on pitch, radius and density.

## Recommended 12-week sequence

1. **Weeks 1–3.** Lock the scanner, capture paired linear RAW and negative measurements, and characterize independent scan repeats. Acquire matched exposures of the same scenes on separate rolls of each generation. A single roll cannot compare two manufactured backings. Keep lens, field angle, aperture, flare, exposure and lab as consistent as possible. Log storage age and lot as confounders. Use D-96 separately for a Double-X control.
2. **Weeks 4–6.** Establish the LUT and spectral baselines with equal tuning budgets. Fit one generation first. Use roll A for characterization and fitting on disjoint frames, B for model selection and C from a separate run for blind evaluation. Three rolls total support this design for one generation only. To repeat the split for both, budget at least six 5219 rolls plus the optional control. One blind roll per generation still cannot establish population-wide transfer.
3. **Weeks 7–9.** Compare compact spatial kernels, adjacency and grain independently. Measure points at the center and corners across exposure and color. Estimate the scanner's spatial response independently. Record flat pairs at each density, retaining alignment and repeat noise. Test shared versus generation-specific parameters. Keep 2383 projection and RA-4 reflection separate and budget actual prints and measurement time if these are acceptance criteria.
4. **Weeks 10–12.** Freeze profiles. Compare paired scene errors against both baselines and repeat-capture variation. Report uncertainty by scene and roll, with fidelity and preference as separate viewer questions. Evaluate cross-generation transfer separately. Do not select the winning architecture on the blind roll.

| Track | Decision now | Evidence that would change it |
|---|---|---|
| 1. Grain formation | Maintain an offline statistical reference | Evidence that higher-order grain shape changes blind matches at intended magnification |
| 2. Transport | Fit a compact point response | Repeatable field-dependent or asymmetric residuals after controlling scanner and lens |
| 3. Spectral inference | Accept measured spectra or calibrated layer exposures first | Paired mixed-light data show a learned model improves film exposure prediction |
| 4. Sensitometry | Build and measure first | Compact coupling leaves reproducible contrast-dependent edge errors |
| 5. Crystal optics | Defer | Angle and wavelength errors survive empirical spatial fitting and crystal inputs are constrained |
| 6. Kinetics | Defer | Empirical corrections fail on independent pulse or long-exposure tests |
| 7. Printing | Design separate branches, validate after negative scan | Real print targets and viewing conditions are available |
| 8. Grain calibration | Fit at the scanner output initially | Held-out scans show that an intrinsic film model transfers better across scanners |

**Decision rule.** Advance a module if it reduces held-out error by a predeclared practically meaningful margin beyond measurement variability, or improves blinded fidelity without unacceptable regressions. If results are indistinguishable, retain the cheaper baseline. Keep preference-only changes as creative controls.
