#!/bin/bash
# Sets up one machine for measure.py: swap, and the Python and model files of FreeSurfer 7.4.1 from its own site. Safe to run again.
set -euo pipefail
if [ "$(awk '/SwapTotal/{print int($2/1048576)}' /proc/meminfo)" -lt 22 ]; then
  for i in 1 2 3; do
    [ "$(awk '/SwapTotal/{print int($2/1048576)}' /proc/meminfo)" -ge 22 ] && break
    f=/swap_p0017_$i; if [ -e $f ]; then swapon $f 2>/dev/null || true; continue; fi
    fallocate -l 12G $f; chmod 600 $f; mkswap $f > /dev/null; swapon $f
  done
fi
export FREESURFER_HOME=/opt/fs/freesurfer
sums=$(cd "$(dirname "$0")" && pwd)/synthseg.sha256
if ! (cd $FREESURFER_HOME 2>/dev/null && sha256sum -c --quiet "$sums" 2>/dev/null && [ -e /opt/fs/ready ]); then
  mkdir -p /opt/fs
  curl -sS --fail --retry 10 https://surfer.nmr.mgh.harvard.edu/pub/dist/freesurfer/7.4.1/freesurfer-linux-ubuntu22_amd64-7.4.1.tar.gz \
    | tar xz -C /opt/fs --wildcards '*/python/*' '*/models/*synthseg*' '*/build-stamp.txt'
  (cd $FREESURFER_HOME && sha256sum -c --quiet "$sums"); touch /opt/fs/ready
fi
printf '#!/bin/bash\nexport FREESURFER_HOME=/opt/fs/freesurfer PYTHONPATH= PYTHONNOUSERSITE=1\nexec $FREESURFER_HOME/python/bin/python3 $FREESURFER_HOME/python/scripts/mri_synthseg "$@"\n' > /usr/local/bin/mri_synthseg
chmod +x /usr/local/bin/mri_synthseg
echo "ready: $(nproc) cores, $(free -g | awk '/Mem/{print $2}') GB memory, $(free -g | awk '/Swap/{print $2}') GB swap, $(cat $FREESURFER_HOME/build-stamp.txt)"
