# Pakistan Public Holidays 2007–2026: Official Notices and the Python `holidays` Library

**Author:** Syed Ahmer Shah, Independent Researcher (ORCID 0009-0003-8008-8400)
**Version:** 1.0 (2026-12-12)
**Licence:** CC BY 4.0 for the tables and documentation; MIT for the code in `scripts/`. Government notices are not
redistributed: the tables give each notice's link, its Wayback Machine capture where one exists (263 of 266 records, all 194 eligible ones) and the SHA-256 of the archived bytes, so
anyone can retrieve and verify the same document.

## What is in it

| File | Rows | What it holds |
|---|---|---|
| `results/notice_dates.csv` | 266 | One row per holiday declared in an official notice: holiday, declared dates, issuer, notice number, issue and public dates, evidence class, confirming federal notice, source and archive URLs, SHA-256, whether the library cites the notice |
| `results/notice_files.csv` | 62 | Library-cited links: original URL, archive URL of the original bytes, SHA-256 |
| `results/independent_notices.csv` | 262 | Every State Bank holiday circular 2007-2026 found by searching the State Bank's own circular list |
| `results/library/releases.csv` | 94 | Every stable `holidays` release v0.19-v0.110: first upload time, wheel and SHA-256, Python and dependency versions |
| `results/library/library_holidays.csv` | 28,162 | Each release's Pakistan holidays for 2007-2026 (default national calendar) |
| `results/label_map.csv` | 29 | Mapping from library holiday names to the notice holiday names |
| `results/comparison/` | | Results of the frozen comparison: per release and holiday-year, accuracy tables, time-to-fix episodes |
| `results/recheck_*.csv` | | Blinded second entry of every dated record (a seeded 20% sample first, then the rest), agreement and adjudication |
| `protocol.md` | | Comparison rules, frozen 2026-12-12 before any comparison (public copy; see its first line) |
| `amendments.md` | | Every change made after the freeze, with its date and whether results had been seen |
| `scripts/`, `reproduce.py` | | All code; `python reproduce.py` rebuilds every table, figure and `paper/numbers.tex` from the stored inputs (`--from-scratch` also re-extracts the library releases; needs network and `uv`) |
| `results/extra/`, `results/sensitivity/`, `paper/figures/` | | Additional tables, sensitivity analyses S1-S3 and the paper's figures |
| `results/APPROVED` | | SHA-256 of the approved notice table and label mapping; `reproduce.py` refuses to compare other inputs |

## How the notices were collected

1. Official links cited in the library's Pakistan source file (State Bank circulars, Cabinet Division notices).
2. An independent search of every State Bank of Pakistan circular letter published 2007-2026, through the State Bank's
   circular search, keeping the "Bank and Public Holidays" category.

State Bank circulars count as evidence of a national public holiday only under the class rule in `protocol.md`: class A
(the circular says the Government of Pakistan or the Election Commission declared it) counts alone; class B counts only
with a confirming federal notice; class C (bank-only closures) is excluded.

## Quality checks

- Every archived file was downloaded again and its SHA-256 recorded (`results/notice_files.csv`).
- The first entry of the notice dates was made by an AI model (Claude Code) under the author's direction. A second,
  blinded entry of all 208 dated records was made by another AI model (OpenAI Codex): a seeded 20% sample
  (42 records; dates agreed in 42) and then the remaining 166 (dates agreed in
  166). Disagreements and their resolution are in `results/recheck_adjudication.csv`. No human
  re-entry has been made; two models can share an error.

## Known gaps

- Federal notice pages (Cabinet Division, Ministry of Interior) were searched only to confirm class B circulars, not
  independently for every year.
- Some holiday-years have no eligible evidence and are marked `unknown`; they are excluded from every denominator.
- Library releases were run on Python 3.12.

## Conflict of interest

The author contributes to the Python `holidays` library and wrote Daftar and HolidayOps, tools for collecting and using
holiday notices.

## How to cite

Shah, Syed Ahmer (2026). Pakistan Public Holidays 2007–2026: Official Notices and the Python holidays Library (Version 1.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25132998
