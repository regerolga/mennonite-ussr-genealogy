---
name: mennonite-ussr-genealogy
description: "Genealogy of Mennonites and Russian Germans with a path into the USSR (Prussia, Volga region, Central Asia, Siberia): which archives to ask and in what order, local GRanDMA database, DNA matches under endogamy, MyHeritage Record Matches, case registers, GEDCOM. Use when the user researches such a family, asks 'where do I look for my ancestors', 'which archives should I write to', 'make a list of archives', mentions a GM number, GRanDMA, Mennonite or Russian-German ancestors, deportation or special settlement. Extends ex-ussr-kinship-research, which alone covers other ex-USSR families."
---

# Genealogy of Mennonites and Russian Germans (USSR)

This extends the public skill **ex-ussr-kinship-research** (Denis Shiryaev, MIT). The method, the evidence rules, the case registers and the base scripts come from there. Here is what this one adds: a method for building the list of archives for a family, work with a local copy of GRanDMA, more sources on Mennonites and Russian Germans, the specifics of DNA under endogamy, and export of the result to Google Sheets and GEDCOM. The base skill has its own file on this community, `references/mennonites-russian-germans.md`: read it together with section 4.

The skill grew out of a real family research project. All figures and observations below were tested in practice, personal data has been removed.

## 0. Setup at the start of every session

1. Clone the base skill: `git clone https://github.com/DenisSergeevitch/ex-ussr-kinship-research ~/exussr` (if the folder exists, `git pull`). Read `~/exussr/SKILL.md` in full and work by it. From `references/`, the most important files for this topic are `field-lessons.md`, `source-strategy.md` and `evidence-protocol.md`.
2. All non-negotiable rules of the base skill apply: an artifact is not a fact, copies don't count as independent, people who share a surname are not merged, the user handles CAPTCHAs and account logins.
3. Find the user's case folder (ask for the path once). If there is no case, create one with `init_case.py` from the base skill. After that only continue it: read `research-state.md` and don't ask again for what is written there.
4. Don't touch the user's original scans. Put downloaded material into `<case>/artifacts/` and compute a hash for each file (`hash_artifact.py`).
5. If data is missing, ask a clarifying question, but don't stop the search meanwhile.

## 1. Typical starting material and its class

| Artifact | What it gives | Caveats |
|---|---|---|
| Family registers (Familienregister, "Nachkommen von …") compiled by relatives in the 1980s–2000s | Ancestors and descendants over 4–7 generations, often with Prussian roots | Secondary compilation, usually "ohne Gewähr" (no guarantee), sources not named → class C, leads only. OCR confuses umlauts and digits: check every date against the page image |
| MyHeritage / Geni / FamilySearch trees | Leads and Record Matches | Trees are leads. The valuable part is matches with documents (parish registers, censuses, casualty lists) |
| GRanDMA (online or local copy) | Hundreds of thousands of Mennonite persons with a GM# | Class B compilation. Dates can differ from family registers by days or weeks |
| Late-resettler documents (Bescheinigung § 15 BVFG, letters from the BVA) | Nationality and the data on ancestors the decision was based on | Process as an artifact first: they can hold information the family doesn't have |
| Regional Books of Memory for victims of repression | Full name, year and place of birth, family members at the date of arrest | Reference works. The primary source is the investigation file in the successor archive |
| Family memory | Names, links, places | Status `hypothesis` until there is a document. In texts write "according to …"; quote only what was written down word for word |

## 2. Local GRanDMA database (Brother's Keeper 7 format)

GRanDMA (Genealogical Registry and Database of Mennonite Ancestry, grandmaonline.org) is also sold as a downloadable database. A local copy removes the limits of the web interface and lets a script walk ancestors and descendants. The scripts work only with the user's licensed copy. Never upload or pass on the database itself.

Tested on edition **gm2610** (snapshot of 1 October 2026): 1,688,018 persons, 541,049 families, 2,945,649 events, 37,280 places. Offsets may shift in other editions. Check with `python3 scripts/gm.py <folder> person <known GM#>`.

