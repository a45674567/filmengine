# Research assignment — A physically based film engine

## Mission

Act as the lead researcher for a computational film laboratory. Determine how accurately a digital camera capture can predict the appearance of a photograph or motion picture made on real film. Research the complete path from scene light to developed negative, scanned image, projected print and reflective paper print. Produce a defensible technical design, reproducible experiments and a recommendation on what to build.

**The central question is which physical mechanisms improve predictions on unseen photographs enough to justify their measurement, calibration and runtime costs.**

Use this brief independently. If available, use *Film Engine Moonshot Research v3* as a set of hypotheses to investigate. Check its sources, equations, implementation claims and priorities independently. Search for competing approaches and overlooked evidence. You may reject or replace any proposed mechanism if you can substantiate a better choice.

## Decisions your research must support

1. What can be predicted from a single linear RAW capture? Where would exposure brackets, lens metadata, measured illumination or user input materially improve the result?
2. Which properties belong to the film stock, processing lab, capture lens, scanner and print or viewing system? Which combinations can measurements actually distinguish?
3. Which mechanisms should run in a high-precision offline reference, which can be approximated for production, and which can run interactively at 4K?
4. How much of one calibrated stock profile transfers to a different roll, processing batch, camera, scanner or illumination?
5. What experiment could disprove the case for the proposed engine, even if its output looks appealing?

## Organize the investigation

Use Kodak VISION3 500T 5219, ECN-2 processing and one characterized scanner as the initial case unless better paired measurements justify another choice. Record the stock generation, backing, format, processing history and scan settings. Treat changes in those conditions as experimental variables. Use a silver-gelatin black-and-white stock as a separate control where silver scattering matters.

Draw the full forward model. Specify each stage's inputs, outputs, units, coordinate system, spectral sampling, exposure convention and uncertainty. Distinguish the direct negative scan from two other output paths, a positive transparency viewed by projection and a reflective paper print under a viewing illuminant. Identify where blur, absorption, noise and color transforms enter so the engine accounts for each effect once.

Start with two reproducible baselines on the same inputs.

- **A simple photographic baseline** using exposure controls, a fitted 3D color lookup table, measured blur and density-dependent filtered grain.
- **A spectral baseline** using published sensitivities, characteristic curves, dye absorption and a characterized scanner or print transform.

Give both baselines the same calibration data and comparable tuning effort. Compare each proposed addition against the strongest applicable baseline and the full model with that addition removed. Separate fidelity to a real reference from aesthetic preference.

## Investigate all eight tracks

For every track, identify the strongest evidence, derive or verify the governing equations, propose a minimal implementation, run a discriminating test where feasible and state what result would change your recommendation. Cover all eight in the research report even if only some merit early implementation.

### 1. Grain formation and optical enlargement

Compare opaque silver grains, continuously absorbing dye clouds and simpler statistical grain models. Derive mean transmission for homogeneous and spatially varying grain populations. Quantify the effect of radius bounds, overlapping clouds, exposure-dependent layer activation, grain shape and aperture integration. Test whether grain formation introduces edge spreading already represented by the optical or chemical model.

Compare condenser and diffuse enlargement for silver and chromogenic materials. Establish which measurements support a significant Callier effect. Keep numerical integration noise separate from physical granularity.

### 2. Emulsion optics and halation

Compare measured point-spread functions with a layered transport simulation. Investigate scattering, absorption, refractive interfaces, film support, backing and lens exit-pupil geometry. Distinguish legacy remjet, anti-halation undercoat and clear-back conditions using documented or measured construction.

Predict the full two-dimensional response to a point source at the center and edge of the frame. Vary wavelength, exposure and incidence angle. Test conservation of energy, modulation transfer and halo energy versus radius and direction. Treat critical-angle displacement as a geometric prediction. Determine experimentally where any visible peak occurs. Assess whether a small basis of spatial kernels can reproduce the reference.

### 3. Camera RGB, spectra and film exposure

Compare a direct camera-to-film mapping, smooth spectral reconstruction, an illuminant and emitter dictionary, and direct probabilistic prediction of film-layer exposures. Include matched camera RGB values generated by spectra that produce different film responses. Estimate the uncertainty that remains even for a perfect camera match.

