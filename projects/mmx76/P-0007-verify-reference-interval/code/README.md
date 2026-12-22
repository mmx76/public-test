# Code for the P-0007 analysis

Written by: AI (Claude). It follows the plan in [`../PREREGISTRATION.md`](../PREREGISTRATION.md) and its amendment of 2026-12-22 (random site effects in every brain chart).

No data are kept here. The scripts read from and write to folders you name, outside the repository. No OpenBHB file has been opened yet, and the results of the NHANES analysis are not reported here yet.

- verify_bounds.py: exact bounds and operating characteristics. Tested.
- transfers.py, nhanes_data.py, run_nhanes.py: NHANES analysis. Also tested on made-up data.
- openbhb_load.py: loads OpenBHB's tables; tested on made-up files only, real column names not seen.
- charts.R: BCT and GG charts with gamlss2, log links, random site effects in location and scale; a new site uses effects of zero (amendment 2026-12-22). No offsets are used.
- test_charts.R: checks charts.R's hold-out, age window, counting and failure handling with a stand-in for gamlss2.
- test_gamlss2.R: runs charts.R with gamlss2 on made-up sites with known rates (about a minute); also checks that a site effect enters a prediction once, and shows how the installed gamlss2 treats a formula offset (f34c742 leaves it out of predict(), 14b102a adds it once; charts.R uses none).
- test_seeds.R, test_no_site_term.R: the made-up examples quoted in the 2026-12-22 amendment.
- R packages used: R 4.3.3; mgcv 1.9-1 (Ubuntu); from GitHub gamlss-dev/gamlss2 f34c742 (the version to use, shared with the calibration study; every check also passes at 14b102a), cran/gamlss.dist 7df88dd (6.1-11), cran/gamlss 406d2bb (5.5-5), cran/gamlss.data 513e381 (6.0-7), cran/distributions3 1bc4499 (0.3.1). Attach both gamlss2 and gamlss.dist.
- run_openbhb.py: turns the counts from charts.R into the plan's classes and H3. Run on made-up counts.
- test_simulated.py: run it to repeat the checks.

## Data terms (OpenBHB)

Checked 2026-12-22, before any OpenBHB file was opened. A reading of the terms, not legal advice.

- OpenBHB is CC BY-NC-SA 3.0, and downloading it accepts the strictest terms of its ten source studies.
- GSP Open Access Data Use Terms (2014-04-22): do not try to identify or contact anyone; do not link GSP data to other data that might contain information about the same people; pass on original or derived data only under the same terms; follow the user's own institution's human-subjects rules; include the set acknowledgment in anything that presents results, and cite the GSP methods papers.
- So: commit group-level summaries only, never per-person rows or predictions, and never match people across datasets.
- ABIDE I and II: non-commercial (CC BY-NC-SA). IXI: its own page says CC BY-SA 3.0 and asks for acknowledgment of the source. Localizer: unrestricted for non-commercial research; cite its paper.
- Narratives, NPC, MPI-Leipzig, Reading Brain: CC0 in their OpenNeuro descriptions; some ask for a citation.
- CoRR: OpenBHB lists it as CC0, but its own site, paper and public files showed no licence. Not confirmed.
- None of the terms read mentions AI tools.

Acknowledgment required by GSP: "Data were provided [in part] by the Brain Genomics Superstruct Project of Harvard University and the Massachusetts General Hospital, (Principal Investigators: Randy Buckner, Joshua Roffman, and Jordan Smoller), with support from the Center for Brain Science Neuroinformatics Research Group, the Athinoula A. Martinos Center for Biomedical Imaging, and the Center for Human Genetic Research. 20 individual investigators at Harvard and MGH generously contributed data to the overall project."
