"""List the first T1-weighted scan of every person in the eight OpenNeuro datasets, and when each person arrived.

Usage: python3 scan_list.py LISTS_DIR META_DIR OUT.tsv
Reads file lists and scan times only: no group, no image. Arrival is the time of the T1-weighted scan. ds005234 has only MEG
times, so its earliest scan time is used. ds004837 has only MEG times in its scan lists, but its participant table gives the date of the MRI,
so that date is used, with the MEG date for ties.
"""
import csv, datetime as dt, glob, os, re, sys

DATASETS = "ds007522 ds003653 ds007694 ds004466 ds005234 ds003568 ds002862 ds004837".split()


def when(s):
    s = re.sub(r"(Z|[+-]\d\d:?\d\d)$", "", s or "")
    return dt.datetime.fromisoformat(s) if s[:4].isdigit() else None


def main(lists, meta, out):
    rows = []
    for ds in DATASETS:
        size = {}
        for l in open(f"{lists}/{ds}.tsv"):
            k, _, n = l.rstrip("\n").split("\t")
            if k.split("/")[1].startswith("sub-") and k.endswith("_T1w.nii.gz"):
                size[k] = n
        mri = {}
        if ds == "ds004837":
            for r in csv.reader(open(f"{meta}/{ds}/derivatives/participants.csv", encoding="utf-8-sig")):
                if r[0].isdigit():
                    mri[f"sub-{r[0]}A"] = dt.datetime.strptime(r[13], "%m/%d/%Y")
        times, other = {}, {}
        for f in glob.glob(f"{meta}/{ds}/sub-*/**/*scans.tsv", recursive=True):
            for r in csv.DictReader(open(f, encoding="utf-8-sig"), delimiter="\t"):
                t = when(r.get("acq_time")); s = f[len(f"{meta}/{ds}/"):].split("/")[0]
                if t:
                    times[f"{os.path.dirname(f)[len(meta) + 1:]}/{r['filename']}"] = t; other[s] = min(other.get(s, t), t)
        people = {}
        for k in size:
            people.setdefault(k.split("/")[1], []).append(k)
        for s, ks in people.items():
            # sessions sort as ses-01 < ses-02 < ses-follow01; a baseline scan always comes before a follow-up
            k = min(ks, key=lambda x: ("follow" in x, times.get(x, dt.datetime.max), x))
            t = mri.get(s) or times.get(k) or other.get(s)
            rows.append((ds, s, k, size[k], t.isoformat() if t else "", other[s].isoformat() if s in other else ""))
    with open(out, "w") as h:
        h.write("dataset\tperson\tfile\tsize\tarrival\tfirst_time\n"); h.writelines("\t".join(r) + "\n" for r in sorted(rows))
    for ds in DATASETS:
        v = [r for r in rows if r[0] == ds]
        print(ds, len(v), "without time:", sum(r[4] == "" for r in v), "follow-up only:", sum("follow" in r[2] for r in v), f"{sum(int(r[3]) for r in v) / 1e9:.1f} GB")


if __name__ == "__main__":
    main(*sys.argv[1:4])
