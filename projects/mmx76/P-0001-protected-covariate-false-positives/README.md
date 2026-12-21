# P-0001: protecting the outcome during ComBat, and false positives

Question: [P-0001](../../../priorities/P-0001.md). Plan: [`PREREGISTRATION.md`](PREREGISTRATION.md) (locked) and [`AMENDMENT-2026-12-21.md`](AMENDMENT-2026-12-21.md).

Written by: AI (code and summaries by Claude for the account that opened the pull request).

## Data and terms

Reproducible Brain Charts (RBC), studies BHRC, CCNP, HBN, NKI and PNC, from the ReproBrainChart GitHub repositories (participant and T1 QC tables in `<study>_BIDS`, FreeSurfer `brainmeasures.tsv` in `<study>_FreeSurfer`, file contents from the public `fcp-indi` bucket). Downloaded 2026-12-21. Repository commits are in `results/rbc_commits.txt`.

RBC data are licensed CC BY-NC-SA. This folder's code and results derive from them, so they carry those terms too: non-commercial use, share-alike, and attribution. Cite the DOIs in each study's `dataset_description.json`.

No data are kept here: no participant table, simulated dataset or permutation draw. Only summary tables are committed.

## Running it

```
python code/rbc_sample.py RBC_BIDS_ROOT BRAINMEASURES_DIR ~/sample.csv
OMP_NUM_THREADS=1 python code/run_analysis.py ~/sample.csv results 1000 4
```

`BRAINMEASURES_DIR` holds each participant's `brainmeasures.tsv`, named `<study>__<file name>`. Set `OMP_NUM_THREADS=1`: the runs use one process per core.

Checks of the ComBat code: `code/verify_combat.py` against neuroCombat 0.2.12 (largest difference 8.9e-8), and `code/verify_predict.R` with `code/verify_predict.py` against ComBatFamily's `comfam` and `predict.comfam` from GitHub (andy1764/ComBatFamily at commit e0a8af6) (largest difference 1.8e-12; the package's `comfam.R` was sourced, since one of its dependencies could not be installed in the environment used).

## Results

`results/`: `permutation_fpr.tsv`, `permutation_fpr_by_feature.tsv`, `simulation_fpr.tsv`, `simulation_power.tsv`, `exploratory_observed_pfactor.tsv`, and `decisions.md` with the hypothesis verdicts. Methods A0 to A3 (case-control) and B0 to B3 (continuous) are as in the plan; `level` is d or c, and `verdict` applies the 10% cutoff.
