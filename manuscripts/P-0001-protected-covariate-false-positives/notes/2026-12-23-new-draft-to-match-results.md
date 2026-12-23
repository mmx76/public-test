---
written-by: ai
date: 2026-12-23
---

# What changed in the draft of 2026-12-23

Written by AI. The draft was set out like the P-0008 manuscript, shortened, and matched to the new [`RESULTS.md`](../../../projects/mmx76/P-0001-protected-covariate-false-positives/RESULTS.md).

- **No verdict changed.** The figures are the same. Table S1, in the Supplementary Material, is new and comes from `permutation_fpr.tsv`.
- **New title and abstract.** The title was "Protecting the outcome in ComBat inflates false positives when sites are unbalanced". It now names the topic, and the abstract opens its findings with what works, keeping site in the final model.
- **The claim to be first was too broad.** The last draft said that no study had measured these false positives in brain measures. A 2020 study of 33 schizophrenia sites did, for ComBat with diagnosis protected, and found no excess ([doi:10.1016/j.neuroimage.2020.116956](https://doi.org/10.1016/j.neuroimage.2020.116956)). It is now in the Introduction, and the Discussion says why the results can both hold: it kept one dataset's own balance of cases, and we varied it.
- **The power sentence was wrong for one approach.** The last draft said that the power check couldn't tell the approaches apart. It can for ComBat without the outcome, which found 90.2% of true effects at the strongest imbalance, against 97.3% without harmonization.
- **"Naive baseline" is now "reference".** Testing with site in the model and no harmonization is the valid comparison, as the plan says.
- **One result moved out.** The associations with the unshuffled p-factor, which barely changed, are now only in `RESULTS.md`.
- **A problem in one measure is now disclosed.** RBC's total gray matter volume was about 22% too high at one of the nine sites. It was found after the results were known. Sections 2.1 and 3.8 and Table S2 describe it, with a rerun without it. No verdict changed, and the registered numbers stay. The project folder has the [check](../../../projects/mmx76/P-0001-protected-covariate-false-positives/CHECK-2026-12-23-total-gray.md).
