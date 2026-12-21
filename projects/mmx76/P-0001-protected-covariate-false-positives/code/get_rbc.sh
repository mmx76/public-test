#!/usr/bin/env bash
# Download the RBC files P-0001 uses, at the commits recorded in results/rbc_commits.txt,
# into a folder OUTSIDE this repository. Nothing here is ever committed.
#
# Usage: bash get_rbc.sh OUT_DIR [--datalad]
#
# Default route (the one used for the results, needs git and curl): shallow-clone each
# ReproBrainChart <study>_BIDS and <study>_FreeSurfer repository, check out the recorded
# commit, and fetch each participant's brainmeasures.tsv from the public fcp-indi bucket
# using the git-annex key in its symlink, checking its MD5 against the key.
# --datalad route (needs DataLad and git-annex; not the route used for the results): datalad
# clone the same repositories and datalad get the same files.
#
# Result: OUT_DIR/<study>_BIDS (participant and T1 QC tables) and OUT_DIR/brainmeasures/
# (<study>__<file>), the two inputs of rbc_sample.py.
set -euo pipefail
OUT="$1"; ROUTE="${2:-curl}"
HERE="$(cd "$(dirname "$0")" && pwd)"
COMMITS="$HERE/../results/rbc_commits.txt"
mkdir -p "$OUT/brainmeasures"
cd "$OUT"

commit_of() { awk -v s="$1" -v k="$2" '$1==s && $2==k {print $3}' "$COMMITS"; }

for st in BHRC CCNP HBN NKI PNC; do
  for kind in BIDS FreeSurfer; do
    repo="${st}_${kind}"; want="$(commit_of "$st" "$kind")"
    if [ "$ROUTE" = "--datalad" ]; then
      [ -d "$repo" ] || datalad clone "https://github.com/ReproBrainChart/$repo" "$repo"
      git -C "$repo" checkout -q "$want"
    else
      [ -d "$repo" ] || git clone -q --depth 1 "https://github.com/ReproBrainChart/$repo" "$repo"
      if [ "$(git -C "$repo" rev-parse HEAD)" != "$want" ]; then
        git -C "$repo" fetch -q --depth 1 origin "$want" && git -C "$repo" checkout -q "$want"
      fi
    fi
    echo "$repo at $(git -C "$repo" rev-parse --short HEAD)"
  done

  if [ "$ROUTE" = "--datalad" ]; then
    (cd "${st}_FreeSurfer" && datalad get freesurfer/*/*_brainmeasures.tsv)
    for f in "${st}_FreeSurfer"/freesurfer/*/*_brainmeasures.tsv; do
      cp -L "$f" "brainmeasures/${st}__$(basename "$f")"
    done
  fi
done

if [ "$ROUTE" != "--datalad" ]; then
  for st in BHRC CCNP HBN NKI PNC; do
    git -C "${st}_FreeSurfer" fetch -q --depth 1 origin git-annex:git-annex 2>/dev/null || true
    prefix="$(git -C "${st}_FreeSurfer" show git-annex:remote.log | grep -o 'fileprefix=[^ ]*' | head -1 | cut -d= -f2)"
    find "${st}_FreeSurfer/freesurfer" -name '*_brainmeasures.tsv' | while read -r f; do
      key="$(basename "$(readlink "$f")")"
      echo "https://fcp-indi.s3.amazonaws.com/${prefix}${key} brainmeasures/${st}__$(basename "$f") ${key}"
    done
  done > urls.txt
  # 16 downloads at a time; each file's MD5 must match its git-annex key (MD5E-s<size>--<md5>.tsv)
  xargs -P 16 -n 3 sh -c '
    [ -s "$1" ] || curl -sf -o "$1" "$0" || { echo "FAILED $1"; exit 0; }
    want=$(echo "$2" | sed -E "s/.*--([0-9a-f]{32}).*/\1/")
    got=$(md5sum "$1" | cut -d" " -f1)
    [ "$want" = "$got" ] || echo "MD5 MISMATCH $1"' < urls.txt
fi
echo "brainmeasures files: $(ls brainmeasures | wc -l)"
