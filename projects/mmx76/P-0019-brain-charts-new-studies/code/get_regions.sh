#!/bin/bash
# RBC's regional tables (regionsurfacestats.tsv), after P-0001's get_rbc.sh has put the RBC repositories in FOLDER. Each file's MD5 is checked against its git-annex key.
# Usage: bash get_regions.sh FOLDER        (outside the repository)
set -euo pipefail; cd "$1"; mkdir -p regions
for st in BHRC CCNP HBN NKI PNC; do prefix="$(git -C ${st}_FreeSurfer show git-annex:remote.log | grep -o 'fileprefix=[^ ]*' | head -1 | cut -d= -f2)"
  find ${st}_FreeSurfer/freesurfer -name '*_regionsurfacestats.tsv' | while read -r f; do k="$(basename "$(readlink "$f")")"; echo "https://fcp-indi.s3.amazonaws.com/$prefix$k regions/${st}__$(basename "$f") $k"; done; done > urls_regions.txt
wc -l < urls_regions.txt
xargs -P 24 -n 3 sh -c '[ -s "$1" ] || curl -sf --retry 3 -o "$1" "$0" || { echo "FAILED $1"; exit 0; }; w=$(echo "$2" | sed -E "s/.*--([0-9a-f]{32}).*/\1/"); [ "$w" = "$(md5sum "$1" | cut -d" " -f1)" ] || echo "MD5 MISMATCH $1"' < urls_regions.txt
echo "files: $(ls regions | wc -l)"
