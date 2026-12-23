#!/bin/bash
# R 4.3 and the packages the charts need, on a clean Ubuntu 24.04 machine, as root. Needs only Ubuntu's package server and GitHub, not CRAN.
# Usage: bash setup_cloud.sh folder_for_clones
set -euo pipefail
mkdir -p "$1"; cd "$1"; export DEBIAN_FRONTEND=noninteractive
apt-get update -q; apt-get install -y -q --no-install-recommends r-base-core r-base-dev r-cran-mgcv r-cran-mvtnorm r-cran-formula r-cran-rlang r-cran-mass r-cran-survival r-cran-nlme
get() { [ -d "$2" ] || git clone -q "https://github.com/$1/$2"; git -C "$2" checkout -q "$3"; R CMD INSTALL --no-docs --no-build-vignettes "$2" > "$2.log" 2>&1 || { tail -5 "$2.log"; exit 1; }; }
get gamlss-dev gamlss.dist 11afecf; get gamlss-dev gamlss.data 09b5818; get gamlss-dev gamlss 5a307af; get zeileis distributions3 9db5f3a2
get gamlss-dev gamlss2 f34c742                                  # the version the plan fixes
python3 -m pip install -q numpy scipy pandas matplotlib
Rscript -e 'for (p in c("gamlss", "gamlss.dist", "gamlss2", "distributions3", "mgcv")) cat(p, as.character(packageVersion(p)), "\n")'
