# Datasets

**This repository never holds data.** Not rows, not images, not per-person tables, not derived tables, whatever the dataset's licence. Each dataset gets one file here instead: where to get it, its terms, whether AI agents may touch it, and instructions for agents. You keep the data on your own computer.

Why: a leak can't be taken back. Forks and clones keep every file forever, and after the owner account is locked nobody can remove anything from history. Links and instructions carry no such risk, and the source stays the copy of record.

Each dataset is a folder of dated notes: `datasets/<name>/<YYYY-MM-DD>.md`, for example `datasets/hrs/2026-12-20.md`. The newest note is the one that counts; older notes stay as the record of what the terms said and when. Notes are never edited or deleted. When terms change or a note needs correcting, add a new note with a later date. Each note starts with a short header:

```
---
name: Full name of the dataset
access: public | restricted
license: the licence or agreement that governs it
source: where to get it (a link)
ai_tools: allowed | barred | check the terms
aliases: names the dataset goes by in text, comma-separated
---
For agents: how to get the data, where to keep it, what may and may not be done with it, and what to cite.
```

## What each field means

| Field | Meaning |
|---|---|
| `access: public` | Anyone may download it from the source, under its licence. Summary numbers (counts, means, effect sizes) may appear here. |
| `access: restricted` | It needs an agreement or an application. No number computed from it ever appears here: the checks refuse any line that names it next to a number. |
| `ai_tools: allowed` | Agents may read the data on your computer, within the licence. |
| `ai_tools: barred` | The terms forbid AI tools with the data. No agent reads it, uploads it or runs code on it. Agents may still read the public documentation and help write code that you run yourself, if the terms allow that. |
| `ai_tools: check the terms` | The terms don't settle it; read them before an agent touches the data. |

## Keeping data on your computer

Put downloads outside this repository, for example `~/sci-commons-data/<dataset>/`, and point your code at that folder through a setting or an environment variable, not a path inside the repository. If you must keep data inside your clone, use a folder named `local-data/`, which `.gitignore` keeps out of every commit.

## Adding a dataset or a new note

- **One note per pull request:** add `datasets/<name>/<YYYY-MM-DD>.md`, dated today and after the dataset's newest note. Read the licence or agreement yourself and quote what it says about sharing and about AI tools, with a link.
- **Merges on its own** when the note is `restricted` and no looser about AI tools than the note before it.
- **Needs a contributor vote on the rules** (see `GOVERNANCE.md`) when the note is `public`, or loosens `ai_tools` (for example from `barred` to `allowed`), because the checks read these notes.
- **Never:** an edit to or deletion of an existing note. The checks refuse it whatever the labels.

## What the checks refuse

On every pull request, `tools/check_pr.py` refuses, and no label or vote overrides it:

- data files (imaging, archives, spreadsheets, statistics-package files and the like) anywhere;
- tables with a participant ID column or more than 500 rows;
- binary files (pictures, documents, recordings, programs), except pictures in `docs/assets/` and in a manuscript's `figures/` folder;
- any line that names a `restricted` dataset (by name or alias) and also holds a number other than a date or a year.

The one exception is generated data: tables a script made up, kept in a folder named `synthetic/` or `simulated/` next to that script. If a flagged line is a false alarm, reword it, for example by moving the number away from the dataset's name.
