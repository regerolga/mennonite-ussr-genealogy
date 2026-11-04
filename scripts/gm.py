#!/usr/bin/env python3
"""Чтение локальной копии GRanDMA (формат Brother's Keeper 7, файлы *.DT7).

Смещения найдены эмпирически на редакции gm2610 (01.10.2026). На другой
редакции сначала проверьте их на известной персоне:  gm.py <папка> person <GM#>

Использование:
  gm.py <папка_базы> person <GM#>      — персона, родители, события
  gm.py <папка_базы> family <id>       — семья: муж, жена, дети
  gm.py <папка_базы> place <id>        — сырая запись места (найти смещение названия)
  gm.py <папка_базы> find <подстрока>  — поиск по полному имени (медленно, полный проход)
  gm.py <папка_базы> index             — построить индекс событий events.idx.tsv

Скрипт только читает файлы базы и ничего в них не пишет.
"""
import mmap, sys
from pathlib import Path

ENC = "latin1"
LEN = {"BKPERSON": 741, "BKMARR": 808, "BKEVENT": 164, "BKLOCATE": 434}
EVENT_TYPES = {1: "BIRT", 13: "DEAT"}  # остальные коды не расшифрованы


def _int(b):
    s = b.decode(ENC, "replace").strip()
    try:
        return int(s)
    except ValueError:
        return 0


def _str(b):
    return b.decode(ENC, "replace").replace("\x00", " ").strip()


class GM:
    def __init__(self, folder):
        self.dir = Path(folder)
        self._mm = {}

    def _map(self, name):
        if name not in self._mm:
            f = open(self.dir / f"{name}.DT7", "rb")
            self._mm[name] = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        return self._mm[name]

    def count(self, name):
        return len(self._map(name)) // LEN[name]

    def raw(self, name, n):
        """Запись номер n (нумерация с 1, как GM#)."""
        if n < 1 or n > self.count(name):
            return None
        L = LEN[name]
        return self._map(name)[(n - 1) * L: n * L]

    def person(self, gm):
        r = self.raw("BKPERSON", gm)
        if r is None:
            return None
        return {"gm": gm, "name": _str(r[18:128]), "surname": _str(r[158:168]),
                "given": _str(r[168:178]), "famc": _int(r[470:478])}

    def family(self, fid):
        r = self.raw("BKMARR", fid)
        if r is None:
            return None
        kids = []
        for tok in r[30:630].decode(ENC, "replace").split():
            try:
                k = int(tok)
            except ValueError:
                continue
            if k > 0:
                kids.append(k)
        return {"id": fid, "husb": _int(r[8:16]), "wife": _int(r[19:27]), "children": kids}

    def parents(self, gm):
        p = self.person(gm)
        if not p or not p["famc"]:
            return None, None
        f = self.family(p["famc"])
        return (f["husb"] or None, f["wife"] or None) if f else (None, None)

    def iter_events(self):
        mm, L = self._map("BKEVENT"), LEN["BKEVENT"]
        for i in range(len(mm) // L):
            r = mm[i * L:(i + 1) * L]
            yield {"person": _int(r[10:18]), "type": _int(r[21:24]),
                   "date": _str(r[26:38]), "place": _int(r[66:74])}

    def build_index(self, out=None):
        """Индекс событий: один проход по BKEVENT (~0,5 ГБ), дальше поиск мгновенный."""
        out = Path(out or self.dir / "events.idx.tsv")
        with open(out, "w", encoding="utf-8") as f:
            for e in self.iter_events():
                if e["person"] and e["type"] in EVENT_TYPES:
                    f.write(f"{e['person']}\t{EVENT_TYPES[e['type']]}\t{e['date']}\t{e['place']}\n")
        return out

    def load_index(self, path=None):
        path = Path(path or self.dir / "events.idx.tsv")
        idx = {}
        if path.exists():
            for line in open(path, encoding="utf-8"):
                pid, tag, date, place = line.rstrip("\n").split("\t")
                idx.setdefault(int(pid), []).append((tag, date, int(place)))
        return idx

    def events(self, gm, idx=None):
        if idx is not None:
            return idx.get(gm, [])
        return [(EVENT_TYPES[e["type"]], e["date"], e["place"])
                for e in self.iter_events() if e["person"] == gm and e["type"] in EVENT_TYPES]


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    db, cmd, args = GM(sys.argv[1]), sys.argv[2], sys.argv[3:]
    if cmd == "person":
        gm = int(args[0]); p = db.person(gm)
        if not p:
            sys.exit(f"GM#{gm}: нет такой записи")
        print(f"GM#{gm}  {p['name']}  (фамилия: {p['surname']}, имя: {p['given']})")
        f, m = db.parents(gm)
        for role, x in (("отец", f), ("мать", m)):
            print(f"  {role}: " + (f"GM#{x} {db.person(x)['name']}" if x else "— нет в базе"))
        idx = db.load_index()
        for tag, date, place in db.events(gm, idx if idx else None):
            print(f"  {tag} {date}  место id {place}")
    elif cmd == "family":
        f = db.family(int(args[0]))
        if not f:
            sys.exit("нет такой записи")
        for role in ("husb", "wife"):
            x = f[role]
            print(f"{role}: " + (f"GM#{x} {db.person(x)['name']}" if x else "—"))
        for c in f["children"]:
            print(f"  ребёнок GM#{c} {db.person(c)['name']}")
    elif cmd == "place":
        r = db.raw("BKLOCATE", int(args[0]))
        print(repr(r.decode(ENC, "replace")) if r else "нет такой записи")
    elif cmd == "find":
        q = " ".join(args).lower()
        for n in range(1, db.count("BKPERSON") + 1):
            p = db.person(n)
            if q in p["name"].lower():
                print(f"GM#{n}\t{p['name']}")
    elif cmd == "index":
        print(db.build_index())
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