Test daylight, tungsten, mixed illumination, narrowband LEDs, discharge lamps and clipped highlights. Use measured spectra where possible. Handle saturated channels as bounds and noisy observations with appropriate tolerance. Evaluate film exposure error, final color error, halo intensity and temporal stability. Determine when a neural approach adds value.

### 4. Sensitometry, development and inverse calibration

Separate independently measured quantities, effective fitted parameters and microscopic quantities requiring outside evidence. Establish what can be learned from exposure wedges, unexposed film, color targets, multi-contrast slanted edges, uniform fields and point sources.

Compare a compact interlayer coupling model with a reaction–diffusion model for developer depletion and inhibitor transport. Check boundary conditions, convergence, parameter sensitivity and recovery from synthetic data. Fit from multiple initializations. Report distinct parameter sets that explain the same observations and whether they disagree on unseen scenes.

### 5. Tabular crystal scattering

Determine whether oriented plate-like silver-halide crystals produce measurable effects that a calibrated effective scattering model misses. Compare spheres, representative plates and an empirical phase function under matched material loading. Examine wavelength dependence, orientation, convergence and uncertainty in crystal geometry. Identify the smallest useful wave-optics experiment and whether it changes predicted angular scattering or image sharpness enough to justify further work.

### 6. Reciprocity failure and latent-image stability

Establish measured per-channel correction curves across exposure intensity and duration. Compare empirical models with a reduced kinetic model. Check dimensional consistency, nonnegative states, silver and charge balances, external reservoirs and the fate of fading centers.

Design matched-total-exposure tests spanning short pulses, normal exposures and long exposures. Control spectrum, pulse shape, temperature and time before processing. Distinguish manufacturer exposure guidance from measured failure curves. Test whether kinetics improve predictions on unseen durations, intermittent illumination or storage delays.

### 7. Positive prints, viewing and color reproduction

Model printer illumination, filtration, negative transmission, print sensitometry and viewing conditions. Evaluate Kodak 2383 projection film separately from RA-4 reflective paper. For paper, compare simple double-pass absorption with Williams–Clapper internal reflection. Investigate optical brighteners only where substrate measurements indicate fluorescence. Check predictions against transmission or reflectance spectra and measured color under specified viewing conditions. Quantify how much of the final appearance comes from the negative, print and viewing setup.

### 8. Statistical grain calibration

Compare analytical covariance fitting, noise-power spectra, multiscale distribution matching and differentiable stochastic rendering. Examine which grain parameters remain identifiable after scanner blur, sampling and noise. Fit predicted scanner observations with a measured scanner model.

Measure the full cross-channel spectral covariance matrix across densities. Test whether spectral overlap and scanner effects explain observed correlations before introducing shared grain events. Evaluate independent physical grain realizations per film frame, stable stock response, frame registration and unwanted temporal flicker.

## Minimum experimental work

### Establish independent numerical checks

Build small, reproducible CPU experiments in double precision. If `milestone0_grain_ref.py` is available, inspect and run it against independent calculations. If it is missing, develop the checks from the equations and mark the original implementation as unverified. Continue the full investigation either way.

For a cloud of radius $r$, optical depth $\tau_r$ and absorption $q_r=1-\exp(-\tau_r)$, verify the following predictions for homogeneous Poisson centers of intensity $\lambda$ and independent radii.

$$
A_{\mathrm{eff}}(r)=\int q_r(x)\,d^2x,\qquad
\bar T=\exp[-\lambda\,\mathbb E A_{\mathrm{eff}}(r)],\qquad
D=-\log_{10}\bar T.
$$

$$
C_T(h)=\bar T^2\left[\exp\left(\lambda\,\mathbb E_r\int q_r(x)q_r(x+h)\,d^2x\right)-1\right].
$$

Test an opaque disk and a truncated Gaussian optical depth $\tau_r(x)=\tau_0\exp(-2.5\lVert x\rVert^2/r^2)$ inside the disk, zero outside. Use peak depths 1 and 2.72356, fixed and clamped log-normal radii, and target densities 0.2, 1, 2 and 3. Match the radius sampler and the effective-area integral. Include a sharp density step, translated grid and tile boundaries. Verify FFT normalization, spatial sampling, pixel aperture and aliasing against independent predictions.

Use these **provisional numerical targets** for Milestone 0. Explain any changes before evaluating the results.

