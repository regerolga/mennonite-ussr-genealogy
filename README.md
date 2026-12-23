# mennonite-ussr-genealogy

A Claude skill for genealogical research on Mennonite and Russian-German families whose path led from West Prussia through Molochna, the Volga region and Am Trakt to Central Asia, Siberia and on across the USSR.

It extends the skill [ex-ussr-kinship-research](https://github.com/DenisSergeevitch/ex-ussr-kinship-research) by Denis Shiryaev (MIT), which provides the method, the evidence rules and the case registers. This repo adds:

- a method for working out which archives to ask for your family, and in what order;
- reading a local copy of the GRanDMA database (Brother's Keeper 7 format, field offsets found by hand);
- working with DNA matches under Mennonite endogamy;
- a source catalogue: Mennonites, Russian Germans in the 20th century, Central Asia, regional archives;
- an order for going through Record Matches on MyHeritage;
- export to Google Sheets and GEDCOM;
- the technical traps I walked into myself.

The skill grew out of my own research. Personal data has been removed.

## Contents

```
mennonite-ussr-genealogy/
├── SKILL.md              instructions for Claude
├── README.md             this file
├── references/
│   └── archive-source-list.md   how to build the list of archives
├── assets/
│   └── archive-source-list.csv  empty list to fill in
└── scripts/
    ├── gm.py             reads GRanDMA records, search, event index
    ├── anc.py            walks direct ancestors → TSV
    ├── check_source_list.py  checks the filled-in list
    └── to_gedcom.py      case registers (CSV) → GEDCOM 5.5.1
```

## Installation

**claude.ai / Claude app:** Settings → Capabilities → Skills → upload the whole ZIP archive.

**Claude Code:** unpack into `~/.claude/skills/` (personal skills) or into the project's `.claude/skills/`.

You don't need to install the base skill separately: Claude clones it from GitHub at the start of a session. For that, Claude needs access to the network or to your computer.

## Requirements

- Python 3.8+, no third-party libraries.
- For GRanDMA: your own licensed copy of the database (sold at grandmaonline.org). The database itself is not included and may not be passed on.
- For DNA: raw test data or access to your own accounts on the platforms.

## Which archives to write to

Ask Claude "which archives should I write to for my family?". The skill starts with your open questions, works out which office created the record and who holds it today, checks the archive's official site and puts the requests in order. The list is a CSV in your case folder:

```bash
python3 scripts/check_source_list.py /path/to/case/archive-source-list.csv
```

There is no ready-made address book here on purpose: addresses and rules change, and a list copied from somebody else's family sends you to the wrong region.

## GRanDMA scripts

Tested on edition **gm2610** (October 2026). Offsets may shift in another edition, so start with a person you know:

```bash
python3 scripts/gm.py /path/to/db person <GM#>     # person, parents, events
python3 scripts/gm.py /path/to/db index            # event index, once (~0.5 GB pass)
python3 scripts/gm.py /path/to/db find "Regehr Johann"
python3 scripts/gm.py /path/to/db family <id>
python3 scripts/anc.py /path/to/db <your GM#> --max-gen 15 --out ancestors.tsv
```

`anc.py` marks dead ends (the ancestor has no parents in the database) and repeats: under endogamy the same person appears in the tree under several Ahnentafel numbers.

Not decoded yet: the offset of the place name in `BKLOCATE.DT7` (`gm.py place <id>` prints the raw record) and event codes other than birth (1) and death (13). If you find them, please open an issue in this repository.

## GEDCOM

```bash
python3 scripts/to_gedcom.py --case-dir /path/to/case
python3 scripts/to_gedcom.py --case-dir /path/to/case --min-status hypothesis --out draft.ged
```

By default, hypotheses don't go into the file, and people who may be alive appear as "Living" without dates or places (`--include-living` switches that off). Think twice before importing into MyHeritage or FamilySearch: an import changes the tree.

## Limits

- GRanDMA, family registers and other people's trees are compilations. The skill treats them as leads, not as proof.
- A DNA match shows where to look for documents. It doesn't prove kinship.
- Archive addresses and request procedures change. Check them before you send anything.

## License

MIT, see [LICENSE](LICENSE).
