"""OpenBHB's tables from its Hugging Face page, about 30 MB: participants, quality control, FreeSurfer Desikan and CAT12 regions. No images.
Downloading means agreeing to the strictest data use agreement of its ten source studies, which a person has to do first.
Usage: python3 get_openbhb.py private_folder --terms-accepted"""
import hashlib, json, re, shutil, sys, urllib.request
from pathlib import Path
HF = "https://huggingface.co"; REPO = "datasets/benoit-dufumier/openBHB"; WANT = r"desikan_roi_features\.csv|cat12vbm_roi.*\.csv"
opener = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "python-urllib"}), timeout=120)

def tree(rev, path=""):
    with opener(f"{HF}/api/{REPO}/tree/{rev}/{path}".rstrip("/")) as r: return json.load(r)

if __name__ == "__main__":
    if sys.argv[2:] != ["--terms-accepted"]: raise SystemExit("Read the terms on the dataset's page first. If they are accepted, add --terms-accepted.")
    out = Path(sys.argv[1]); rev = json.load(opener(f"{HF}/api/{REPO}"))["sha"]; print("version", rev); top = tree(rev); files = [f for f in top if f["path"] in ("participants.tsv", "qc.tsv")]
    for part in [d["path"] for d in top if d["type"] == "directory" and d["path"] in ("train", "val", "validation")]:
        for d in tree(rev, f"{part}/derivatives"):
            if d["type"] == "directory" and re.search("roi", d["path"]): files += [f for f in tree(rev, d["path"]) if f["type"] == "file" and re.search(WANT, f["path"])]
    names = [f["path"] for f in files]; print(len(files), "files,", round(sum(f["size"] for f in files) / 1e6, 1), "MB")
    if len(names) < 6 or sum("desikan" in n for n in names) != 2: raise SystemExit(f"expected two tables and two parts of each region table, found {names}")
    for f in files:
        p = out / f["path"]; p.parent.mkdir(parents=True, exist_ok=True)
        with opener(f"{HF}/{REPO}/resolve/{rev}/{f['path']}") as r, open(p, "wb") as w: shutil.copyfileobj(r, w)
        if p.stat().st_size != f["size"]: raise SystemExit(f"{p} is incomplete")
        print(hashlib.sha256(p.read_bytes()).hexdigest()[:16], f["path"])
