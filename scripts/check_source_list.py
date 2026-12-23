#!/usr/bin/env python3
"""Check an archive source list (see references/archive-source-list.md).

Usage:  check_source_list.py <archive-source-list.csv> [--max-age 180]

Prints the list by priority and what is missing. Exit code 1 = there are problems.
"""
import argparse, csv, sys
from datetime import date

STATUS = {"lead", "confirmed", "requested", "answered", "closed"}
ALWAYS = ["question", "record_type", "record_creator", "custodian_today", "place_then", "date_range"]
CHECKED = ["official_url", "checked_on", "years_covered", "request_channel"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv"); ap.add_argument("--max-age", type=int, default=180)
    a = ap.parse_args()
    with open(a.csv, encoding="utf-8-sig", newline="") as f:
        rows = [{k: (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]
    if not rows:
        sys.exit("The list is empty.")
    bad, seen_id, seen_req = [], set(), {}
    for n, r in enumerate(rows, 2):
        g = lambda k: r.get(k, "")
        rid = g("source_id") or f"line {n}"
        if not g("source_id"): bad.append(f"{rid}: no source_id")
        if rid in seen_id: bad.append(f"{rid}: source_id used twice")
        seen_id.add(rid)
        if g("status") not in STATUS: bad.append(f"{rid}: status '{g('status')}' is not one of {', '.join(sorted(STATUS))}")
        if g("priority") not in {"1", "2", "3"}: bad.append(f"{rid}: priority must be 1, 2 or 3")
        need = ALWAYS + (CHECKED if g("status") in {"confirmed", "requested"} else [])
        miss = [k for k in need if not g(k)]
        if miss: bad.append(f"{rid}: missing {', '.join(miss)}")
        if g("status") in {"lead", "confirmed", "requested"} and not g("next_step"):
            bad.append(f"{rid}: open entry without next_step")
        if g("checked_on"):
            try:
                age = (date.today() - date.fromisoformat(g("checked_on"))).days
                if age < 0: bad.append(f"{rid}: checked_on is in the future")
                elif age > a.max_age and g("status") in {"lead", "confirmed"}:
                    bad.append(f"{rid}: official page read {age} days ago, read it again")
            except ValueError:
                bad.append(f"{rid}: checked_on must be YYYY-MM-DD")
        key = tuple(g(k).casefold() for k in ("question", "custodian_today", "record_type"))
        if all(key) and key in seen_req: bad.append(f"{rid}: same request as {seen_req[key]}")
        seen_req.setdefault(key, rid)
    for r in sorted(rows, key=lambda r: r.get("priority") or "9"):
        print(f"[{r.get('priority')}] {r.get('status'):<9} {r.get('custodian_today')} | {r.get('record_type')} | {r.get('question')}")
    top = sum(r.get("priority") == "1" and r.get("status") in {"lead", "confirmed"} for r in rows)
    if top > 5: bad.append(f"{top} open entries have priority 1, keep it to about five")
    print(f"\n{len(rows)} entries, {len(bad)} problems")
    for b in bad: print(" -", b)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
