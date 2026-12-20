# Reproducible Brain Charts (RBC)

Tables from RBC's public release, for anyone to use without fetching them again. See [`datasets/rbc.md`](../../datasets/rbc.md).

## `ccnp/`: CCNP participants and T1 quality control

| File | What it is |
|---|---|
| `study-CCNP_desc-participants.tsv` (+ `.json` sidecar) | one row per participant: RBC's anonymous ID, study, site, wave, age, sex, race, ethnicity, BMI, handedness, education, and RBC's harmonized p-factor and bifactor scores |
| `study-CCNP_desc-T1_qc.tsv` (+ `.json` sidecar) | one row per session: Euler number, rater scores, their average and RBC's Pass / Artifact / Fail decision |
| `SHA256SUMS` | checksums of the four files |

- **Source:** `ReproBrainChart/CCNP_BIDS` on GitHub, commit `c05b41f838740bd3c64a6d1a85f8b48ab486de2b` (main, release 0.1), copied byte for byte. No code changed them.
- **Licence:** CC BY-NC-SA 4.0, as RBC releases it: no commercial use, and anything built on these tables is shared under the same licence. RBC shares these data without a data use agreement.
- **Cite:** Shafiei, Esper et al. (2025), *Neuron* 113:3758–3779.e6, doi:10.1016/j.neuron.2025.08.026, and the CCNP study as its `dataset_description.json` asks.
- **Why these:** the smallest RBC study, added as the first test of this folder and its checks. Other RBC tables (FreeSurfer 7.1.1 regional and whole-brain measures for all five studies) can follow the same way.
