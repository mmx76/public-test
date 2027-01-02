"""Download the file lists, participant tables and scan times of the eight OpenNeuro datasets. No image.

Usage: python3 get_lists.py OUT_DIR   (makes OUT_DIR/lists and OUT_DIR/meta; about 5,000 small files)
"""
import html, os, re, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from scan_list import DATASETS

BUCKET = "https://s3.amazonaws.com/openneuro.org"
ITEM = re.compile(r"<Contents><Key>(.*?)</Key>.*?<ETag>(.*?)</ETag>.*?<Size>(\d+)</Size>", re.S)


def get(url):
    for i in range(6):
        try:
            return urllib.request.urlopen(url, timeout=90).read()
        except OSError as e:
            err = e
    raise err


def listing(ds, out):
    token, rows = None, []
    while True:
        x = get(f"{BUCKET}?list-type=2&prefix={ds}/&max-keys=1000" + (f"&continuation-token={urllib.parse.quote(token)}" if token else "")).decode()
        rows += [(html.unescape(k), html.unescape(e).strip('"'), n) for k, e, n in ITEM.findall(x)]
        m = re.search(r"<NextContinuationToken>(.*?)</NextContinuationToken>", x)
        if not m:
            break
        token = html.unescape(m.group(1))
    open(f"{out}/lists/{ds}.tsv", "w").write("\n".join("\t".join(r) for r in rows)); return rows


def main(out):
    os.makedirs(f"{out}/lists", exist_ok=True)
    with ThreadPoolExecutor(8) as ex:
        keys = [r[0] for rows in ex.map(lambda ds: listing(ds, out), DATASETS) for r in rows]
    def wanted(k):
        p = k.split("/")
        return (len(p) == 2 and p[1].endswith((".tsv", ".json"))) or (p[1].startswith("sub-") and k.endswith("scans.tsv")) or k == "ds004837/derivatives/participants.csv"
    def save(k):
        f = f"{out}/meta/{k}"
        if not os.path.exists(f):
            d = get(f"{BUCKET}/{urllib.parse.quote(k)}"); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "wb").write(d)
    keys = [k for k in keys if wanted(k)]
    with ThreadPoolExecutor(32) as ex:
        list(ex.map(save, keys))
    print(len(keys), "files")


if __name__ == "__main__":
    main(sys.argv[1])
