# Code for "Updating published plasma p-tau217 limits with local healthy people"

Written by AI (Claude), before any limit was applied to real data. The plan is [PREREGISTRATION.md](../PREREGISTRATION.md).

| File | What it does |
|---|---|
| `limits.py` | The published limits, the updated limit, the intervals, the allowance for silent amyloid and the random orders. Run alone, it prints the tables of sections 4 and 5 |
| `load.py` | Reads the published files |
| `run.py` | Runs the study and writes summary tables. It stops unless it is told that the plan has merged |
| `test_code.py` | Tests on made-up files |

Needs Python 3 with numpy, scipy, pandas, openpyxl and xlrd.

```
python3 test_code.py
python3 limits.py
python3 run.py --plan-merged --esther SourceData_Figure_2A.xls --rio 41467_2025_56756_MOESM5_ESM.xlsx \
    --plasma SAGsvsPlasma.xlsx --covariates df_SAGs-covars.xlsx --out ../results
```

**Where the files are.** ESTHER: source data for Figure 2 of the article, a zip file, also in PubMed Central as PMC13470377. Rio: the source data workbook of the article, also in PMC11937383. Latin America: Zenodo record 20186949, or https://github.com/euroladbrainlat/Speech-age-gap. Keep them outside this repository.
