#!/usr/bin/env python3
"""Give each new question in priorities/ the next free P-NNNN number.

Pull requests add priorities/new-<anything>.md so that no one picks a number
and two pull requests never collide. Run on main after each merge (the maintain
Action does this). Numbers are never reused, even after a file is deleted:
status/last-id.txt keeps the highest number given so far.
"""
import re

from commons import PID, PRIORITIES, STATUS


def assign():
    if not PRIORITIES.is_dir():
        return []
    last_file = STATUS / "last-id.txt"
    taken = [int(PID.match(p.stem).group(1)) for p in PRIORITIES.glob("P-*.md") if PID.match(p.stem)]
    last = max(taken + [int(last_file.read_text()) if last_file.exists() else 0])
    moved = []
    for p in sorted(PRIORITIES.glob("*.md")):
        if PID.match(p.stem) or p.name.lower() == "readme.md":
            continue
        last += 1
        target = PRIORITIES / f"P-{last:04d}.md"
        question = " ".join(ln.strip() for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip())
        target.write_text(question + "\n", encoding="utf-8")
        p.unlink()
        moved.append((p.name, target.name))
    if moved or not last_file.exists():
        STATUS.mkdir(exist_ok=True)
        last_file.write_text(f"{last}\n")
    return moved


if __name__ == "__main__":
    for old, new in assign():
        print(f"{old} -> {new}")
