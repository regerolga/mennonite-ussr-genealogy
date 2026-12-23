#!/usr/bin/env python3
"""Case registers (CSV) -> GEDCOM 5.5.1.

  to_gedcom.py --case-dir <case> [--min-status single-source] [--out tree.ged] [--include-living]

People who may be alive are written as "Living" without dates, places or sources
unless --include-living is given.
"""
import csv, re, sys, argparse
from datetime import date
from pathlib import Path
ORDER = ["hypothesis", "single-source", "corroborated", "strongly-corroborated"]
ap = argparse.ArgumentParser(); ap.add_argument("--case-dir", required=True)
ap.add_argument("--out"); ap.add_argument("--min-status", default="single-source", choices=ORDER)
ap.add_argument("--include-living", action="store_true")
a = ap.parse_args(); case = Path(a.case_dir)
rd = lambda f: list(csv.DictReader(open(case / f, encoding="utf-8-sig")))
persons = {}
for p in rd("person-register.csv"):
    pid = p.get("person_id")
    if not pid: continue
    if pid in persons: sys.exit(f"person_id {pid} is used twice in person-register.csv")
    persons[pid] = p


def maybe_living(p):
    if (p.get("living_status") or "").strip().casefold().startswith("deceased"): return False
    if any((p.get(k) or "").strip() for k in ("death_date", "death_place", "death_estimate")): return False
    years = re.findall(r"\b(1[5-9]\d\d|20\d\d)\b", f"{p.get('birth_date') or ''} {p.get('birth_estimate') or ''}")
    return not years or max(map(int, years)) > date.today().year - 110


hidden = set() if a.include_living else {pid for pid, p in persons.items() if maybe_living(p)}
rels = [r for r in rd("relationship-register.csv")
        if r.get("status") in ORDER and ORDER.index(r["status"]) >= ORDER.index(a.min_status)]
ix = {pid: f"@I{n}@" for n, pid in enumerate(persons, 1)}
fams, parents_of = {}, {}
for r in rels:
    A, B = r["person_a_id"], r["person_b_id"]
    if A not in persons or B not in persons: sys.exit(f"Unknown person_id in {r['relationship_id']}")
    if r["relationship_type"] in ("parent-of", "parent-child"): parents_of.setdefault(B, set()).add(A)
    elif r["relationship_type"] in ("spouse-of", "spouse"): fams.setdefault(tuple(sorted((A, B))), set())
for child, ps in parents_of.items():
    # One known parent stays a one-parent family: a spouse isn't the other parent without evidence.
    key = tuple(sorted(ps))
    if len(key) > 2: sys.exit(f"{child} has {len(key)} parents at this status: {', '.join(key)}. Resolve it in the register first.")
    fams.setdefault(key, set()).add(child)
L = ["0 HEAD", "1 SOUR ex-ussr-kinship-research", "1 GEDC", "2 VERS 5.5.1",
     "2 FORM LINEAGE-LINKED", "1 CHAR UTF-8", "1 SUBM @U1@", "0 @U1@ SUBM", "1 NAME Not stated"]
famid = {k: f"@F{n}@" for n, k in enumerate(fams, 1)}
for pid, p in persons.items():
    L.append(f"0 {ix[pid]} INDI"); name = (p.get("preferred_label") or pid).strip(); parts = name.split()
    if pid in hidden:
        L += [f"1 NAME Living /{parts[0]}/" if len(parts) > 1 else "1 NAME Living", "1 SEX U"]
    else:
        L.append(f"1 NAME {' '.join(parts[1:])} /{parts[0]}/" if len(parts) > 1 else f"1 NAME {name}")
        L.append(f"1 SEX {(p.get('sex') or 'U').strip()[:1].upper()}")
    for tag, d, pl in () if pid in hidden else (("BIRT", "birth_date", "birth_place"), ("DEAT", "death_date", "death_place")):
        if p.get(d) or p.get(pl):
            L.append(f"1 {tag}")
            if p.get(d): L.append(f"2 DATE {p[d]}")
            if p.get(pl): L.append(f"2 PLAC {p[pl]}")
    L.append(f"1 REFN {pid}")
    if p.get("source_artifact_ids") and pid not in hidden: L.append(f"1 NOTE Sources: {p['source_artifact_ids']}")
    for k, f in famid.items():
        if pid in k: L.append(f"1 FAMS {f}")
        if pid in fams[k]: L.append(f"1 FAMC {f}")
for k, f in famid.items():
    L.append(f"0 {f} FAM")
    for pid in k:
        L.append(f"1 {'WIFE' if (persons[pid].get('sex') or 'U')[:1].upper() == 'F' else 'HUSB'} {ix[pid]}")
    for c in sorted(fams[k]): L.append(f"1 CHIL {ix[c]}")
L.append("0 TRLR")
out = Path(a.out or case / "tree.ged"); out.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"{out}: {len(persons)} persons, {len(fams)} families, {len(rels)} links (status >= {a.min_status})")
if hidden: print(f"Written as Living, without details: {len(hidden)} ({', '.join(sorted(hidden))})")
