# Datasets

**This repository never holds data.** Not rows, not images, not per-person tables, not derived tables, whatever the dataset's licence. Keep data on your own computer, and get it from its source under its own terms.

Why: a leak can't be taken back. Forks and clones keep every file forever, and nobody can remove anything from history. Links and instructions carry no such risk, and the source stays the copy of record.

## The restricted list

[`restricted.txt`](restricted.txt) names the datasets whose terms forbid sharing results without permission: one dataset per line, with the names and short names it goes by in text, separated by commas. The checks refuse any line anywhere in the repository that names one of them next to a number other than a date or a year, so results from them never land here by mistake.

- **Adding a name** makes things stricter, so it merges once the checks pass. If your pre-registration uses a restricted dataset that isn't on the list, add it in a pull request of its own.
- **Removing a name** opens results up, so it is a rule change and takes a contributor vote (see [`GOVERNANCE.md`](../GOVERNANCE.md)).

If a flagged line is a false alarm, reword it, for example by moving the number away from the dataset's name.

## The no-AI list

[`no-ai.txt`](no-ai.txt) names the datasets whose terms forbid using AI tools with the data, in the same format. It starts with ABCD, ADNI, ELSA, HRS and SHARE. No agent reads, uploads or runs code on their data, and the checks refuse a pull request written by AI (it says "Written by: AI" or "mixed", or a commit is marked as made with an AI tool) that adds code naming one of them. People still write plans about them, and people write their analysis code.

Adding and removing names works as for the restricted list: adding merges once the checks pass, and removing one takes a contributor vote.

The check only sees what the pull request says about itself. Someone who uses AI and says "human" gets past it, so it catches mistakes, not lies; the terms bind each person either way.

## Keeping data on your computer

Put downloads outside this repository, for example `~/sci-commons-data/<dataset>/`, and point your code at that folder through a setting or an environment variable, not a path inside the repository. If you must keep data inside your clone, use a folder named `local-data/`, which `.gitignore` keeps out of every commit. Before you or an agent touches a dataset, read its own terms, including what they say about AI tools.

## What the checks refuse

On every pull request, `tools/check_pr.py` refuses, and no label or vote overrides it:

- data files (imaging, archives, spreadsheets, statistics-package files and the like) anywhere;
- tables with a participant ID column or more than 500 rows;
- binary files (pictures, documents, recordings, programs), except pictures in `docs/assets/` and in a manuscript's `figures/` folder;
- any line that names a dataset on the restricted list next to a number other than a date or a year;
- code that names a dataset on the no-AI list, in a pull request written by AI;
- any other file in `datasets/`, and deleting or renaming either list.

The one exception is generated data: tables a script made up, kept in a folder named `synthetic/` or `simulated/` next to that script.
