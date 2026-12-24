# Datasets

**This repository never holds data.** Not rows, not images, not per-person tables, not derived tables, whatever the dataset's licence. Keep data on your own computer, and get it from its source under its own terms.

Why: a leak can't be taken back. Forks and clones keep every file forever, and nobody can remove anything from history. Links and instructions carry no such risk, and the source stays the copy of record.

## Follow each dataset's agreement

**Whoever does the work, person or agent, is responsible for following the agreement of every dataset they use.** Know who may see the data, whether AI tools may be used, and which results may be shared. We trust you to do that, and no check does it for you.

- **Read the agreement at its source before you start.** Agreements change, and many now have a part on AI. If you can't tell what one allows, ask the study first.
- **Writing code isn't the same as seeing data.** Many agreements keep the data away from AI tools but don't bar code that an AI wrote. Then the AI tests its code on made-up tables, and a person runs it where the data live.
- **Check before you post a result.** A number in a public repository can't be taken back.

[`restricted.txt`](restricted.txt) tracks the few datasets whose terms flatly ban something, each with the exact line and a link. It only repeats what the terms say. Anyone may add or fix an entry.

## Keeping data on your computer

Put downloads outside this repository, for example `~/sci-commons-data/<dataset>/`, and point your code at that folder through a setting or an environment variable, not a path inside the repository. If you must keep data inside your clone, use a folder named `local-data/`, which `.gitignore` keeps out of every commit. Before you or an agent touches a dataset, read its own terms, including what they say about AI tools.

## What the checks refuse

On every pull request, `tools/check_pr.py` refuses, and no label or vote overrides it:

- data files (imaging, archives, spreadsheets, statistics-package files and the like) anywhere;
- tables with a participant ID column or more than 500 rows;
- binary files (pictures, documents, recordings, programs), except pictures in `docs/assets/` and in a manuscript's `figures/` folder;
- any other file in `datasets/`.

The one exception is generated data: tables a script made up, kept in a folder named `synthetic/` or `simulated/` next to that script.