| Check | Proposed criterion |
| --- | --- |
| Mean density | Absolute error below 0.005 D |
| Transmission variance | Relative error below 2% |
| Radial noise-power spectrum | Relative error below 5% over declared measurable bands, with explicit binning and error aggregation |
| Grid position | Density variation below 0.002 D between equivalent positions |
| Pixel aperture and resolution | Agreement with filtered covariance within a justified equivalence margin |
| Reproducibility | Bitwise repeatability in a fixed environment and statistical agreement across backends |

Choose sample sizes from a pilot variance estimate. Use independent realizations or account for spatial correlation. Report uncertainty on errors and classify underpowered comparisons as inconclusive. Include the exact seeds and configurations. These checks establish numerical correctness only.

Also run at least one experiment outside grain simulation. A useful option is to construct camera metamers, project them through measured film sensitivities and quantify the resulting exposure ambiguity. Another is to compare empirical and simulated point-spread functions using a documented impulse dataset.

### Design the physical validation study

Write a capture protocol another person could execute. Specify the equipment, exposure schedule, film and processing records, target geometry, lighting measurements, scan format, repeat counts and quality controls. Include a minimum-cost setup and identify what a laboratory setup would resolve.

- Measure scanner response, dark noise, flare, sharpness and repeatability independently. Preserve original linear data when available. Record all automatic corrections.
- Separate characterization, calibration, validation and blind-test data. Keep related frames together. Reserve a different roll and processing batch for the blind test where practical. Freeze model choices before opening it.
- Include textured scenes, skin tones, foliage, high-contrast highlights, night lighting and motion sequences alongside charts. Declare the color transform, reference white and viewing conditions used for comparisons.
- Report median and tail color errors, characteristic-curve residuals, edge profiles, halo energy, grain statistics and temporal behavior. Compare model errors with variation between repeat film captures and repeat scans.
- Design a randomized, blinded comparison with colorists and general viewers. Ask which rendering matches the real reference most closely and collect preference separately. Predefine the unit of analysis, sample-size rationale and uncertainty calculation.

If physical samples are unavailable, use documented public measurements and clearly labeled synthetic experiments. List missing evidence and the smallest capture session that would resolve each important uncertainty.

### Evaluate practical deployment

Design one stock profile shared by the offline reference, production renderer and interactive preview. Specify which parameters are physical, which are fitted and which are artistic controls. Propose a portable representation for curves, spectral tables, spatial kernels and grain statistics.

Benchmark available hardware at declared resolutions, including 3840 × 2160 where feasible. Report hardware, precision, sample count, warm-up, median and tail frame times, peak memory and error against the reference. Separate precomputation, training and rendering costs. Label unmeasured performance as an estimate. Check Metal, WebGPU, CUDA and relevant library support against current documentation before recommending a backend.

## Evidence and deliverables

Prioritize original papers, manufacturer technical publications, standards, measured datasets and official software documentation. Check publication identifiers, revisions, implementation availability and licenses. Distinguish measured stock data from representative materials and illustrative assumptions. For each consequential claim, record a source or reproducible calculation, confidence, limitations and any conflicting evidence.

Return a self-contained research package with the following files.

| File | Required contents |
| --- | --- |
| `decision.md` | One-page recommendation, strongest evidence, three largest uncertainties and the next experiment most likely to change the decision |
| `research.md` | Forward-model diagram, all eight investigations, competing methods, equations, findings, limitations and sources |
| `evidence.csv` | Claim, source URL or DOI, revision or page, evidence type, confidence and applicability to the selected stock |
| `experiments/` | Runnable code, environment details, commands, seeds, input provenance, raw results and plots comparing predictions with observations |
| `capture_protocol.md` | Repeatable acquisition procedure, equipment, sample allocation, controls, data split and blind evaluation |
| `roadmap.md` | Proposed 12-week first cycle, later research, dependencies, staffing and cost assumptions, measurable exit criteria and reasons to stop |

End with a decision table covering every track. Recommend **build now**, **approximate**, **defer** or **drop**. For each choice, give the measured benefit or current evidence gap, cost, dependencies and the result that would reverse the decision.

The assignment is complete when a second researcher can reproduce the numerical findings, identify which conclusions still depend on physical measurements and decide what to fund first.
