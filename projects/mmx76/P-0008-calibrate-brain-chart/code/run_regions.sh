#!/bin/bash
# The worst-region analysis (amendment of 23 December 2026), start to finish. Does only the steps whose output is missing.
# Usage: bash run_regions.sh private_folder [workers]
# private_folder is outside the repository. It holds OpenBHB's tables, and ready/, charts/ and out/ if the main analysis has been run there.
set -euo pipefail
D=$(realpath "$1"); W=${2:-$(nproc)}; cd "$(dirname "$0")"; R=../results; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OPENBHB_DIR=$D
n() { find "$1" -name "*.csv" 2>/dev/null | wc -l; }
[ -f "$D/ready/people.csv" ] || python3 load_openbhb.py institutions.csv "$D/ready"
[ "$(n "$D/charts")" -ge 2070 ] || Rscript fit_charts.R "$D/ready/people.csv" "$D/ready/measures.txt" "$D/charts" "$W"    # about 20 minutes on four cores
[ "$(n "$D/out")" -ge 2070 ] || python3 run.py "$D/charts" "$D/ready/people.csv" "$D/out" 1000 "$W" main                 # about 80 minutes on four cores
python3 regions.py "$D/out" "$D/ready/people.csv" $R                                                                     # stops unless the published averages come back
[ -f "$D/luck.csv" ] || python3 regions_luck.py "$D/charts" "$D/ready/people.csv" "$D/luck.csv" 200 "$W"                 # one to two hours on four cores
python3 regions.py "$D/out" "$D/ready/people.csv" $R "$D/luck.csv"
python3 regions_why.py "$D/charts" "$D/ready/people.csv" "$D/out" $R
H=; if python3 hippocampus.py "$D/ready/people.csv" "$D/hippocampus" && Rscript fit_charts.R "$D/hippocampus/people.csv" "$D/hippocampus/measures.txt" "$D/hippocampus/charts" "$W" &&
  python3 run.py "$D/hippocampus/charts" "$D/hippocampus/people.csv" "$D/hippocampus/out" 1000 "$W" main; then H=$D/hippocampus/out; else echo "The hippocampus could not be run: report this."; fi
python3 regions_named.py "$D/ready/people.csv" $R "$D/out" $H
python3 regions_figure.py $R "$D/figures"; echo "Tables are in results/, figures in $D/figures. No row in either is a person."
