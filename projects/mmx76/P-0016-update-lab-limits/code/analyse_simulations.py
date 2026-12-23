"""Tables from the simulated streams (sections 5, 7 and 9). Written by AI (Claude).

    python3 analyse_simulations.py --sim <folder with the .npz files> --tables <folder for summary tables>
"""
import argparse, os
import numpy as np
import simulate as sim
from analyse import write


def summary(folder):
    rows = []
    for case, c in sim.CASES.items():
        for truth in sim.TRUTHS:
            f = os.path.join(folder, f"{case}_{truth}.npz")
            if not os.path.exists(f):
                continue
            z = np.load(f, allow_pickle=True)
            b, n = c["before"], c["before"] + c["after"]
            al = z["alarms"]
            for m in sorted({k.split("/")[0] for k in z.files if "/" in k}):
                g = lambda k: z[f"{m}/{k}"]
                avg, se = g("average"), g("average_se")
                r = dict(case=case, people=truth, method=m)
                if c["after"]:
                    x, s = avg[b:], se[b:]                                    # x[0]: the first person after the change
                    at = [sim.close_from(x + q * s) for q in (0, -1.96, 1.96)]
                    r.update(rate_first_after=x[0], recovery=at[0], recovery_low=at[1], recovery_high=at[2],
                             share_doubled_after=np.mean(x[:-1] > sim.learn.TOO_HIGH), rate_end=x[-1],
                             distance_after=g("distance")[b:n].mean())
                else:
                    low = sim.learn.MIN_N
                    at = [sim.close_from((avg + q * se)[low:]) for q in (0, -1.96, 1.96)]
                    at = [None if v is None else v + low for v in at]
                    r.update(close_from=at[0], close_from_low=at[1], close_from_high=at[2],
                             streams_doubled_500=g("doubled")[1:501].mean(), streams_doubled_1000=g("doubled")[1:].mean(),
                             distance_500=g("distance")[1:501].mean(), rate_500=avg[500], rate_1000=avg[1000],
                             below_1000=g("below")[1000], above_1000=g("above")[1000])
                    if "share" in c:
                        r.update(unhealthy_flagged_start=g("unwell_flagged")[0], unhealthy_flagged_500=g("unwell_flagged")[500],
                                 unhealthy_flagged_1000=g("unwell_flagged")[1000])
                if "restart" in m and len(al):
                    a = al[al[:, 0] == m][:, 1:].astype(int)
                    if c["after"]:
                        late = a[a[:, 0] >= b]; first = late[np.lexsort((late[:, 0],))] if len(late) else late
                        r.update(alarms_before=np.sum(a[:, 0] < b) / sim.REPS, alarms_after=len(late) / sim.REPS,
                                 delay_median=np.median(late[:, 0] - b + 1) if len(late) else None,
                                 dating_error_median=np.median(np.abs(late[:, 1] - b)) if len(late) else None)
                    else:
                        r.update(alarms_500=np.sum(a[:, 0] < 500) / sim.REPS, alarms_1000=len(a) / sim.REPS)
                rows.append(r)
    return rows


def refits(folder):
    rows = []
    for case in list(sim.CASES) + ["other_slope"]:
        c = sim.CASES.get(case, sim.CASES["healthy"])
        for truth in sim.TRUTHS[1:]:
            f = os.path.join(folder, f"{case}_{truth}_refit.npz")
            if not os.path.exists(f):
                continue
            z = np.load(f); grid, b = z["grid"], c["before"]
            for m in sorted({k.rsplit("/", 1)[0] for k in z.files if "/" in k}):
                avg, se = z[m + "/average"], z[m + "/average_se"]
                use = grid >= (b if c["after"] else 0)
                at = sim.close_range(avg[use], se[use], grid[use] - (b if c["after"] else 0))
                rows.append(dict(case=case, people=truth, method=m, samples_until_close=at[0], low=at[1], high=at[2],
                                 rate_at_100=avg[grid == 100][0], rate_at_end=avg[-1], distance_end=z[m + "/distance"][-1]))
    return rows


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--sim", required=True); ap.add_argument("--tables", required=True)
    a = ap.parse_args(); os.makedirs(a.tables, exist_ok=True)
    rows = summary(a.sim)
    for t in sim.TRUTHS:
        write(os.path.join(a.tables, f"simulated_streams_{t}.tsv"), [r for r in rows if r["people"] == t])
    write(os.path.join(a.tables, "simulated_refits.tsv"), refits(a.sim))


if __name__ == "__main__":
    main()
