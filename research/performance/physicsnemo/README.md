# PhysicsNeMo and the 5219 preview

[Roadmap](../../../README.md) · [Scanner analysis](../../validation/scanner/) · [Benchmark](../../../film5219/benchmark_preview.py) · [Measurements](summary.csv)

## Decision

Keep the spectral renderer as the reference. Offer the 65³ scanner lookup table for faster previews. Retain the trained NVIDIA PhysicsNeMo Fourier Neural Operator (FNO) as an experiment. In the tested configuration, the learned model missed the density error limit on each scene. It has no role in the default image path.

![Density error on patches and CPU render times on full frames](comparison.png)

## Two alternatives to the reference

**Fourier model.** [NVIDIA PhysicsNeMo 2.3.0](https://github.com/NVIDIA/physicsnemo/tree/84ffe103a9e228335ca59987ed3674c0c2715195) supplies a [regular-grid Fourier Neural Operator](https://github.com/NVIDIA/physicsnemo/blob/84ffe103a9e228335ca59987ed3674c0c2715195/physicsnemo/models/fno/fno.py). We trained [a new model](../../../film5219/nemo_preview.py) from scratch on 256 synthetic exposures and clean reference scans. Inputs are relative layer exposures and 3 × 3 and 5 × 5 local averages computed before log encoding. The network has two Fourier layers, six modes per axis and 16 latent channels. A positive output activation predicts optical density. The loss combines a smooth L1 density term with horizontal and vertical gradient errors.

The training run used seed 5219, 800 AdamW updates, batch size eight, and cosine learning-rate decay. Repeating the run on this CPU reproduced the saved arrays exactly. The [numeric checkpoint](weights.npz) includes its architecture and the SHA-256 of the public profile. Its supported input is one 48 × 48 × 3 patch at the 8 µm grid, with each exposure between 0 and 256. The logarithm has a floor of −8 EV. The model returns linear clean negative transmission. It has no tested tiling, stochastic grain or arbitrary resolution support.

**Scanner lookup table.** The [renderer](../../../film5219/engine.py) samples the spectral dye-to-scanner integral on a 65 × 65 × 65 grid over dye amounts from −0.5 to 3. It interpolates in optical density and converts back to transmission. Out-of-range values use direct integration. The camera transform, characteristic curves, spatial kernels, grain and scanner blur still use the original equations. The table validates its scanner, dye and base arrays before each use.

## Accuracy and runtime

The provisional acceptance rule required the 95th percentile of absolute RGB density error to stay at or below 0.005 D on **every** evaluation patch. This engineering comparison only tests agreement with the current reference. The tolerance does not establish a perceptual threshold or agreement with real 5219.

We evaluated 48 synthetic patches from seed 8219 and a 4 × 4 grid of patches on each of three Sony A7C II RAW photographs. The digital photographs are from [DhaliwalX](https://github.com/DhaliwalX/gold200-dataset/releases/tag/v1.0). No photographs entered training. We used the same 5500 K projection and exposure convention as the [earlier study](../../../film5219/README.md). The [patch table](patches.csv) records individual trials. Each patch is rendered separately without grain by all methods. The benchmark warms each method, rotates execution order and includes data conversion for inference.

| Group | Patches | Worst patch p95 error, FNO | Worst patch p95 error, LUT |
|---|---:|---:|---:|
| Synthetic | 48 | 0.23339 D | 0.0000355 D |
| Barn | 16 | 0.05468 D | 0.0000347 D |
| Sunflowers | 16 | 0.11826 D | 0.0000324 D |
| Gladiolus | 16 | 0.02122 D | 0.0000373 D |

For the [full-frame trial](frames.csv) we used the same seeds, 5219 through 5221, in both renderers. The three 6.29 megapixel scans took 32.41 seconds in total with spectral integration and 22.17 with the lookup table. The largest full-frame absolute error was 0.000041 D or less. The table produced a small negative density bias on all three frames. Its construction took 0.153 seconds once, excluded from timings. Reuse it across frames with the Python API.

These CPU measurements used Linux x86-64, AMD EPYC 9V45, two OpenMP threads, one OpenBLAS thread and PyTorch 2.13.0+cpu. Each full-frame method ran once per source. The times exclude RAW decoding, display conversion and file output. They are observations on this host. No GPU timing or physical film accuracy is implied.

## Reproduce

Install the [optional dependencies](../../validation/scanner/#use-it). Run from the repository root with the checked-in public profile.

```sh
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
cd film5219
python -m unittest test_preview
python preview_report.py
python nemo_preview.py train results/nemo
python benchmark_preview.py results/nemo/weights.npz results/bench
```

For the full evaluation add `--gold /path/to/gold.zip` to the benchmark after obtaining the pinned archive through the [source instructions](../../../validation/README.md#reproduce). The default benchmark uses only synthetic patches. To exercise the saved network on one compatible NumPy patch, run the following from film5219.

```sh
python nemo_preview.py predict ../research/performance/physicsnemo/weights.npz patch.npy scan.npy
```

The source digitizations and derived profile retain their [attribution and licensing](../../../film5219/README.md#public-inputs-and-integration-decisions). The checkpoint is derived from the synthetic response of that profile and is supplied under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The photo-derived benchmark measurements credit DhaliwalX and are supplied under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The source photos stay outside the repository. The unmodified PhysicsNeMo package is an optional Apache-2.0 dependency.

## End-to-end RAW check

The single-file Sony command also processed the Barn ARW at seed 5219 with the lookup table enabled. The direct RAW view and the original synthetic model output were pixel-identical to the archived controls. Compared with the earlier exact public 5219 PNG, the lookup-table view changed 1.22% of pixels in at least one channel. The maximum absolute difference was one 8-bit code and the mean absolute channel difference was 0.00409 codes. This is one display check under the fixed comparison viewer.
