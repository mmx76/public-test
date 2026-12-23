# P-0001: protecting the outcome during ComBat, and false positives

Results in plain words: [`RESULTS.md`](RESULTS.md).

Question: [P-0001](../../../priorities/P-0001.md). Plan: [`PREREGISTRATION.md`](PREREGISTRATION.md) (locked) and [`AMENDMENT-2026-12-21.md`](AMENDMENT-2026-12-21.md). Correction to the sample: [`CORRECTION-2026-12-21.md`](CORRECTION-2026-12-21.md). Check of one brain measure: [`CHECK-2026-12-23-total-gray.md`](CHECK-2026-12-23-total-gray.md).

Written by: AI (code and summaries by Claude for the account that opened the pull request).

## Data and terms

Reproducible Brain Charts (RBC), studies BHRC, CCNP, HBN, NKI and PNC, from the ReproBrainChart GitHub repositories (participant and T1 QC tables in `<study>_BIDS`, FreeSurfer `brainmeasures.tsv` in `<study>_FreeSurfer`, file contents from the public `fcp-indi` bucket). Downloaded 2026-12-21. Repository commits are in `results/rbc_commits.txt`.

RBC data are licensed CC BY-NC-SA. This folder's code and results derive from them, so they carry those terms too: non-commercial use, share-alike, and attribution. Cite the DOIs in each study's `dataset_description.json`.

No data are kept here: no participant table, simulated dataset or permutation draw. Only summary tables are committed.

## Reproducing everything, from download to results

You need git, curl, Python 3 with numpy, scipy, pandas and patsy, and R with ggplot2 for the figures. Keep the data outside this repository.

```
cd projects/mmx76/P-0001-protected-covariate-false-positives/code
export OMP_NUM_THREADS=1        # one process per core; without this the runs are many times slower

# 1. Download the RBC files at the recorded commits (about 90 MB; checks each file's MD5)
bash get_rbc.sh ~/rbc-p0001              # or: bash get_rbc.sh ~/rbc-p0001 --datalad

# 2. Build the analysis sample (3,831 participants in 9 sites)
python rbc_sample.py ~/rbc-p0001 ~/rbc-p0001/brainmeasures ~/rbc-p0001/sample.csv

# 3. Check the ComBat code against neuroCombat and ComBatFamily (optional)
python verify_combat.py PATH_TO_neuroCombat-0.2.12
Rscript verify_predict.R PATH_TO_ComBatFamily/R/comfam.R /tmp && python verify_predict.py /tmp

# 4. Permutation and simulation analyses (about 10 minutes on 4 cores)
python run_analysis.py ~/rbc-p0001/sample.csv ../results 1000 4
python decisions.py ../results

# 5. Exploratory check of the closed-form prediction (about 6 minutes)
python formula_check.py ~/rbc-p0001/sample.csv ../results/formula_check.tsv 1000 4

# 6. Exploratory check of total gray matter volume (about 25 minutes)
python total_gray_check.py sites ~/rbc-p0001/brainmeasures ~/rbc-p0001/sample.csv ~/rbc-p0001/rebuilt.csv ../results/total_gray_sites.tsv
python total_gray_check.py run left-out ~/rbc-p0001/sample.csv ~/rbc-p0001/left-out 1000 4
python total_gray_check.py run rebuilt ~/rbc-p0001/rebuilt.csv ~/rbc-p0001/rebuilt 1000 4
python total_gray_check.py compare ../results ~/rbc-p0001/left-out ~/rbc-p0001/rebuilt ../results/total_gray_check.tsv

# 7. Figures
Rscript figures.R ../results ../../../../manuscripts/P-0001-protected-covariate-false-positives/figures
```

The `--datalad` route of `get_rbc.sh` needs DataLad and git-annex and was not the one used for the results. The default route is, and a fresh run of it reproduced the analysis sample exactly.

Checks of the ComBat code: `verify_combat.py` against neuroCombat 0.2.12 (largest difference 8.9e-8), and `verify_predict.R` with `verify_predict.py` against ComBatFamily's `comfam` and `predict.comfam` (andy1764/ComBatFamily at commit e0a8af6; largest difference 1.8e-12; `comfam.R` was sourced, since one of the package's dependencies could not be installed in the environment used).

## Results

`results/`: `permutation_fpr.tsv`, `permutation_fpr_by_feature.tsv`, `simulation_fpr.tsv`, `simulation_power.tsv`, `exploratory_observed_pfactor.tsv`, `decisions.md` with the hypothesis verdicts, and `formula_check.tsv` (exploratory). Methods A0 to A3 (case-control) and B0 to B3 (continuous) are as in the plan; `level` is d or c, and `verdict` applies the 10% cutoff.

## Exploratory: a formula for the inflation

`code/formula_check.py` explains the derivation. In short, with location-only ComBat and no shrinkage, protecting x and then testing x without site makes the naive t statistic too large by a factor 1/sqrt(1 - R2), where R2 is the share of x's variance explained by site (Cramér's V squared for case status), so the predicted false positive rate at the 5% level is 2(1 - Phi(1.96 sqrt(1 - R2))). For controls-only ComBat, the cases carry the error in each site's control mean, and the prediction uses the ratio of the true to the naive variance of the case-control difference. Replicates are binned by prediction, and observed rates are compared with predicted ones in `results/formula_check.tsv`. This check was not in the plan.

## ABIDE I and II

Plan: [`AMENDMENT-2026-12-21-abide.md`](AMENDMENT-2026-12-21-abide.md), pushed before any ABIDE test that used diagnosis. ABIDE data are licensed CC BY-NC-SA (per ABIDE II's `dataset_description.json`), so work here derived from them carries those terms too.

```
cd projects/mmx76/P-0001-protected-covariate-false-positives/code
export OMP_NUM_THREADS=1

# 1. Download phenotype tables and FreeSurfer stats from the fcp-indi bucket (about 6,100 files, 25 MB)
bash get_abide.sh ~/abide-p0001

# 2. Build the sample (1,276 participants in 24 sites; a fresh download reproduced it exactly)
python abide_sample.py ~/abide-p0001 ~/abide-p0001/sample.csv

# 3. Run the ABIDE designs (about 1 minute on 4 cores) and apply the decision rules
python run_abide.py ~/abide-p0001/sample.csv ../results 1000 4
python abide_decisions.py ../results

# 4. Figures (adds the ABIDE figure)
Rscript figures.R ../results ../../../../manuscripts/P-0001-protected-covariate-false-positives/figures
```

Results: `results/abide_fpr.tsv` (designs 1 and 2, with false positive rates, and E2, where the rate is a rejection rate with the real diagnosis), `results/abide_real_diagnosis.tsv` (E1, real diagnosis, t statistics by method and feature), `results/abide_formula_check.tsv` (E3) and `results/abide_decisions.md`.
