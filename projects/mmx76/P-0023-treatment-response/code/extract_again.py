#!/usr/bin/env python3
"""Second, separate reading of averages and SDs from ClinicalTrials.gov records.

Written from the plan and a written brief, without seeing the first program.
Input:  choices.csv (which outcome, set and groups) and trials.jsonl (records).
Output: rows2.csv, one row per kept choice. Prints counts only, no averages.

Usage: python3 extract_again.py [folder]
"""
import csv
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

MIN_PEOPLE = 10
COLUMNS = ["role", "nct", "drug", "n1", "m1", "s1", "df1", "n0", "m0", "s0", "done1", "done0"]
NUMBER = re.compile(r"[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?")


def to_float(text):
    """The number in a registry field, or None when it isn't a single plain number."""
    if text is None:
        return None
    text = str(text).strip().replace("\u2212", "-")
    if re.fullmatch(r"[+-]?\d{1,3}(,\d{3})+(\.\d*)?", text):  # commas between thousands only
        text = text.replace(",", "")
    return float(text) if NUMBER.fullmatch(text) else None


def to_count(text):
    value = to_float(text)
    return int(value) if value is not None and value == int(value) and value >= 0 else None


def people(measure, group_set):
    """People per group: the set's own denominators when it has them, else the outcome's.

    Some outcomes also count eyes, joints and so on. Only the 'Participants' line is used.
    """
    for holder in (group_set, measure):
        for line in holder.get("denoms") or []:
            if line.get("units", "").strip().lower() == "participants":
                return {c["groupId"]: to_count(c.get("value")) for c in line["counts"]}
    return {}


def read_group(gid, counts, cells):
    """(n, mean, sd) and None, or None and the reason the group can't be used."""
    n = counts.get(gid)
    cell = cells.get(gid)
    if n is None:
        return None, "no number of people"
    if n < MIN_PEOPLE:
        return None, "fewer than 10 people"
    if cell is None:
        return None, "no values"
    mean, sd = to_float(cell.get("value")), to_float(cell.get("spread"))
    if mean is None:
        return None, "average missing or not a number"
    if sd is None:
        return None, "SD missing or not a number"
    if sd <= 0:
        return None, "SD is zero or negative"
    return (n, mean, sd), None


def clean_title(text):
    return " ".join((text or "").split())


def finished(record, titles):
    """Completed / started in the first period, summed over the groups with these titles.

    None unless every title matches exactly one participant-flow group.
    """
    flow = record["resultsSection"].get("participantFlowModule") or {}
    periods = flow.get("periods") or []
    if not periods:
        return None
    ids = []
    for title in titles:
        hit = [g["id"] for g in flow.get("groups", []) if clean_title(g.get("title")) == clean_title(title)]
        if len(hit) != 1:
            return None
        ids.append(hit[0])
    total = {}
    for kind in ("STARTED", "COMPLETED"):
        stones = [m for m in periods[0].get("milestones", []) if m.get("type") == kind]
        if len(stones) != 1:
            return None
        got = {a["groupId"]: to_count(a.get("numSubjects")) for a in stones[0].get("achievements", [])}
        numbers = [got.get(i) for i in ids]
        if None in numbers:
            return None
        total[kind] = sum(numbers)
    return total["COMPLETED"] / total["STARTED"] if total["STARTED"] else None


def extract(choice, record, log):
    """One output row, or None when the choice is dropped."""
    measure = record["resultsSection"]["outcomeMeasuresModule"]["outcomeMeasures"][int(choice["outcome"])]
    group_set = measure["classes"][int(choice["set"])]
    titles = {g["id"]: g.get("title", "") for g in measure["groups"]}
    arms = choice["arms"].split("|")

    # The choice has to point at what it says it points at.
    if measure["title"] != choice["title"] or titles[choice["placebo"]] != choice["placebo_title"] \
            or "|".join(titles[a] for a in arms) != choice["arm_titles"]:
        raise ValueError(f"{choice['nct']}: the choice doesn't match the record")

    counts = people(measure, group_set)
    cells = {m["groupId"]: m for m in group_set["categories"][0]["measurements"]}

    placebo, why = read_group(choice["placebo"], counts, cells)
    if placebo is None:
        log["dropped"][f"placebo: {why}"] += 1
        return None
    kept, reasons = [], []
    for arm in arms:
        got, why = read_group(arm, counts, cells)
        if got is None:
            reasons.append(why)
        else:
            kept.append((arm, *got))
    if not kept:
        log["dropped"]["drug: " + " / ".join(sorted(set(reasons)))] += 1
        return None
    for why in reasons:
        log["drug groups left out of kept choices"][why] += 1

    log["paramType"][measure.get("paramType")] += 1
    log["dispersionType"][measure.get("dispersionType")] += 1
    if measure.get("paramType") != "MEAN" or measure.get("dispersionType") != "Standard Deviation":
        log["off type"][choice["nct"]] += 1

    n1 = sum(n for _, n, _, _ in kept)
    df1 = sum(n - 1 for _, n, _, _ in kept)
    if len(kept) == 1:  # no round trip through the square
        m1, s1 = kept[0][2], kept[0][3]
    else:
        m1 = math.fsum(n * m for _, n, m, _ in kept) / n1
        s1 = math.sqrt(math.fsum((n - 1) * s * s for _, n, _, s in kept) / df1)
    n0, m0, s0 = placebo
    done1 = finished(record, [titles[k[0]] for k in kept])
    done0 = finished(record, [titles[choice["placebo"]]])
    log["done"][(done1 is not None, done0 is not None)] += 1
    return dict(role=choice["role"], nct=choice["nct"], drug=choice["drug"], n1=n1, m1=m1, s1=s1, df1=df1,
                n0=n0, m0=m0, s0=s0, done1="" if done1 is None else done1, done0="" if done0 is None else done0)


def main(folder):
    with open(folder / "choices.csv", newline="", encoding="utf-8") as f:
        choices = list(csv.DictReader(f))
    wanted = {}
    for i, c in enumerate(choices):
        wanted.setdefault(c["nct"], []).append(i)
    log = {k: Counter() for k in ("dropped", "drug groups left out of kept choices", "paramType",
                                  "dispersionType", "off type", "done")}
    rows, seen = {}, set()
    with open(folder / "trials.jsonl", encoding="utf-8") as f:
        for line in f:
            record = json.loads(line)
            nct = record["protocolSection"]["identificationModule"]["nctId"]
            if nct not in wanted:
                continue
            if nct in seen:
                raise ValueError(f"{nct} is in the file twice")
            seen.add(nct)
            for i in wanted[nct]:
                row = extract(choices[i], record, log)
                if row:
                    rows[i] = row
    if seen != set(wanted):
        raise ValueError(f"{len(set(wanted) - seen)} trials have no record")
    with open(folder / "rows2.csv", "w", newline="", encoding="utf-8") as f:
        out = csv.DictWriter(f, COLUMNS, lineterminator="\n")
        out.writeheader()
        out.writerows(rows[i] for i in sorted(rows))  # same order as choices.csv; floats keep all digits
    print(len(choices), "choices,", len(rows), "kept,", len(choices) - len(rows), "dropped")
    print("kept by role", Counter(r["role"] for r in rows.values()), "trials", len({r["nct"] for r in rows.values()}))
    for name, counter in log.items():
        print(name, dict(counter))


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent)
