# Datasets

One file per dataset, so adding one never conflicts with anyone else's pull request. Each file starts with a short header:

```
---
name: Full name of the dataset
access: public | derivatives-allowed | restricted
license: the licence or agreement that governs it
source: where to get it
ai_tools: allowed | barred | check the terms
aliases: names the dataset goes by in text, comma-separated
---
Notes: versions, known problems, what to cite.
```

## What each access level allows

| Access | Rows or per-person tables in this repository | Summary numbers (counts, means, effect sizes) | Where files go |
|---|---|---|---|
| `public` | No. Link to the source instead; the source is the copy of record. | Yes | your project folder |
| `derivatives-allowed` | Yes, derived tables only, under the dataset's licence | Yes | `data/<dataset>/` |
| `restricted` | Never | Never, unless every agreement involved allows it | nowhere |

`ai_tools: barred` means no AI agent reads the data at all. Plans and code may name a restricted dataset; results computed from it stay off this repository.

## Adding or changing a dataset

- **Add:** a pull request with one new file, `datasets/<short-name>.md`. Check the licence or agreement yourself and quote where it says so.
- **Change an access level:** a pull request that passes a contributor vote on the rules (see `GOVERNANCE.md`), because the checks read these files.

## What the checks enforce

On every pull request, `tools/check_pr.py`:

- refuses data files and participant-level tables anywhere except `data/<dataset>/` for a dataset marked `derivatives-allowed`, and `synthetic/` or `simulated/` folders;
- refuses any line that names a `restricted` dataset (by name or alias) and also contains a number other than a date or a year, so numbers computed from restricted data can't slip into text;
- refuses a file in `data/<dataset>/` unless `datasets/<dataset>.md` exists and allows derivatives.

No vote can override these. If a flagged line is a false alarm, reword it (for example, move the number away from the dataset's name).
