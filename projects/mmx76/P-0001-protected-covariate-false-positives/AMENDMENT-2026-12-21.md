# Amendment, 2026-12-21: how the simulation's site effects are drawn

Written by: AI. Made after the plan merged and before any analysis in it was run.

Section 5 says the simulated site effects use "the empirical Bayes hyperparameters of a ComBat fit" and writes them per feature (tau_v, lambda_v, theta_v). ComBat's own hyperparameters are per site, pooled across features, so the two do not match. The simulation follows the per-feature reading:

- ComBat is fitted (age and sex in its model) on all included RBC participants, giving standardized site means gamma_hat_sv and variances delta_hat_sv.
- For each feature v, tau_v is the standard deviation of gamma_hat_sv across the 9 sites, and lambda_v and theta_v are ComBat's method-of-moments inverse gamma estimates computed from delta_hat_sv across sites instead of across features.

Everything else in the plan is unchanged.
