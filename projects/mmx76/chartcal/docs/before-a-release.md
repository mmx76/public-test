# Before a release

This folder is self-contained, so it can be lifted into a repository of its own.

- **Name.** The name is `chartcal` in both languages. On 23 December 2026 it was free on PyPI, and the public mirror of CRAN had no package of that name. Check both again before a release, since names can be taken. An unrelated Mac app for correcting photo colors is also called [ChartCal](https://github.com/Mongfayi/ChartCal).
- **Authors.** They are blank in `CITATION.cff`, and `r/DESCRIPTION` has a placeholder author and maintainer that CRAN will not accept.
- **Links.** The guides link to the P-0008 folder with relative links, which break outside this repository.
- **Tests.** `cd python && python3 -m pytest`, and `R CMD check` on the built R package. `python3 checks/make_cases.py` remakes the shared test cases after a change that is meant to alter the numbers.
- **Version.** It stands in `python/pyproject.toml`, `python/src/chartcal/__init__.py`, `r/DESCRIPTION` and `CITATION.cff`.
