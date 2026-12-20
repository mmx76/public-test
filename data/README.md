# Shared derived data

Derived tables that anyone may use, so contributors don't each rebuild them. Only datasets marked `access: derivatives-allowed` in [`datasets/`](../datasets/) may have a folder here, named the same as their dataset file (for example `data/rbc/` for `datasets/rbc.md`).

Each folder needs a `README.md` that says, for every file: what it is, which release of the source it came from, the code that built it (with its commit), and the licence it carries. Files keep the source's licence; RBC derivatives, for example, stay CC BY-NC-SA 4.0.

Rules the checks enforce: files of at most 5 MB, no identifying columns beyond the dataset's own anonymous IDs, and nothing from a `restricted` dataset.
