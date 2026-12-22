"""The loader on made-up tables shaped as OpenBHB's documentation describes. No real file."""
import numpy as np, pandas as pd
from load_openbhb import build
g = np.random.default_rng(3); N = 400; reg = [f"{h}-{r}" for h in ("lh", "rh") for r in [f"region{chr(97 + i)}{chr(97 + j)}" for i in range(6) for j in range(6)][:34]]
roi = pd.DataFrame({"participant_id": np.arange(N)} | {f"{r}_{k}": g.uniform(1, 5, N) for r in reg for k in ("surfarea", "grayvol", "thickavg", "thicknessstd", "meancurv")})
roi.columns = [c.replace("surfarea", "area").replace("grayvol", "volume").replace("thickavg", "thickness") for c in roi.columns]
st = np.array(["ABIDE I", "ABIDE II", "CoRR", "IXI"])[np.arange(N) % 4]; site = np.arange(N) % 8
ppl = pd.DataFrame(dict(participant_id=np.arange(N), age=g.uniform(8, 60, N), sex=g.choice(["male", "female"], N), site=site, study=st)); ppl.loc[0, "age"] = np.nan
qc = pd.DataFrame(dict(participant_id=np.arange(N), euler=np.where(np.arange(N) == 5, -300, -50))); inst = pd.DataFrame(dict(site=range(8), institution=[f"u{i // 2}" for i in range(8)]))
e, ms = build(roi, ppl, qc, inst); assert len(ms) == 207 and len(e) == N - 2 and set(e.sex) == {0, 1}, (len(ms), len(e))
r0 = roi[roi.participant_id == 1].iloc[0]; e1 = e[e.id == "1"].iloc[0]; assert e1["lh_regionaa_area"] == r0["lh-regionaa_area"]; print("loader ok:", len(e), "people,", len(ms), "measures")
