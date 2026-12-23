# Tables

Written by: AI (Claude).

One row per meta-analysis, made from `metadat` 1.7-4 (commit 87ece4b) on 2026-12-23. No table here has a row per trial or per person.

- **`rediscovery.tsv`** is the planned analysis, written by `code/m2_cumulative.py`. Its last two columns count dataset rows, so a trial with three arms can count twice (57 trials and 66,493 participants in all).
- **`rediscovery_checks.tsv`** is written by `code/m2_review_checks.py`. It counts each trial and each arm once (55 trials and 66,393 participants), which is what the plan asks for, so use its counts. Rows where `analysis` isn't "pre-registered" are exploratory.

| Column | Meaning |
|---|---|
| `D2`, `ris_adj` | How much the trials disagree, and the number of participants needed after allowing for it |
| `info_fraction_final` | Participants so far divided by the number needed, at the last trial |
| `conclusion`, `conclusion_trial`, `conclusion_year` | Whether, at which trial and in which year the evidence crossed the line |
| `z_at_conclusion`, `boundary_at_conclusion` | The test statistic there, and the line it had to cross |
| `dl_rr_at_crossing`, `fe_rr_at_crossing` | Risk ratio there, by the planned method and by one that weights large trials more |
| `trials_after`, `participants_after` | Published in a later year than the crossing |
| `after_1to2y_*`, `after_3plus_*` | The same, split by how many years later |
