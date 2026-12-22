#!/usr/bin/env bash
# Full, deterministic CPU rebuild. Requires about 7 GiB of free disk.
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS="${OMP_NUM_THREADS:-4}"
mkdir -p cache results_m0
export MPLCONFIGDIR="$PWD/cache/matplotlib"
for src in fields edge; do
    g++ -std=c++17 -fopenmp -fPIC -shared -ffp-contract=off -O3 "$src.cpp" -o "cache/$src.so"
done
for stage in pilot simulate spatial confirm edge replay verify report; do
    python "$stage.py"
done
