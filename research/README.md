# Research library

[Project roadmap](../README.md) · [Complete brief](brief.md) · [Earlier design review](../film5219/REVIEW.md)

Each folder records the current decision, evidence, limitations and next experiment. Shared numerical tables live with the scripts that generate them in [validation](../validation/). The [engine](../film5219/) contains the active profile and [attributed sources](../film5219/sources/). Follow the links below for the relevant measurements.

| Investigation | Key question | Current evidence |
|---|---|---|
| [01 · Grain formation](01-grain/) | Does the simulator reproduce the analytic random field? | [Six CPU criteria passed](../validation/m0/) with one independent replication |
| [02 · Emulsion optics](02-optics/) | How much spatial detail survives? | Published MTF, fitted kernels and a geometric check |
| [03 · Camera and spectra](03-camera/) | What information survives capture? | Metamers, spectral projections and [night studies](03-camera/tungsten/) |
| [04 · Sensitometry](04-negative/) | Which negative parameters are constrained? | Characteristic curves and neutral dye fit |
| [05 · Crystal scattering](05-crystals/) | Would a wave solver explain a measured residual? | Proposed control study |
| [06 · Reciprocity](06-reciprocity/) | When does duration matter? | Proposed exposure study |
| [07 · Viewing](07-viewing/) | Which colors come from inversion and printing? | Neutral ramps, regions and print plan |
| [08 · Grain calibration](08-statistics/) | Which statistics transfer between scanners? | Simulated aperture checks and real DPX diagnostics |
| [Capture and validation](validation/) | Will the model predict a blind roll? | [5219 sequence](validation/motion/), [physical repeat controls](validation/scanner/public/), [registration](validation/registration/) and pilot protocol |
| [Performance](performance/) | Can we simplify the model without losing fidelity? | Timed CPU baseline |

For a new result, record its inputs and rights, exact command, parameter settings and seed, unit of analysis, uncertainty, baseline, result, limitations and the next decision. Keep all views of one capture together when defining a holdout.

[PhysicsNeMo benchmark and optional fast scan](performance/physicsnemo/) · [Repeat-scan analysis](validation/scanner/)
