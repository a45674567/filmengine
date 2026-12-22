# Milestone 0 · Grain reference validation

This is an independent FP64 implementation of the [research criteria](../../research/brief.md#establish-independent-numerical-checks). The original standalone reference was unavailable. The tests concern stochastic geometry in units of the nominal radius. Actual 5219 grain measurements and a GPU implementation are separate experiments.

## First stage · Pilot and sampling plan

The [pilot](results_m0/pilot.csv) contains 2,048 independent tiles for each of 24 conditions. At density 3, the variable-radius opaque disk pilot had a density half-width of 0.02485 D. At density 0.2 it was 0.00202 D. A constant sample count would leave some dense cases unresolved.

Cases 0 and 1 are opaque disks, 2 and 3 use Gaussian optical depth with peak 1, and 4 and 5 use peak 2.72356. Even cases have unit radius. Odd cases use exp(0.35 Z) clamped to [0.4, 2] for standard normal Z. Radius atoms at both limits contribute to E[r²]. Each grain has independent radius and position. Each 16 × 16 torus has 128 × 128 point samples. Counts are Poisson with mean 256 D ln(10) / E[A]. The C++ sampler uses the standard library Poisson distribution with a separate mt19937_64 seed per tile. A second grid shifts both axes by half a pixel on the same field.

For unit radius define q(u) = 1 − exp(−τ exp(−2.5 u)) for squared distance u below 1. For opaque disks q = 1 inside. Define Iₖ as the integral of qᵏ from 0 to 1. The expected absorbing area is π E[r²] I₁. Mean transmission is 10⁻ᴰ. The predicted point variance is 10⁻²ᴰ expm1(D ln(10) I₂ / I₁).

[Sampling plan](pilot.py) scales each pilot size by the square of the largest ratio of a 95% half-width to 40% of its tolerance. Fixed floors by density protect against sparse tails. The main run uses disjoint seed ranges for 1,532,640 realizations. Each tile supplies one vector of mean transmission, mean squared transmission and shifted mean. Use the delta method across tiles for pooled density, relative variance and paired density shift. Intervals are individual for these three quantities. Any interval crossing a tolerance boundary is inconclusive unless wholly outside it. Never treat pixels as independent trials.

## Criteria

| Test | Numerical target | Scope |
|---|---|---|
| Pooled density, point variance, paired shift | ±0.005 D, ±2%, ±0.002 D | All six cases at D = 0.2, 1, 2 and 3 |
| Radial spectrum | ±5% per band | D = 1 for all six cases, 16 bands of width 0.25 cycles per nominal radius up to 4, excluding DC |
| Finite square apertures | ±2% in variance | D = 1, sides of 1, 2, 4, 8 and 16 samples |
| Sampling and aliasing | ±5% in folded power | D = 1, decimation by two with and without box filtering |
| Density step | ±0.005 D | 0.2 to 1.0, compare against the Poisson half-plane integral |
| Repetition and seams | Exact for the same backend and configuration | Replay seeds, split and reassemble tiles, compare independent implementations on shared draws |

The aperture margin follows the earlier point-variance criterion. Spectrum, aperture and aliasing checks use multiplicity-adjusted intervals within each case and family. The first 8,192 density-one fields per case support the spatial analysis. The [older fixed-radius study](../README.md) remains a separate run.

## Reproduce

From this folder, use the main Python requirements, a C++17 compiler and OpenMP. Large intermediate arrays remain in the ignored cache. Regeneration replaces the corresponding result tables.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
mkdir -p cache
g++ -std=c++17 -fopenmp -fPIC -shared -ffp-contract=off -O3 fields.cpp -o cache/fields.so
python pilot.py
python simulate.py
```

## Spectral sampling and aliasing

At D = 1, the six cases contribute 49,152 independent fields. The [continuous reference](theory.py) integrates the lens common to two disks before sampling the covariance. The opaque case uses the analytic intersection area. Gaussian cases integrate the product of absorptions over the lens, then average over the radius distribution including both clamped masses. The lookup grid contains 4,097 separations. Doubling quadrature order from 32 to 64 changed any predicted band by less than 2 × 10⁻⁹ relative. The reported bound includes this change as a numerical sensitivity check.

For each field, subtract the known mean, compute an orthonormal FFT, check Parseval energy and multiply squared magnitude by sample area. Average powers in annuli before estimating uncertainty across fields. The prediction uses a standard FFT of sampled covariance with the same area scaling. For twofold decimation per axis, sum the four folded zones. For a 2 × 2 box first multiply by the separable cosine-squared power response. The finite-aperture prediction uses triangular lag weights on both axes. All four tests use the same fields.

| [First run](results_m0/spatial.csv) | Intervals inside margin | Worst absolute error plus adjusted half-width and numerical change |
|---|---:|---:|
| Native bands | 96 / 96 | 2.191% |
| Decimated point samples | 48 / 48 | 2.098% |
| Decimated box averages | 48 / 48 | 2.082% |
| Aperture variance | 29 / 30 | 2.151% |

Case 1 at side 16 gave −0.926% ± 1.225%. This interval crosses the −2% limit. The initial result is inconclusive. The [replication](confirm.py) uses an independent, fixed 32,768 fields starting at seed 500000000, retaining all five aperture sizes, the same simultaneous 95% intervals and the original margin. The fourfold sample size halves the expected uncertainty. Keep the two runs separate.

Run `python spatial.py` after simulation and `python confirm.py` to regenerate the independent aperture experiment.

## Independent confirmation and sharp edge

The [fresh case 1 run](results_m0/confirmation.csv) passed all five aperture sizes. For the 16 × 16 average the variance error was +0.043% ± 0.621%. The largest bound was 0.665%, below 2%. The earlier 8,192-tile result stays visible in the first-run table.

[Step experiment](edge.py) places independent Poisson centers at density settings 0.2 to the left of the origin and 1.0 to the right. These are input densities. Clouds can cross the boundary, so the output density changes gradually. The expected density is 0.2 plus 0.8 times the fraction of the expected absorbing area on the right. The [shell integral](theory.py) averages radii before dividing by expected area. At the boundary symmetry predicts 0.6 D. At ±2 nominal radii the endpoints reach the requested densities.

A separate NumPy PCG64 sampler covers the two 4 × 20 rectangles around each 16-unit profile, including the maximum radius on every side. The [nonperiodic renderer](edge.cpp) accumulates 128 samples per column. Estimate uncertainty across entire independent profiles, using nine simultaneous intervals per case. Each 2,048-profile pilot sets a fresh main sample size for a target half-width of 0.002 D, in multiples of 256 with a floor of 8,192. The [787,456 main profiles](results_m0/step.csv) passed at all 54 positions. The largest error including the adjusted half-width and quadrature change was 0.003383 D.

```sh
g++ -std=c++17 -fopenmp -fPIC -shared -ffp-contract=off -O3 edge.cpp -o cache/edge.so
python edge.py
```

## Replay, independent backends and tile boundaries

[Replay](replay.py) uses eight fresh fields per model and density. The same seeds run with one thread, four threads and four threads again. [All 24 SHA-256 triples](results_m0/replay.csv) agree, covering 192 full fields and their statistics. These hashes compare runs in the same environment. Standard-library distributions can differ between toolchains.

An independent NumPy implementation uses direct squared distances and scatter-add on the exported event lists. The maximum absolute pixel difference across all 3,145,728 unshifted samples was 3.34 × 10⁻¹⁶ or less. Mean, second moment and shifted mean agreed within 4.56 × 10⁻¹⁵. These are paired numerical checks. For a distributional comparison using independent draws, the step endpoints at ±2 are homogeneous patches at densities 0.2 and 1. Their PCG64 samples and nonperiodic renderer can be compared with the periodic C++ Poisson simulations.

For [tile seams](results_m0/seams.csv), Philox keys use world-cell coordinates. A cell crossing the density step is thinned by the center position of each grain. The test regenerates the scene in reverse order across 16 unequal rectangles at each of two grid phases for six cases. A two-unit overlap includes all possible contributors. Every reassembled image matched the whole field byte for byte. Omitting overlap as a negative control changed 407 to 2,977 of 4,096 pixels per scene. These are CPU results. Repeat the same cases on any new shader implementation.

Run `python replay.py` with both libraries compiled on Linux with GNU OpenMP.

## Final density and variance checks

All 24 rows of [the main run](results_m0/moments.csv) passed. The worst absolute errors including the respective individual 95% half-widths were 0.003107 D for pooled density, 1.577% for transmission variance and 0.000406 D for paired translation. These are upper bounds rounded outward. The three maxima can occur in different rows.

In the table, x, y and z are sums of tile means of transmission, squared transmission and shifted transmission. The six columns xx through zz are sums of products of those tile statistics. They retain the paired covariance required to verify all three intervals. Relative errors and their half-widths in CSV files are fractions. Densities use base-ten optical density units.

For the additional cross-backend check, [the verifier](verify.py) compares independent estimates at each step endpoint against its uniform counterpart. It combines standard errors with a Welch approximation and Bonferroni adjustment across 12 contrasts. The largest absolute difference plus uncertainty was 0.003943 D, inside the 0.005 D density tolerance. These post hoc contrasts supplement the predeclared paired replay tests.

## Rebuild or audit

From the repository root run `python validation/m0/verify.py` to check every table offline. The verifier recomputes the predictions, error intervals and experimental coverage. It checks the saved replay hashes for equality. To exercise the native code and generate new hashes run `bash validation/m0/run.sh`. This regenerates the records and plot, writes about 6.1 GiB of ignored intermediate files, and requires Linux, GNU OpenMP and the main Python requirements. For individual stages use the commands above. The included run used Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, GCC 14.2.0 on x86-64 Linux and four OpenMP threads for the main experiment.

[Plot source](report.py) · [Milestone decision](../../research/01-grain/) · [Original experiment](../README.md)