- Files: `BKPERSON.DT7`, `BKMARR.DT7`, `BKEVENT.DT7`, `BKLOCATE.DT7`. Fixed-length records, latin1 encoding. There is no public description of the format, the offsets were found empirically.
- **GM# equals the record number**: `offset = (GM# − 1) × record_length`. Families and places are addressed the same way.
- Record lengths: BKPERSON 741, BKMARR 808, BKEVENT 164, BKLOCATE 434.
- Offsets:
  - BKPERSON: `[18:128]` full name, `[158:168]` surname, `[168:178]` given name, `[470:478]` id of the parents' family (FAMC).
  - BKMARR: `[8:16]` husband, `[19:27]` wife; children are the integers from `split()` over `[30:630]` (parsing by fixed slots doesn't work).
  - BKEVENT: `[10:18]` person, `[21:24]` type (1 = birth, 13 = death), `[26:38]` date, `[66:74]` place id.
  - BKLOCATE: the offset of the place name isn't established; `gm.py place <id>` prints the raw record so you can find it in your edition.
- Ready scripts: `scripts/gm.py` (reads records, event index) and `scripts/anc.py` (walks direct ancestors into a TSV). Described in the README.
- The evidence rule stays the same: GRanDMA gives names, dates and edges to verify, not proof. Record the GM# in the person's `notes` column.

Useful moves:
- Find a person who is in the database but **not linked to parents**, or whose family has no children recorded. If a family register closes that gap, it is a candidate for a correction sent to GRanDMA (with a description of the source and its class).
- List the dead ends (ancestors without FAMC) and run them through the database in a separate pass. They often turn up under a spelling variant (Regehr/Regier/Reger, Dück/Dueck/Dyck, Klassen/Klaassen).

## 3. DNA under Mennonite endogamy

- A match suggests a branch and people to look for in documents. It doesn't prove kinship (rule of the base skill).
- Endogamy inflates shared centimorgans: the real relationship on a Mennonite line is usually one or two steps more distant than the platform estimates. For comparison: grandparent ≈ 1,750 cM, grandparent's brother ≈ 850 cM, second cousin ≈ 200–300 cM.
- **Calibrate on known relatives.** If a relative of a known degree, confirmed by documents, gives X cM, matches at the same level are more likely of the same degree. This is more reliable than the platforms' tables.
- **The shared-matches method doesn't work for Mennonites.** In a real case, 74 of 1,171 Mennonite matches descended from one progenitor of the late 17th century, and hundreds of kits matched relatives on different lines at the same time. A shared match separates nothing.
- The working tool is **comparing segments by chromosome coordinates**: if the segments shared with match A lie where those shared with a confirmed relative on line X lie, it is line X. You need a chromosome browser (GEDmatch is free; MyHeritage and FTDNA by subscription).
- **The strongest step is a test of the user's parent** (or another close relative on one side): it splits matches into maternal and paternal. Suggest it until it's done.
- Upload raw data to a new service only after the user's explicit yes, for each service separately.

## 4. Sources (in addition to `seed-sources.md` of the base skill)

**"Where do I look?", "which archives do I write to?"** Build a list for this family with [references/archive-source-list.md](references/archive-source-list.md): question → record → office that created it → who holds it today → official check → order of requests. The catalogue below is raw material for that list, not the answer.

First read the catalogue of the base skill (Open List, OBD Memorial, Pamyat Naroda, FamilySearch, AHSGR, Wolgadeutsche, Yandex archive search). Below is what it doesn't have. Check access and procedure when you use a source and record it in `search-log.csv`.

**Mennonites**
- GRanDMA, grandmaonline.org: see section 2. Paid access, the user pays.
- Mennonite Genealogy Resources, mgr.mennonitegenealogy.com, sections `/russia/` and `/prussia/` (Glenn Penner): translations of revision lists, immigration lists, Prussian censuses of 1772/1776, volost registers, lists of first settlers (including the Aulie-Ata settlements).
- Mennonite Historical Society of Alberta (mennonitehistory.org): index of data by locality: Molochna, Am Trakt, Prussia.
- GAMEO: articles on settlements (Aulie-Ata Mennonite Settlement, Am Trakt, Köppental and others): history and changes of names.
- Mennonite DNA Project (Tim Janzen): a project with a database of Mennonite kits; also accepts documentary material for comparison.
- West Prussia: church books on MyHeritage and FamilySearch, censuses of 1772/1776. The villages of Kreis Stuhm (Tragheimerweide, Rudnerweide, Montauerweide) belong to the Schönsee/Montau congregation; check call numbers against the catalogue.
- Samara Kirchenbücher 1869–1917 (MyHeritage): Am Trakt (Köppental, Lysanderhöhe, Hansau, Medemtal) and Alexandertal.
- Context: the Mennonite Great Trek to Turkestan, 1880–1882 (Claas Epp's group). Births in Tashkent in the early 1880s fit this chronology. That is a check, not a fact.

**Russian Germans in the 20th century (deportations, labour army, special settlement)**
- **Warning for users in Russia:** in April 2026 the Russian Supreme Court designated Memorial "extremist", and taking part in its activities can be prosecuted there. Before you suggest its databases, donations, contact or reposts to somebody who lives in or travels to Russia, say so and let them decide. State archives and regional Books of Memory are the alternative.
- Open List and Memorial: search all variants of the surname (Cyrillic and Latin, with and without the soft sign).
- DRK-Suchdienst has two offices. Hamburg holds the files on emigration and admission of Russian Germans (applicant indexes, correspondence, family details). Munich handles people missing since the Second World War. Address the request to the right one, contacts at drk-suchdienst.de.
- Bundesverwaltungsamt: a copy of one's own late-resettler file (Art. 15 GDPR). Check the procedure at bva.bund.de before applying.
- If several men of a family died on the same date in 1937–1938, check the repression databases (Open List, Memorial, the Book of Memory of Kazakhstan). Conclude repression only from a document.

**Central Asia**
- Changes of jurisdiction: Aulie-Ata → Mirzoyan (1936) → Dzhambul (1938) → Zhambyl (1993) → Taraz (1997); Talas valley (Kyrgyzstan, including Leninpol); Isfara district (Tajikistan); Tashkent (Uzbek SSR). Identify successor archives and their digitisation as you go, and expect little online access.
- Civil registry records younger than 75–100 years are closed: they are obtained by request with proof of kinship, not by search.

**Siberia and the Far East (example of a region)**
- Regional Books of Memory (for example Eastern Transbaikal, zabarchives.ru/memory): use the site's own search.
- The regional state archive (for Transbaikal, the State Archive of Zabaykalsky Krai, gku-gazk.ru): parish registers, revision lists, investigation files through the rehabilitation archive. First establish the parish of the village and the successor of the district.
- Hypotheses about social estate (Cossacks, for example) are checked by place and period. Until there is a document, they stay hypotheses.

## 5. MyHeritage: going through Record Matches

1. Work in the user's browser in a new tab: Discoveries → Matches by source → filter **Record Matches**.
2. Order: Westpreussen Kirchenbücher → Samara Kirchenbücher → Germany Births/Marriages → losses of the Soviet Union (Verluste der Sowjetunion) → cemetery indexes. Trees (Geni, Filae, FS Tree, GenealogieOnline) come last and only as leads.
3. Record each match in `artifact-register` (collection, URL of the record, text as written). If there is an image of the original, it takes priority.
4. **Don't confirm or reject** matches without the user's explicit yes: it changes their tree.

## 6. Result: Google Sheets and GEDCOM

- **Google Sheets**: one spreadsheet, "Genealogy case", with a tab per register (persons, artifacts, claims, relationships, search-log, research-state). The CSV files in the case folder are the source of truth, the spreadsheet is a mirror. Don't translate statuses and ids.
- **Extra columns in `person-register.csv`** (allowed by the base skill's audit): `sex` (M/F/U), `birth_date`, `birth_place`, `death_date`, `death_place`. Dates in GEDCOM format (`24 MAY 1905`, `ABT 1923`), places in the historical form at the date of the event.
- **Link types** in `relationship-register.csv`: `parent-of` (A = parent, B = child) and `spouse-of`, as in the base skill; older cases with `parent-child` and `spouse` still export. Grandparent–grandchild only as a chain of edges.
- **GEDCOM**: `scripts/to_gedcom.py`. By default the file takes links with a status from `single-source` up, hypotheses stay out; `--min-status hypothesis` is for working previews only. Write `preferred_label` as "Surname Given-name Patronymic": the script takes the first word as the surname. People who may be alive (no death date, `living_status` not `deceased`, not born more than 110 years ago) go out as "Living" without dates, places or sources. Fill in `living_status` for ancestors with unknown dates. `--include-living` is only for a file that stays with the user.
- Ask the user before importing into MyHeritage/FamilySearch: an import changes their tree.

## 7. Requests and correspondence

- Draft an archive request or a letter to a match only when the user is about to send it. Until then the candidate is a row in the archive source list (section 4).
- The user sends it. Before that, check the archive's procedure (address, fee, required documents).
- Requests about relatives need proof of kinship along the whole chain (birth certificates). Ask once which ones are at hand.
- Replies from matches arrive both by email and in the platforms' internal mail: check both.

## 8. Paid resources

Paid access (MyHeritage, Ancestry, GRanDMA, archive requests) isn't a blocker: suggest it when it gives an original or closes a specific edge. The user orders and pays. Before that, name the price and what exactly it will give.

## 9. Privacy

- Record living people minimally: name, link, year of birth. No addresses or contacts, and look for nothing beyond the tree.
- Don't upload the user's DNA data and documents to third-party services without explicit permission.
- Describe repression, deportation and births outside marriage neutrally and with a reference to the source.

## 10. Technical traps (tested in practice)

- **Passing files to the browser.** `file_upload` in Claude in Chrome accepts neither Mac paths nor paths of the cloud container; base64/hex from `javascript_tool` is cut by a filter, which should not be worked around. The working route is the device shell (`device_stage_files` / `device_commit_files`), otherwise ask the user to attach the file to the chat.
- **`read_network_requests`** ignores `pattern` and on heavy pages (FamilyTreeDNA) dumps all requests in a row. Don't use it there.
- **GEDmatch forms**: fill them only with `form_input` by element ref. A click that misses by coordinates triggers a JS alert that freezes the tab and has to be closed by hand.
- **Gmail MCP** cuts RAW output at 100,000 characters: a large attachment can't be fetched that way, process it in the browser.
- **MyHeritage**: the pages `/plans` and `/subscription-plans` don't exist, look for prices from the account interface.
- The cloud container is ephemeral: keep the GRanDMA copy and the indexes on the user's computer and pull them into the container for the session.
- Charts and maps: put labels into a numbered legend ("1: Vistula Delta") instead of attaching them to points.
