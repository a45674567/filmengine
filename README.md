# Film engine · Research roadmap

**Can a single RAW predict a developed Kodak VISION3 500T negative?** We can simulate the chain and check parts of it against published curves. The decisive experiment still needs synchronized camera originals and ungraded 5219 scans from a held-out roll.

[Run the engine](#getting-started) · [Reproduce the studies](#reproduction-guide) · [Browse findings](research/) · [Read the full brief](#complete-research-brief) · [Plan the capture](research/validation/)

## Where the project stands

| Evidence | Finding | Limit |
|---|---|---|
| [Milestone 0](research/01-grain/) | All six CPU criteria passed across 24 model and density conditions. The main run used 1,532,640 fields. | GPU parity and physical grain calibration remain open. |
| [Optics](research/02-optics/) | Spatial response RMSE fell from 0.1742 to 0.0635. | Interleaved frequencies on one published chart. |
| [Camera](research/03-camera/) | A 3 × 3 matrix reduced mean simulated skin error from 0.164 to 0.106 EV at 3200 K. | Sony sensitivity data and simulated spectra. |
| [Negative](research/04-negative/) | The fitted neutral spectrum has 0.00556 D RMS residual. | Only a single midscale neutral constrains dye scales. |
| [Viewing](research/07-viewing/) | The pink highlight cast fell from 12.55 to under 0.011 codes of peak channel spread on the 3200 K neutral ramp. | Tests the viewer on neutral inputs. |
| [Milestone 1](research/validation/) | [144 consecutive 5219 frames](research/validation/motion/) confirm the direction of the single-frame color result within one normal ECN-2 take. [Five rescanned targets](validation/m1/) exercise alignment and repeatability. | No verified same-device 5219 repeats with paired native RAW and linear references. |

**Next decision** — verify one normal ECN-2 pair and measure scanner repeatability before funding further physical complexity. The [source register](validation/README.md#which-files-are-worth-acquiring) identifies which public material can answer each question.

## PhysicsNeMo experiments

- [Scanner repeatability](research/validation/scanner/) uses NVIDIA PhysicsNeMo to measure the spatial power of noise in repeated scans. The synthetic test recovered scanner RMS within 0.41% and between-frame variance within 0.13%. In [11 physical dosimetry scans](research/validation/scanner/public/), brightness drift reached 371 counts even where spatial RMS was only 76 counts. The 5219 scanner still needs its own measurements.
- [Preview benchmark](research/performance/physicsnemo/) compares a trained Fourier Neural Operator and a scanner lookup table against the exact negative model. The operator exceeded the provisional density tolerance on all three Sony scenes. The optional `--scanner-lut` path reduced the total measured render time from 32.41 to 22.17 seconds across those scenes. The exact spectral calculation remains the default.

See [engine options](film5219/README.md#scanner-options) for commands. The standard renderer has no PyTorch dependency.

## System architecture

```mermaid
flowchart LR
    A[Camera RAW] --> B[Linear camera RGB]
    B --> C[Relative layer exposure]
    L[Measured spectra] --> C
    C --> D[Spatial response]
    D --> E[Characteristic curves and grain]
    E --> F[Spectral negative]
    F --> G[Linear scanner transmission]
    G --> H[Positive viewer]
    F -. planned .-> I[Projected print]
    F -. planned .-> J[Reflective print]
```

Calibrate the negative in density space. Score the viewer separately so display choices cannot conceal errors in the negative. Keep physical units, fitted parameters and creative controls separate in each experiment.

## Twelve-week roadmap

The schedule begins when capture access is available. Weeks describe a proposed first cycle. A prototype can exist before its measurement gate passes.

| Stage | Status | Deliverable | Advance when |
|---|---|---|---|
| M0 · Reference | CPU passed | [FP64 grain and covariance checks](research/01-grain/) | The CPU reference is ready. Repeat the tests on any new GPU backend. |
| M1 · Weeks 1–2 | Partial | [Chart sequence, registration and scanner controls](research/validation/) | Qualify one synchronized RAW and 5219 pair, verify exposure and transfer, then repeat scans on the same instrument. |
| M2 · Weeks 3–4 | Prototype | [Camera projection](research/03-camera/) and [deterministic negative](research/04-negative/) | Beat matrix plus curves and LUT baselines on held-out density beyond measurement uncertainty. |
| M3 · Weeks 5–6 | Simulated | [Grain statistics](research/08-statistics/) | Match aperture RMS, cross-channel spectra and independent flats after separating scanner noise. |
| M4 · Weeks 7–8 | Chart fit | [Halation and adjacency](research/02-optics/) | Predict unseen radial energy and edge profiles across field position and contrast. |
| M5 · Weeks 9–10 | Viewer ready, prints open | [Positive viewing and prints](research/07-viewing/) | Validate projected and reflective positives separately under recorded viewing conditions. |
| M6 · Weeks 11–12 | CPU baseline | [Deployment](research/performance/) and [blind evaluation](research/validation/) | Freeze the model, report 4K timing and memory, then score fidelity and preference separately. |

**Later research** — prioritize [spectral ambiguity](research/03-camera/), [crystal scattering](research/05-crystals/) or [exposure duration](research/06-reciprocity/) when a measured residual justifies the work. Retain the simpler model for a statistical tie.

## Getting started

Run from this checkout using Python 3.12 on Linux.

```sh
cd film5219
python -m pip install -r requirements.txt
python -m unittest
python check_public.py
```

## Research question and scope

Which physical mechanisms improve prediction on an unseen film frame enough to justify measuring and computing them? Start with a 35 mm 5219 negative processed in ECN-2. Keep camera calibration, stock generation, lab, scanner and display separate. A scanned negative, a projected positive and a paper print require different measurements. This implementation reaches a simulated scan and a comparison view. The original eight-track research plan appears in full below.

**Current recommendation** — fund paired captures and scanner characterization first. Public curves improved the match to the published spatial response. The corrected viewer preserves neutral highlights. Neither result measures agreement with a blind roll.

| Track | Decision | Evidence and next test |
|---|---|---|
| Grain formation | Keep the reference simulation | Check spectra and apertures against analytic covariance. Compare with measured film flats before adopting microscopic rendering. |
| Emulsion optics | Approximate blur | Effective MTF fits the printed response better. Measure point tails and field dependence before adding halation. |
| Camera and spectra | Use an illuminant-specific matrix as the baseline | A simulated Sony skin holdout favors the matrix. Test mixed emitters, clipped channels and other cameras. |
| Sensitometry | Build the negative path | A midscale spectrum constrains diagonal dye scales. Expose color wedges to test cross-layer coupling. |
| Crystal scattering | Defer | Require improvement over measured spatial kernels on an independent silver-film control. |
| Reciprocity and storage | Defer | Compare equal exposures at different durations and processing delays. |
| Prints and viewing | Keep a diagnostic viewer | Measure print stocks, projection light and paper reflectance independently. |
| Statistical grain | Use an aperture-matched approximation | Measure density-dependent channel covariance, spatial spectra and repeat scans. |

## Reproduction guide

The following steps start at the repository root. Commands in parentheses run in a subshell. The [validation archive](validation/README.md) preserves the earlier prototype and its own scripts for reproducing historical numbers. Use [film5219](film5219/) for new renders. Outputs written by the build and simulation scripts replace the corresponding local fixtures, so run those experiments in a clean checkout.

### 1. Prepare the environment and check the records

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r film5219/requirements.txt
export OPENBLAS_NUM_THREADS=1
(cd film5219 && python -m unittest -v)
(cd validation && python data.py && python verify.py)
```

The offline checks verify included data hashes, sample counts, uncertainty intervals, spatial calibration and renderer behavior. Use [validation/manifest.json](validation/manifest.json) to audit downloads. External images, film scans, PDFs and camera response tables stay with their providers. Review the linked terms before running network steps.

### 2. Test the mathematical reference

The [Milestone 0 report](research/01-grain/) covers fixed and variable radii, opaque disks, both optical depths, sharp steps, aliasing, thread repeatability and tile boundaries. One aperture interval was inconclusive in the first run. A fresh 32,768-field replication resolved it under the original limit. The [offline verifier](validation/m0/verify.py) checks the published records without a compiler.

```sh
python validation/m0/verify.py
```

For full regeneration, follow the [experiment instructions](validation/m0/) using a Linux host with GCC, OpenMP and 7 GiB of free space.

**Historical controls.** Read the [initial numerical audit](film5219/REVIEW.md) alongside the [larger experiment](validation/results.txt). The early high-density trial was underpowered. The later study used 265,500 independent periodic tiles across four densities. For each density, estimate optical density from mean transmission, compare variance with the Poisson prediction and repeat after a half-pixel translation. The recorded individual 95% intervals fit inside 0.005 D, 2% and 0.002 D respectively. This covers the tested cloud model and sampling grid only.

```sh
(cd validation && python audit.py && python summarize.py && python verify.py)
(cd film5219 && python metamers.py)
```

[Frequency bins](validation/spectrum.csv) and [aperture results](validation/aperture.csv) test spatial statistics. To regenerate raw realizations, follow the [OpenMP recipe](validation/README.md#reproduce) with at least 512 MiB of temporary storage. The [metamer test](film5219/metamers.py) constructs distinct spectra that match the same synthetic camera RGB. It demonstrates why a unique film exposure cannot generally be recovered.

### 3. Establish controls and audit public evidence

```sh
(cd validation && python sheets.py && python plot.py && python verify.py)
python -m pip install PyMuPDF==1.26.6
(cd validation && python data.py spectral cml kodak gold)
(cd validation && python transfer.py && python compare.py && python revisions.py && python gold_control.py)
```

The first line works offline. Subsequent commands fetch optional inputs or use that cache. The [source survey](validation/README.md) documents each acquisition and its constraints. The Sony matrix trained on 1,269 Munsell spectra averaged 0.106 EV error on 100 simulated NIST skin samples at 3200 K versus 0.164 with white scaling. [Color transfer results](validation/transfer.csv) include both illuminants. In delivered Válvula DPX codes, fitting neutrals increased Alexa chromatic patch error from 30.98 to 33.67 and reduced Epic error from 72.15 to 62.78. The DPX files contain grading. Gold 200 is a separate ingestion control.

### 4. Build the stock profile and simulate a negative

```sh
(cd film5219 && python build_public.py && python check_public.py)
(cd film5219 && python -c "import numpy as np; np.save('flat.npy',np.ones((128,192,3)))")
(cd film5219 && python run.py scan public_5219.npz flat.npy negative.npy --seed 42)
```

1. Integrate spectral exposure over 400–700 nm or provide three relative linear layer exposures. One represents chart zero. The spectral reference uses a unit-peak 3200 K Planck spectrum.
2. Apply unit-sum blur kernels on an 8 µm grid. [Held-out frequency RMSE](validation/mtf.csv) fell from 0.1742 to 0.0635 using interleaved samples of one chart.
3. Convert each layer to stops, interpolate the characteristic curves, subtract minimum density and add seeded density noise if enabled. At a 48 µm aperture the [nine simulated RMS checks](film5219/public_checks.txt) differed from target by at most 0.75%.
4. Combine dye densities with base density. The [neutral fit](film5219/profile_fit.txt) has 0.00556 D RMS residual. Compute spectral transmission as ten raised to negative density, integrate against proxy scanner sensitivities and blur the scan. Save linear transmission before viewing.

See [the implementation notes](film5219/README.md) for profile origins and [the fixture schema](film5219/ORIGINAL.md) for replacing synthetic measurements.

### 5. Develop camera originals and diagnose the viewer

```sh
(cd film5219 && python develop.py ../validation/cache/gold.zip results --negatives)
(cd film5219 && python gallery.py results && python highlight_check.py results)
```

For the Sony control, subtract sensor black, normalize by usable range, combine greens, apply recorded white balance and preserve a clipping mask. Project camera RGB to film layers, set one exposure for both branches, and reuse the public negative when comparing viewer versions. The [highlight report](film5219/HIGHLIGHTS.md) explains the 257-point neutral correction. On a 501-sample 3200 K ramp, peak channel spread fell from 12.55 to 0.011 sRGB codes or less. Inspect [measurements and coordinates](research/07-viewing/highlights/) alongside generated PNGs. Bright colored objects can also shift.

For the [controlled tungsten portraits and five night scenes](research/03-camera/tungsten/), use the dedicated ARRI and DNG workflow. It records source hashes, exposure choices and white-balance evidence and produces a three-way comparison viewer. The images stay local under their source terms.

### 6. Measure cost and plan the blind study

```sh
(cd validation && python benchmark.py)
```

The [historical CPU benchmark](validation/benchmark.txt) used a synthetic 3840 × 2160 input with one warm-up and three timed runs. Median time was 11.46 s and peak RSS was about 2.22 GiB. This measures the archived prototype. Interactive GPU performance remains open.

Use the [capture design](validation/README.md#the-next-experiment-that-can-change-the-decision) and [12-week sequence](film5219/REVIEW.md#recommended-12-week-sequence). Record synchronized RAW and ungraded scan pairs. Split calibration, model selection and blind evaluation by whole roll and scene. Compare against a matrix with tone curves and a LUT in calibrated density space. Require improvement beyond repeat-scan and repeat-frame variation. Evaluate preference separately.

## Complete research brief

The [standalone brief](research/brief.md) is reproduced here in full. The guide above reports progress. Proposed experiments and deliverables below remain objectives wherever results are absent.

### Research assignment — A physically based film engine

### Mission

Act as the lead researcher for a computational film laboratory. Determine how accurately a digital camera capture can predict the appearance of a photograph or motion picture made on real film. Research the complete path from scene light to developed negative, scanned image, projected print and reflective paper print. Produce a defensible technical design, reproducible experiments and a recommendation on what to build.

**The central question is which physical mechanisms improve predictions on unseen photographs enough to justify their measurement, calibration and runtime costs.**

Use this brief independently. If available, use *Film Engine Moonshot Research v3* as a set of hypotheses to investigate. Check its sources, equations, implementation claims and priorities independently. Search for competing approaches and overlooked evidence. You may reject or replace any proposed mechanism if you can substantiate a better choice.

### Decisions your research must support

1. What can be predicted from a single linear RAW capture? Where would exposure brackets, lens metadata, measured illumination or user input materially improve the result?
2. Which properties belong to the film stock, processing lab, capture lens, scanner and print or viewing system? Which combinations can measurements actually distinguish?
3. Which mechanisms should run in a high-precision offline reference, which can be approximated for production, and which can run interactively at 4K?
4. How much of one calibrated stock profile transfers to a different roll, processing batch, camera, scanner or illumination?
5. What experiment could disprove the case for the proposed engine, even if its output looks appealing?

### Organize the investigation

Use Kodak VISION3 500T 5219, ECN-2 processing and one characterized scanner as the initial case unless better paired measurements justify another choice. Record the stock generation, backing, format, processing history and scan settings. Treat changes in those conditions as experimental variables. Use a silver-gelatin black-and-white stock as a separate control where silver scattering matters.

Draw the full forward model. Specify each stage's inputs, outputs, units, coordinate system, spectral sampling, exposure convention and uncertainty. Distinguish the direct negative scan from two other output paths, a positive transparency viewed by projection and a reflective paper print under a viewing illuminant. Identify where blur, absorption, noise and color transforms enter so the engine accounts for each effect once.

Start with two reproducible baselines on the same inputs.

- **A simple photographic baseline** using exposure controls, a fitted 3D color lookup table, measured blur and density-dependent filtered grain.
- **A spectral baseline** using published sensitivities, characteristic curves, dye absorption and a characterized scanner or print transform.

Give both baselines the same calibration data and comparable tuning effort. Compare each proposed addition against the strongest applicable baseline and the full model with that addition removed. Separate fidelity to a real reference from aesthetic preference.

### Investigate all eight tracks

For every track, identify the strongest evidence, derive or verify the governing equations, propose a minimal implementation, run a discriminating test where feasible and state what result would change your recommendation. Cover all eight in the research report even if only some merit early implementation.

#### 1. Grain formation and optical enlargement

Compare opaque silver grains, continuously absorbing dye clouds and simpler statistical grain models. Derive mean transmission for homogeneous and spatially varying grain populations. Quantify the effect of radius bounds, overlapping clouds, exposure-dependent layer activation, grain shape and aperture integration. Test whether grain formation introduces edge spreading already represented by the optical or chemical model.

Compare condenser and diffuse enlargement for silver and chromogenic materials. Establish which measurements support a significant Callier effect. Keep numerical integration noise separate from physical granularity.

#### 2. Emulsion optics and halation

Compare measured point-spread functions with a layered transport simulation. Investigate scattering, absorption, refractive interfaces, film support, backing and lens exit-pupil geometry. Distinguish legacy remjet, anti-halation undercoat and clear-back conditions using documented or measured construction.

Predict the full two-dimensional response to a point source at the center and edge of the frame. Vary wavelength, exposure and incidence angle. Test conservation of energy, modulation transfer and halo energy versus radius and direction. Treat critical-angle displacement as a geometric prediction. Determine experimentally where any visible peak occurs. Assess whether a small basis of spatial kernels can reproduce the reference.

#### 3. Camera RGB, spectra and film exposure

Compare a direct camera-to-film mapping, smooth spectral reconstruction, an illuminant and emitter dictionary, and direct probabilistic prediction of film-layer exposures. Include matched camera RGB values generated by spectra that produce different film responses. Estimate the uncertainty that remains even for a perfect camera match.

Test daylight, tungsten, mixed illumination, narrowband LEDs, discharge lamps and clipped highlights. Use measured spectra where possible. Handle saturated channels as bounds and noisy observations with appropriate tolerance. Evaluate film exposure error, final color error, halo intensity and temporal stability. Determine when a neural approach adds value.

#### 4. Sensitometry, development and inverse calibration

Separate independently measured quantities, effective fitted parameters and microscopic quantities requiring outside evidence. Establish what can be learned from exposure wedges, unexposed film, color targets, multi-contrast slanted edges, uniform fields and point sources.

Compare a compact interlayer coupling model with a reaction–diffusion model for developer depletion and inhibitor transport. Check boundary conditions, convergence, parameter sensitivity and recovery from synthetic data. Fit from multiple initializations. Report distinct parameter sets that explain the same observations and whether they disagree on unseen scenes.

#### 5. Tabular crystal scattering

Determine whether oriented plate-like silver-halide crystals produce measurable effects that a calibrated effective scattering model misses. Compare spheres, representative plates and an empirical phase function under matched material loading. Examine wavelength dependence, orientation, convergence and uncertainty in crystal geometry. Identify the smallest useful wave-optics experiment and whether it changes predicted angular scattering or image sharpness enough to justify further work.

#### 6. Reciprocity failure and latent-image stability

Establish measured per-channel correction curves across exposure intensity and duration. Compare empirical models with a reduced kinetic model. Check dimensional consistency, nonnegative states, silver and charge balances, external reservoirs and the fate of fading centers.

Design matched-total-exposure tests spanning short pulses, normal exposures and long exposures. Control spectrum, pulse shape, temperature and time before processing. Distinguish manufacturer exposure guidance from measured failure curves. Test whether kinetics improve predictions on unseen durations, intermittent illumination or storage delays.

#### 7. Positive prints, viewing and color reproduction

Model printer illumination, filtration, negative transmission, print sensitometry and viewing conditions. Evaluate Kodak 2383 projection film separately from RA-4 reflective paper. For paper, compare simple double-pass absorption with Williams–Clapper internal reflection. Investigate optical brighteners only where substrate measurements indicate fluorescence. Check predictions against transmission or reflectance spectra and measured color under specified viewing conditions. Quantify how much of the final appearance comes from the negative, print and viewing setup.

#### 8. Statistical grain calibration

Compare analytical covariance fitting, noise-power spectra, multiscale distribution matching and differentiable stochastic rendering. Examine which grain parameters remain identifiable after scanner blur, sampling and noise. Fit predicted scanner observations with a measured scanner model.

Measure the full cross-channel spectral covariance matrix across densities. Test whether spectral overlap and scanner effects explain observed correlations before introducing shared grain events. Evaluate independent physical grain realizations per film frame, stable stock response, frame registration and unwanted temporal flicker.

### Minimum experimental work

#### Establish independent numerical checks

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

#### Design the physical validation study

Write a capture protocol another person could execute. Specify the equipment, exposure schedule, film and processing records, target geometry, lighting measurements, scan format, repeat counts and quality controls. Include a minimum-cost setup and identify what a laboratory setup would resolve.

- Measure scanner response, dark noise, flare, sharpness and repeatability independently. Preserve original linear data when available. Record all automatic corrections.
- Separate characterization, calibration, validation and blind-test data. Keep related frames together. Reserve a different roll and processing batch for the blind test where practical. Freeze model choices before opening it.
- Include textured scenes, skin tones, foliage, high-contrast highlights, night lighting and motion sequences alongside charts. Declare the color transform, reference white and viewing conditions used for comparisons.
- Report median and tail color errors, characteristic-curve residuals, edge profiles, halo energy, grain statistics and temporal behavior. Compare model errors with variation between repeat film captures and repeat scans.
- Design a randomized, blinded comparison with colorists and general viewers. Ask which rendering matches the real reference most closely and collect preference separately. Predefine the unit of analysis, sample-size rationale and uncertainty calculation.

If physical samples are unavailable, use documented public measurements and clearly labeled synthetic experiments. List missing evidence and the smallest capture session that would resolve each important uncertainty.

#### Evaluate practical deployment

Design one stock profile shared by the offline reference, production renderer and interactive preview. Specify which parameters are physical, which are fitted and which are artistic controls. Propose a portable representation for curves, spectral tables, spatial kernels and grain statistics.

Benchmark available hardware at declared resolutions, including 3840 × 2160 where feasible. Report hardware, precision, sample count, warm-up, median and tail frame times, peak memory and error against the reference. Separate precomputation, training and rendering costs. Label unmeasured performance as an estimate. Check Metal, WebGPU, CUDA and relevant library support against current documentation before recommending a backend.

### Evidence and deliverables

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
