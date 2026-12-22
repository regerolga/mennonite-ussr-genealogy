#!/usr/bin/env python3
"""Walk direct ancestors in a local copy of GRanDMA.

Usage:
  anc.py <db_folder> <GM#> [--max-gen 15] [--out ancestors.tsv]

Writes a TSV: generation, Ahnentafel number, GM#, name, birth, death, dead end, repeat.
"Dead end" = the person has no parents' family in the database: a candidate for
a search under other spellings of the surname and in other sources.
For birth/death dates build the index first:  gm.py <db_folder> index
"""
import argparse, csv, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gm import GM


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("db"); ap.add_argument("gm", type=int)
    ap.add_argument("--max-gen", type=int, default=15)
    ap.add_argument("--out")
    a = ap.parse_args()

    db = GM(a.db)
    idx = db.load_index()
    if not idx:
        print("Event index not found, dates will be empty. Run: gm.py <folder> index", file=sys.stderr)

    rows, seen, queue = [], {}, [(a.gm, 1, 0)]  # (GM#, Ahnentafel, generation)
    while queue:
        gm, ahn, gen = queue.pop(0)
        p = db.person(gm)
        if not p:
            continue
        ev = {tag: date for tag, date, _ in idx.get(gm, [])}
        father, mother = db.parents(gm)
        dup = gm in seen  # under endogamy one ancestor appears under several numbers
        seen.setdefault(gm, ahn)
        rows.append([gen, ahn, gm, p["name"], ev.get("BIRT", ""), ev.get("DEAT", ""),
                     "yes" if not (father or mother) else "",
                     f"repeat #{seen[gm]}" if dup else ""])
        if dup or gen >= a.max_gen:
            continue
        if father: queue.append((father, ahn * 2, gen + 1))
        if mother: queue.append((mother, ahn * 2 + 1, gen + 1))

    out = Path(a.out or f"ancestors_GM{a.gm}.tsv")
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["generation", "ahnentafel", "GM#", "name", "birth", "death", "dead_end", "repeat"])
        w.writerows(rows)
    uniq = len(seen) - 1
    ends = sum(1 for r in rows if r[6] and not r[7])
    print(f"{out}: {uniq} unique ancestors, {len(rows) - 1 - uniq} repeats (endogamy), {ends} dead ends")


if __name__ == "__main__":
    main()
