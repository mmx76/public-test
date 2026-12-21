#!/usr/bin/env bash
# Download the ABIDE I and ABIDE II files P-0001 uses into a folder OUTSIDE this repository.
# Nothing here is ever committed.
#
# Usage: bash get_abide.sh OUT_DIR
#
# Sources, all from the public fcp-indi bucket (https://fcp-indi.s3.amazonaws.com):
#   ABIDE I phenotypes: data/Projects/ABIDE_Initiative/Phenotypic_V1_0b_preprocessed1.csv
#   ABIDE I FreeSurfer 5.1: data/Projects/ABIDE_Initiative/Outputs/freesurfer/5.1/<FILE_ID>/stats/
#   ABIDE II phenotypes: data/Projects/ABIDE2/RawData/ABIDEII-<collection>/participants.tsv
#   ABIDE II FreeSurfer (run by fMRIPrep): data/Projects/ABIDE2/Outputs/fmriprep/freesurfer/sub-<id>/stats/
# For each participant: aseg.stats, lh.aparc.stats and rh.aparc.stats. A missing file is
# recorded in OUT_DIR/missing.txt, and that participant is later excluded.
set -euo pipefail
OUT="$1"
B=https://fcp-indi.s3.amazonaws.com/data/Projects
mkdir -p "$OUT/abide1" "$OUT/abide2" "$OUT/pheno"
cd "$OUT"
COLLECTIONS="BNI_1 EMC_1 ETHZ_1 GU_1 IP_1 IU_1 KKI_1 KUL_3 NYU_1 NYU_2 OHSU_1 ONRC_2 SDSU_1 TCD_1 UCD_1 UCLA_1 UCLA_Long UPSM_Long USM_1"

curl -sf -o pheno/abide1_phenotypic.csv "$B/ABIDE_Initiative/Phenotypic_V1_0b_preprocessed1.csv"
for c in $COLLECTIONS; do
  curl -sf -o "pheno/abide2_$c.tsv" "$B/ABIDE2/RawData/ABIDEII-$c/participants.tsv" || echo "no participants.tsv for ABIDEII-$c"
done

python3 -I - "$OUT" <<'PY' > urls.txt
import csv, glob, sys
out = sys.argv[1]
B = "https://fcp-indi.s3.amazonaws.com/data/Projects"
files = ["aseg.stats", "lh.aparc.stats", "rh.aparc.stats"]
with open(f"{out}/pheno/abide1_phenotypic.csv", newline="") as fh:
    for r in csv.DictReader(fh):
        fid = r["FILE_ID"]
        if fid and fid != "no_filename":
            for f in files:
                print(f"{B}/ABIDE_Initiative/Outputs/freesurfer/5.1/{fid}/stats/{f} abide1/{fid}__{f}")
for p in sorted(glob.glob(f"{out}/pheno/abide2_*.tsv")):
    with open(p, newline="", encoding="latin-1") as fh:
        rd = csv.reader(fh, delimiter="\t")
        head = [h.strip() for h in next(rd)]
        if "participant_id" not in head:
            continue
        i = head.index("participant_id")
        for row in rd:
            sid = row[i].strip()
            if sid:
                for f in files:
                    print(f"{B}/ABIDE2/Outputs/fmriprep/freesurfer/sub-{sid}/stats/{f} abide2/{sid}__{f}")
PY
xargs -P 16 -n 2 sh -c '[ -s "$1" ] || curl -sf -o "$1" "$0" || echo "$1"' < urls.txt | sort > missing.txt
echo "files listed: $(wc -l < urls.txt); missing: $(wc -l < missing.txt)"
