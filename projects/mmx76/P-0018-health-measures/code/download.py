"""Get the public NHANES files and, once the plan is locked, the public linked mortality files.

Run: python3 download.py DATA_FOLDER [--deaths]     Keep DATA_FOLDER outside the repository.
"""
import hashlib
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROUNDS = dict(zip(range(1999, 2015, 2), ["", "_B", "_C", "_D", "_E", "_F", "_G", "_H"]))
SURVEY = "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/{year}/DataFiles/{file}.xpt"
DEATHS = "https://ftp.cdc.gov/pub/Health_Statistics/NCHS/datalinkage/linked_mortality/{file}"
OLD_BLOOD = {1999: ["LAB25", "LAB13", "LAB10", "LAB11", "LAB18"],
             2001: ["L25_B", "L13_B", "L10_B", "L11_B", "L40_B"],
             2003: ["L25_C", "L13_C", "L10_C", "L11_C", "L40_C"]}


def survey_files(year):
    s = ROUNDS[year]
    asked = [f + s for f in ("DEMO", "HUQ", "SMQ", "MCQ", "BPQ", "DIQ", "PFQ", "WHQ", "BMX", "BPX")]
    kidney = ["KIQ" if year == 1999 else "KIQ_U" + s]
    blood = OLD_BLOOD.get(year) or [f + s for f in ["CBC", "TCHOL", "HDL", "GHB", "BIOPRO"] + ["CRP"] * (year < 2011)]
    return asked + kidney + blood


def death_file(year):
    return f"NHANES_{year}_{year + 1}_MORT_2019_PUBLIC.dat"


def fetch(url, to):
    if not to.exists():
        for wait in (2, 4, 8, 16, None):
            try:
                body = urllib.request.urlopen(url, timeout=120).read()
                break
            except urllib.error.HTTPError:
                raise
            except OSError:
                if wait is None:
                    raise
                time.sleep(wait)
        if to.suffix == ".xpt" and not body.startswith(b"HEADER RECORD"):
            raise ValueError(f"{url} is not a data file")
        part = to.with_name(to.name + ".part")
        part.write_bytes(body)
        part.rename(to)
    return hashlib.sha256(to.read_bytes()).hexdigest()


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    jobs = [(SURVEY.format(year=y, file=f), folder / f"{f}.xpt") for y in ROUNDS for f in survey_files(y)]
    if "--deaths" in sys.argv:
        jobs += [(DEATHS.format(file=death_file(y)), folder / death_file(y)) for y in ROUNDS]
    with ThreadPoolExecutor(6) as pool:
        sums = list(pool.map(lambda j: fetch(*j), jobs))
    (folder / "checksums.tsv").write_text("".join(f"{s}\t{to.name}\n" for s, (_, to) in zip(sums, jobs)))
    print(len(jobs), "files")
