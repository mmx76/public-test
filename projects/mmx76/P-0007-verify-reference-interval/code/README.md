# Code for the P-0007 analysis

Written by: AI (Claude). It follows the plan in [`../PREREGISTRATION.md`](../PREREGISTRATION.md) and its amendment of 2026-12-22 (random site effects in every brain chart).

No data are kept here. The scripts read from and write to folders you name, outside the repository. The results are in [`../RESULTS.md`](../RESULTS.md).

- verify_bounds.py: exact bounds and operating characteristics. Tested.
- transfers.py, nhanes_data.py, run_nhanes.py: NHANES analysis. Also tested on made-up data.
- nhanes_extra.py: the plan's secondary tables for NHANES, the sequential test with the rate named, and the planned variations of H1 and H2.
- one_tail.py: people needed when one side of an interval is checked on its own (exploratory; both datasets).
- check_nhanes.R: the same results by a second route, with the foreign and survey packages and no shared code.
- openbhb_load.py: loads OpenBHB's tables. Written before they were seen, and run on them unchanged.
- charts.R: BCT and GG charts with gamlss2, log links, random site effects in location and scale; a new site uses effects of zero (amendment 2026-12-22). No offsets are used.
- test_charts.R: checks charts.R's hold-out, age window, counting and failure handling with a stand-in for gamlss2.
- test_gamlss2.R: runs charts.R with gamlss2 on made-up sites with known rates (about a minute); also checks that a site effect enters a prediction once, and shows how the installed gamlss2 treats a formula offset (f34c742 leaves it out of predict(), 14b102a adds it once; charts.R uses none).
- test_seeds.R, test_no_site_term.R: the made-up examples quoted in the 2026-12-22 amendment.
- R packages used: R 4.3.3; mgcv 1.9-1 (Ubuntu); from GitHub gamlss-dev/gamlss2 f34c742 (the version to use, shared with the calibration study; every check also passes at 14b102a), cran/gamlss.dist 7df88dd (6.1-11), cran/gamlss 406d2bb (5.5-5), cran/gamlss.data 513e381 (6.0-7), cran/distributions3 1bc4499 (0.3.1). Attach both gamlss2 and gamlss.dist.
- run_openbhb.py: turns the counts from charts.R into the plan's classes and H3.
- openbhb_extra.py: the plan's secondary tables, the sequential test with the rate named, and extra checks on H3.
- check_openbhb.R: the same results by a second route, with the original gamlss package and no shared code (about 5 minutes).
- sequential.py: testing one person at a time against a fixed number, for each interval that had doubled (exploratory; written after the results).
- replay.py: the sequential test run on real NHANES participants, in random order and one survey location at a time, for the 11 blood test intervals that had doubled (exploratory; decided on after the results, 2026-12-24; under a minute).
- paper_figures.py: the figures of the manuscript, from the summary tables (about a minute and a half).
- check_numbers.py: a second derivation of the sample sizes and the blood test results, and a check of the manuscript's text against the tables. Shares no code with the other files.
- test_simulated.py: run it to repeat the checks.

## Run order (NHANES)

```
python nhanes_data.py                 # downloads 28 public files to NHANES_DIR and prints counts
python run_nhanes.py out/
python nhanes_extra.py out/
Rscript check_nhanes.R <NHANES_DIR> out/nhanes_check_r.tsv
```

`python replay.py out/` needs only out/nhanes_transfers.tsv and the downloaded files. `python one_tail.py out/` comes last, once out/ also holds openbhb_transfers.tsv.

Downloaded and run on 2026-12-22, after the plan was locked. The second route was run later the same day, with R 4.3.3 and survey 4.2-1.

## Run order (OpenBHB)

```
python openbhb_load.py people.csv          # needs OPENBHB_DIR; people.csv has a row per person: keep it off the repository
Rscript charts.R people.csv counts.tsv
python run_openbhb.py counts.tsv out/
python openbhb_extra.py out/ [counts_site_in_study.tsv]    # the optional file is charts.R again, with site and study joined as the site name
Rscript check_openbhb.R <folder with the four tables> out/openbhb_check_gamlss.tsv
```

Run on 2026-12-22 with Python 3.13, numpy 2.5.5, scipy 1.18.1 and pandas 3.1.2, on tables downloaded the same day. SHA-256 starts: training 9aa3e34c, validation 26615a9d, participants da647311, quality control 9328114a.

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
