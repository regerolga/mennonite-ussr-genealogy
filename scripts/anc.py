#!/usr/bin/env python3
"""Обход прямых предков в локальной копии GRanDMA.

Использование:
  anc.py <папка_базы> <GM#> [--max-gen 15] [--out предки.tsv]

Пишет TSV: поколение, номер Ахнентафеля, GM#, имя, рождение, смерть, тупик.
«Тупик» = у персоны в базе нет семьи родителей: это кандидаты на поиск
под другими написаниями фамилии и в других источниках.
Для дат рождения/смерти сначала постройте индекс:  gm.py <папка_базы> index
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
        print("Индекс событий не найден — даты будут пустыми. Запустите: gm.py <папка> index", file=sys.stderr)

    rows, seen, queue = [], {}, [(a.gm, 1, 0)]  # (GM#, Ахнентафель, поколение)
    while queue:
        gm, ahn, gen = queue.pop(0)
        p = db.person(gm)
        if not p:
            continue
        ev = {tag: date for tag, date, _ in idx.get(gm, [])}
        father, mother = db.parents(gm)
        dup = gm in seen  # при эндогамии один предок встречается под разными номерами
        seen.setdefault(gm, ahn)
        rows.append([gen, ahn, gm, p["name"], ev.get("BIRT", ""), ev.get("DEAT", ""),
                     "да" if not (father or mother) else "",
                     f"повтор #{seen[gm]}" if dup else ""])
        if dup or gen >= a.max_gen:
            continue
        if father: queue.append((father, ahn * 2, gen + 1))
        if mother: queue.append((mother, ahn * 2 + 1, gen + 1))

    out = Path(a.out or f"предки_GM{a.gm}.tsv")
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["поколение", "ахнентафель", "GM#", "имя", "рождение", "смерть", "тупик", "повтор"])
        w.writerows(rows)
    uniq = len(seen) - 1
    ends = sum(1 for r in rows if r[6] and not r[7])
    print(f"{out}: {uniq} уникальных предков, {len(rows) - 1 - uniq} повторов (эндогамия), {ends} тупиков")


if __name__ == "__main__":
    main()
