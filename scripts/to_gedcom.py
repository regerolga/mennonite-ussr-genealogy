#!/usr/bin/env python3
# to_gedcom.py --case-dir <дело> [--min-status single-source] [--out tree.ged]
import csv, sys, argparse
from pathlib import Path
ORDER = ["hypothesis", "single-source", "corroborated", "strongly-corroborated"]
ap = argparse.ArgumentParser(); ap.add_argument("--case-dir", required=True)
ap.add_argument("--out"); ap.add_argument("--min-status", default="single-source", choices=ORDER)
a = ap.parse_args(); case = Path(a.case_dir)
rd = lambda f: list(csv.DictReader(open(case / f, encoding="utf-8-sig")))
persons = {p["person_id"]: p for p in rd("person-register.csv") if p.get("person_id")}
rels = [r for r in rd("relationship-register.csv")
        if r.get("status") in ORDER and ORDER.index(r["status"]) >= ORDER.index(a.min_status)]
ix = {pid: f"@I{n}@" for n, pid in enumerate(persons, 1)}
fams, parents_of = {}, {}
for r in rels:
    A, B = r["person_a_id"], r["person_b_id"]
    if A not in persons or B not in persons: sys.exit(f"Неизвестный person_id в {r['relationship_id']}")
    if r["relationship_type"] == "parent-child": parents_of.setdefault(B, set()).add(A)
    elif r["relationship_type"] == "spouse": fams.setdefault(tuple(sorted((A, B))), set())
for child, ps in parents_of.items():
    key = tuple(sorted(ps))[:2]
    if len(key) == 1:
        cand = [k for k in fams if key[0] in k]
        key = cand[0] if len(cand) == 1 else key
    fams.setdefault(key, set()).add(child)
L = ["0 HEAD", "1 SOUR ex-ussr-kinship-research", "1 GEDC", "2 VERS 5.5.1",
     "2 FORM LINEAGE-LINKED", "1 CHAR UTF-8"]
famid = {k: f"@F{n}@" for n, k in enumerate(fams, 1)}
for pid, p in persons.items():
    L.append(f"0 {ix[pid]} INDI"); name = (p.get("preferred_label") or pid).strip(); parts = name.split()
    L.append(f"1 NAME {' '.join(parts[1:])} /{parts[0]}/" if len(parts) > 1 else f"1 NAME {name}")
    L.append(f"1 SEX {(p.get('sex') or 'U').strip()[:1].upper()}")
    for tag, d, pl in (("BIRT", "birth_date", "birth_place"), ("DEAT", "death_date", "death_place")):
        if p.get(d) or p.get(pl):
            L.append(f"1 {tag}")
            if p.get(d): L.append(f"2 DATE {p[d]}")
            if p.get(pl): L.append(f"2 PLAC {p[pl]}")
    L.append(f"1 REFN {pid}")
    if p.get("source_artifact_ids"): L.append(f"1 NOTE Источники: {p['source_artifact_ids']}")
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
print(f"{out}: {len(persons)} персон, {len(fams)} семей, связей {len(rels)} (статус >= {a.min_status})")
