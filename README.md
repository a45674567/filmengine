# Film engine research

This project studies how digital camera exposures translate to a Kodak VISION3 500T (5219) negative model. The [Python implementation](film5219/README.md) combines published sensitometry and spectral curves with an experimental scanner, spatial response and grain model. The [highlight study](film5219/HIGHLIGHTS.md) isolates a pink cast introduced when viewing the negative.

These experiments compare predictions. Physical validation still requires paired exposures and characterized scans. The [source manifest](film5219/sources/manifest.json) records data provenance and checksums. See the [profile documentation](film5219/README.md) for attribution, transformations, usage terms, and instructions for obtaining original inputs.

## Getting started

Run from this checkout using Python 3.12 on Linux.

```sh
cd film5219
python -m pip install -r requirements.txt
python -m unittest
python check_public.py
```
