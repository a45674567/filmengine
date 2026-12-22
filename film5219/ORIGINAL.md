# A 5219 / ECN-2 negative-scan prototype

Start with [the research review](REVIEW.md). This CPU model demonstrates spectral exposure, compact spatial calibration and statistical grain on a single scanner. No measured roll, raw camera calibration, paired scanner flats or measured point sources accompanied the submitted report. The example profile uses synthetic fixtures. It cannot establish fidelity to a particular emulsion, scanner or film generation.

![Diagnostic curves and synthetic impulse response](diagnostics.png)

## Quick start

Run in this directory. The tested environment was Python 3.12 on Linux. The production of new Monte Carlo tiles also requires a C++17 compiler with OpenMP.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python demo.py
python -c "import numpy as np; np.save('input.npy', np.ones((128,192,3)))"
python run.py scan example_profile.npz input.npy negative.npy --seed 42
```

The three-channel input contains **relative film-layer exposures** in red, green, blue order. A value of 1 means the chart's zero-stop point. For spectral input supply an H × W × 31 array of nonnegative relative radiant exposure samples at 400–700 nm every 10 nm. A 3200 K Planck spectrum normalized to unit peak is the reference exposure at zero stops. The model assumes an image already formed at the film plane. It does not accept arbitrary sRGB, mosaiced RAW, or camera RGB as layer exposures. Use `--ev` for stop compensation, `--clean` for the mean scan and a new seed for each independent film frame.

The output is a floating-point linear negative scan, normalized to the modeled clear optical path, before any inversion or display grade. Additive noise may make values slightly negative. Array pitch must match the profile. Work on small crops first. The FFT grain model is full-frame and memory intensive. No GPU runtime is claimed.

## Fit a scanner-specific profile

```sh
python -c "from demo import inputs; import numpy as np; np.savez('fixture.npz', **inputs())"
python run.py fit fixture.npz profile.npz
python run.py scan profile.npz input.npy negative.npy
```

Use the synthetic fixture as the schema for a measurement archive. Build separate archives for each scanner, pitch, stock generation and process. Preserve acquisition notes in provenance.

| Key | Shape and meaning |
|---|---|
| generation, provenance | Strings documenting backing, lot, lab process, scanner ID and measurement history |
| pitch_um, scanner_sigma_um | Positive sampling pitch and independently measured nonnegative scanner Gaussian width in film-plane µm |
| psf | Odd H × W × 3, centered linear layer impulse responses after background removal and accounting for the lens and scanner. Use a sufficiently large window. A developed scan needs linearization before fitting. |
| flat_pairs | Levels × 2 × H × W × 3, at least two distinct densities. For each level supply two registered scans of the same uniform patch. Use positive, dark-corrected, normalized linear values without sharpening. Prefer large cropped flats with no edge, dust or gradients. |
| scanner | 31 × 3 nonnegative lamp spectrum times scanner channel sensitivities on the same wavelength grid |
| mix | 3 × 3 right-multiplication mapping net channel densities into cyan, magenta and yellow amounts. Supply an independently fitted mapping. Identity is a rough proxy. |
| hd | K × 4 table of ascending stops and three measured channel densities. First row approximates minimum density. |

The fit solves for nonnegative energy weights over a central impulse and Gaussian components with 12, 45 and 130 µm widths. These widths are design choices. The model is invariant across the field and cannot reproduce strongly asymmetric tails. It uses layer-specific blur after spectral integration, equivalent to a wavelength-independent kernel within each record.

Repeated scans separate common structure from independent noise. The model estimates a real, radially averaged RGB cross-spectrum in scan density, projects it to positive semidefinite matrices, and filters one shared white field with interpolated matrix square roots. Noise from scan differences is added in linear light. This assumes independent, spatially white read noise. Correlated fixed-pattern artifacts will contaminate the common signal. Scanner blur is already present in the common grain spectrum. Do not apply it twice. Density perturbations preserve expected log density, which can slightly shift mean linear transmission. The statistical renderer is separate from the Poisson reference experiment.

## Sources and limits

The approximate knots in `hd.csv` and `curves.csv` were read from the plotted curves on pages 3–4 of [Kodak H-1-5219, March 2026](https://www.kodak.com/content/products-brochures/motion-picture/KODAK-VISION3-5219-7219-technical-information.pdf). They are coarse chart transcriptions with interpolation near crossings. Blank log sensitivities mean zero modeled response outside visible traces. Negative dye tails were clipped. Exposure stops use the chart's lower axis. Interpolating normalized dye shapes and using net channel densities as dye amounts are approximations. Fit the density-to-dye map and base spectrum against real measurements before color-critical use. No inferred physical constants or remjet/AHU differences are encoded by the generation label.

The six software tests check synthetic kernel recovery, exposure scaling, monotonic response, deterministic seeds, flat-field statistics and input rejection. They do not constitute the six V3 physical research tests. Projection printing, RA-4, raw-camera spectral inference, microscopic scattering, kinetics and reaction–diffusion remain outside this prototype.

## Independent experiments

```sh
python audit.py
python summarize.py
python metamers.py
g++ -O3 -std=c++17 -fopenmp tiles.cpp -o tiles
OMP_NUM_THREADS=4 ./tiles > rerun.csv
python spectrum.py
```

- `audit.py` evaluates the clamped radius moment, ray geometry and covariance-based precision. See `audit.txt`.
- `summarize.py` uses the supplied `tiles.csv`. It estimates separate 95% uncertainty intervals across independent tiles. See `results.txt`. To analyze a different run, substitute that CSV in a working copy.
- `metamers.py` finds extreme film exposures by linear programming with a synthetic camera. It uses a fixed 18% gray response and bounded reflectances. See `metamers.csv`.
- The C++ simulation regenerates the per-tile data and a 63 MiB `maps.bin` for the spectrum check. Each tile has an independent seed. The reported run used GCC 14.2. Standard library random distributions can vary across compilers. Reproduction on this system gave the same CSV twice.
- `spectrum.py` compares radial power in 500 periodic fields with the Fourier transform of the independently integrated covariance. Its output is included as `spectrum.csv`. Nyquist-circle corners and DC are excluded. Frequencies use cycles per radius.
