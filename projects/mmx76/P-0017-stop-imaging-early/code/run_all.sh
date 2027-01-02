#!/bin/bash
# Every step of the analysis, four at a time. Usage: bash run_all.sh TABLES.npz OUT [options for run_p0017.py]   (B=500 bootstrap samples, PY=python3)
# A stopped run can be started again: finished bootstrap samples are kept.
set -e; T=$1; O=$2; shift 2; B=${B:-500}; PY=${PY:-python3}; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1; C=$(dirname "$0"); mkdir -p "$O"
r() { echo "$PY $C/run_p0017.py $T $O $*"; }; q=$((B / 20))
{ [ -s $O/h1.json ] || r h1 "$@"; [ -s $O/h2real_day.npz ] || r h2real "$@"; [ -s $O/h2sites.json ] || r h2sites "$@"; [ -n "$NOEXTRA" ] || [ -s $O/extra.json ] || r extra "$@"
  for i in $(seq 0 19); do r h1 --boot $((i * q)) $((i * q + q)) --draws ${D1:-200} "$@"; done
  for i in $(seq 0 19); do r h2sites --boot $((i * q)) $((i * q + q)) --draws ${D2:-30} "$@"; done; } | xargs -P 4 -I{} sh -c '{}'
$(r summary "$@") > "$O/summary.txt"; echo "finished $O"
