# Repeat-scan analysis with NVIDIA PhysicsNeMo

[Capture plan](../) · [Analysis](../../../film5219/scan_qc.py) · [Levels](levels.csv) · [Spectra](spectra.csv)

## Real repeat acquisitions

See the [public control study](public/) for geometry, brightness drift, spatial spectra and covariance on three physical targets. It uses native TIFF counts. The calibrated density estimator below still needs a matched 5219 acquisition.

## What the synthetic check establishes

Using the public 5219 profile, we simulated eight independent negatives at each of −4, 0 and +3 EV. Each negative has three rescans of the same 64 × 64 patch at 8 µm pitch. The experiment adds spatially independent Gaussian read variation in density space with RGB standard deviations of 0.001, 0.0015 and 0.002 D. It also simulates fixed pixel gain and offset, dark readings and a flat reference.

Across nine channel-level combinations, scanner RMS differed from the injected value by at most 0.41%. Estimated film variance differed from the noiseless frame stack by at most 0.13%. These are observed recovery errors for seed 5219. A matched NumPy FFT check gave a maximum band difference below 0.000013% of each component's peak. The [PhysicsNeMo power spectrum](https://github.com/NVIDIA/physicsnemo/blob/84ffe103a9e228335ca59987ed3674c0c2715195/physicsnemo/metrics/general/power_spectrum.py) uses a float32 histogram. The absolute difference divided by peak power avoids dividing by nearly zero bins.

## Use it

Use a separate Python 3.12 environment. For Linux CPU builds install the PyTorch wheels first. Run from the repository root.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.13.0 torchvision==0.28.0
python -m pip install -r film5219/requirements-physicsnemo.txt
cd film5219
python scan_qc.py --synthetic results/scanner
python scan_qc.py --synthetic --backend numpy results/numpy
python -m unittest test_scan_qc
```

The default analysis uses nvidia-physicsnemo 2.3.0. The NumPy backend works with the ordinary film engine requirements. PhysicsNeMo is an optional, unmodified [Apache-2.0 dependency](https://github.com/NVIDIA/physicsnemo/tree/v2.3.0). No NVIDIA model weights are used.

For real data run `python scan_qc.py --input scans.npz results/my-roll`. Prepare an NPZ of numeric arrays with these keys.

| Key | Shape and meaning |
|---|---|
| scans | L × F × R × H × W × 3 linear counts. Each level contains distinct uniform film exposures, each scanned repeatedly in register. |
| dark, reference | Separate stacks of at least two H × W × 3 maps per stack. Record whether the reference is open path or clear film. |
| saturation | Scalar detector clipping code. The tool rejects saturated measurements and nonpositive dark-corrected signals. |
| pitch_um | Scalar film-plane sample spacing in micrometers. Use square pixels and even square crops at least 16 samples wide. |

Use at least two independent frames and two registered repeats per level. Three or more repeats are preferable. Disable automatic adjustments. Record frame IDs, alignment, reference type, lab and scanner alongside the NPZ. The tool cannot infer whether two arrays depict independent film exposures.

## Estimator and limits

Subtract the mean dark map and divide by the dark-corrected reference. Convert transmission to density using −log10, then subtract each crop's spatial mean. For each channel, compute sample variance within repeat groups. Average these estimates over frames for single-scan noise. Take the sample variance of the frame means across independent exposures and subtract the single-scan noise divided by the repeat count. The same operations on Fourier powers produce the two spectra. Negative estimates stay visible as unresolved bins.

This assumes independent, stationary errors. Misregistration, flicker and scene texture can inflate the estimates. DC removal excludes full-frame brightness drift. The remaining film variance includes any between-frame changes. Frequencies above axial Nyquist represent corner samples with partial angular coverage. Spectra are per-channel radial means in D² mm². The experiment does not identify scanner MTF, flare, cross-channel covariance or a physical 5219 calibration.
