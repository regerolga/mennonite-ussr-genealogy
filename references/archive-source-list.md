# Building the list of archives for a family

Use when the user asks where to look, which archives to write to, or what to request next. The result is a working list: which record could answer which question, who holds it today, how to get it and in what order. It is built from the family's own facts. Don't hand over a general directory of archives.

Work through the steps in order. A wrong place or period in step 1 sends every later step to the wrong archive.

## 1. Write down the questions

Take the gaps from `research-state.md`. One line per gap: person, what is unknown, event, date range, place as it was called then, denomination or estate if known.

Bad: "find everything about the grandfather". Good: "parents of Johann, born 1885–1890, Mennonite, Am Trakt settlement".

If place, period or community is missing, look in the family's papers first. Then ask the user once, for all the gaps together. Don't guess a place in order to fill the list.

## 2. Event → record → who created it

An archive arranges files by the office that created them, not by surname. So name the office first.

| Question | Records that could answer it | Created by |
|---|---|---|
| Birth, marriage, death before civil registration | Church book, its duplicate, family register of the congregation | Parish or congregation; consistory or other church authority for the duplicate |
| Same, after civil registration began | Act entry, second copy of the act | Local registry office; regional registry archive |
| Who lived in the household | Revision list, census, family list, household register of the village council | Treasury chamber, volost, village council |
| Move to a new colony | Settler lists, land and passport files | Colonist administration, governor's office, volost |
| Arrest, execution, camp | Investigation file, prisoner card, rehabilitation file | Security service, interior ministry, prosecutor |
| Deportation, special settlement, labour army | Special settler's file, registration card, mobilisation list | Interior ministry bodies of the region of settlement, employer |
| Army service, missing in war | Draft register, casualty report, hospital record | Military commissariat, military archive |
| Work and study | Personnel file, orders, student file | Employer, school, or their successor |
| Resettlement to Germany | Admission file, application, tracing service card | Federal and state offices, tracing service |

## 3. Place → jurisdiction then → successor today

Write the full chain for the date of the event: village, volost or district, uyezd, province, state. Then write who inherited the territory. Borders moved, so one village can have records in two countries, and the regional centre of today may not be the one of 1900. Section 4 of SKILL.md has the Central Asian chains; `ex-ussr-locale-guide.md` of the base skill covers name changes.

## 4. Find every custodian, not just the first

One event often left several traces. For each record type check:

- the original and the duplicate, which were usually kept by different offices;
- the state archive and the archive of the agency (registry office, security service, interior ministry, army). Younger and restricted files often stay with the agency;
- the region of origin **and** the region of exile. The file usually followed the place where the person was registered or arrested;
- microfilms, scans and published indexes. A copy at home saves a request;
- files opened later about the same family: rehabilitation, pension, emigration, admission to Germany.

Where to look, in this order:

1. The base skill's catalogue: `python3 scripts/find_sources.py '<region or archive>'`, then the full row with `--full`.
2. The national directory or archive agency of the country. Starting points from that catalogue: Russia guides.rusarchives.ru, Ukraine archives.gov.ua, Belarus sodd.by, Kazakhstan cga.kz, Kyrgyzstan archive.kg, Tajikistan archive.tj, Uzbekistan portal.archive.uz, Poland szukajwarchiwach.gov.pl, Germany bundesarchiv.de.
3. The archive's own guide or fonds list: does a fonds of that office exist, for those years?
4. If nothing turns up, ask the regional archive one question: who holds the records of office X for years Y?

## 5. Check each entry on the official site

Record what the page says and the date you read it:

- the fonds or series and the years it covers;
- how a request is accepted: form, portal, email, post, in person. Some archives don't process a free-form email and want their own form;
- proof of kinship, copy of an ID, power of attorney;
- fee, how it can be paid from the user's country, and what is sent: a scan, a paper copy, a certificate, and whether it is sent abroad;
- closure periods, and who may see a restricted file.

Never derive an email address from a pattern, and never take one from a forum without checking the official site. If the site can't be opened, the entry stays a `lead`.

| Status | Meaning |
|---|---|
| `lead` | Plausible, custody not checked |
| `confirmed` | The official source shows this archive holds this kind of record for the place and years. It doesn't mean the person is in it |
| `requested` | Sent, with date and reference number |
| `answered` | Found, not found or redirected; the details are in `search-log.csv` |
| `closed` | Lost, not transferred, or no access for this user |

## 6. Put them in order

1. Does the record name both sides of the missing link? A birth entry with the parents comes before a list of household heads.
2. Is it online or already in the family's hands? That goes first.
3. Does another request depend on it? A birth certificate that proves kinship comes before the file that requires it.
4. How long does it take? Start slow requests early, next to the quick checks.
5. Cost and risk come last. State them so that the user can decide.

Mark priority `1` (do now), `2` (next) or `3` (only if 1 and 2 fail). Keep priority 1 to about five entries. Otherwise nobody works through the list.

## 7. Hand over the list

Copy `assets/archive-source-list.csv` into the case folder and fill one row per combination of question and custodian. Check it with:

```bash
python3 scripts/check_source_list.py <case>/archive-source-list.csv
```

In the reply give the user:

- the priority 1 entries: archive, what to ask for, which question it answers, what to attach, how to send it, fee;
- what is still a `lead` and how it will be checked;
- which questions have no custodian yet;
- which documents the user has to find first.

Don't draft the letters at this point. A letter is written when the user is ready to send it.

## 8. Keep it alive

- After every reply update the row on the same day. A redirect ("not held here, ask X") becomes a new row, and the old one gets `answered`.
- "Not found" counts only for the fonds, years and spellings that were searched. Write them down.
- Contacts and rules go stale: reread the official page if `checked_on` is older than six months.
- A new fact about place, date or denomination sends you back to step 1 for that person.

## 9. Safety

- The list contains questions and archives. Documents, ID numbers and contacts of living people stay out of it.
- Think about who sends the request and from where. A request to a security service or ministry discloses the applicant and the relatives named in it. Say so and let the user decide.
- Memorial: see the warning in section 4 of SKILL.md before suggesting its databases to somebody in Russia.
