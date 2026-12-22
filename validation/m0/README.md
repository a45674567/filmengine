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
