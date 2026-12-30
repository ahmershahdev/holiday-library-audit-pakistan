# Pakistan Public Holidays 2007–2026: Official Notices and Three Open-Source Holiday Libraries

**Author:** Syed Ahmer Shah, Independent Researcher (ORCID 0009-0003-8008-8400), hey@ahmershah.dev
**Version:** 2.0 (2026-12-15). Version 1.0 (doi:10.5281/zenodo.25132998) held the Python `holidays` audit (RQ1–RQ2)
only; version 2.0 adds the cross-library study (RQ3–RQ4), the author's human check and the library registry search.
RQ3 and RQ4 were added after the Python audit results were seen.
All versions: https://doi.org/10.5281/zenodo.25132997
**Licence:** Original data and documentation are CC BY 4.0 and original analysis code is MIT. The date-holidays data
extract and applicable adaptations are CC BY-SA 4.0. See [data rights](DATA_RIGHTS.md) and [upstream credits](THIRD_PARTY_NOTICES.md) for terms
and attribution.
**Government notices:** The deposit provides factual transcriptions, source links, archive links where available, and
SHA-256 hashes. Government notice documents and verbatim notice bodies are excluded. Of the
266 notice records, 263 have a
Wayback Machine link, including all 194 eligible
records. Each hash is the SHA-256 of the retrieved source bytes, using the archived original (`id_` capture) when one
is available.

**Linked paper:** "When the Moon Decides the Holiday: An Empirical Study of Holiday Data in Open-Source Libraries" by
Syed Ahmer Shah. The manuscript has been submitted for peer review. The DOI above identifies the dataset.

## Research questions

- RQ1. How often do the tested Python releases disagree with the Pakistani notice reference on eligible
  holiday-years, and how does agreement vary by holiday type?
- RQ2. How long do disagreements with the final Pakistani reference date sets persist in the tested Python releases?
- RQ3. How do selected releases of three libraries, written in Python, JavaScript and Java (`holidays`,
  `date-holidays` 4.0.1 and Jollyday 2.25.0), compare on the same eligible Pakistani holiday-years?
- RQ4. How much do libraries agree across South Asia? There is no official reference outside Pakistan, so RQ4 measures
  agreement between libraries, not accuracy.

(Wording of the paper's draft at the time of this version.)

## What is in it

### Pakistan reference and the Python `holidays` audit (RQ1–RQ2, analytical results unchanged from version 1.0)

| File | Rows | What it holds |
|---|---|---|
| `results/notice_dates.csv` | 266 | Notice records, including excluded and superseded records: holiday, declared dates, issuer, notice number, issue and public dates, evidence class, confirming federal notice, source and archive URLs, SHA-256, whether the library cites the notice, short notes |
| `results/notice_files.csv` | 62 | Library-cited links: original URL, archive URL of the original bytes, SHA-256 of the originally saved file, of a later fetch and of the original source bytes (see Quality checks) |
| `results/independent_notices.csv` | 262 | Every State Bank holiday circular 2007-2026 found by searching the State Bank's own circular list: number, date, title, live and archive URLs, SHA-256 (no notice text) |
| `results/class_b_confirmations.csv` | 47 | Class B confirmation search records: the federal notices searched for to confirm class B circulars, with the outcome |
| `results/library/releases.csv` | 94 | 94 stable releases supporting Pakistan, v0.19–v0.110: first upload time, wheel and SHA-256, Python and dependency versions |
| `results/library/library_holidays.csv` | 28,162 | Each release's Pakistan holidays for 2007-2026 (default national calendar) |
| `results/label_map.csv` | 29 | Mapping from `holidays` labels to the notice holiday names |
| `results/comparison/` | | Results of the frozen comparison: per release and holiday-year, accuracy tables, time-to-fix episodes |
| `results/recheck_*.csv` | | Blinded second entry of the dated records (a seeded 20% sample first, then the rest), agreement and adjudication; and the author's human check (below). Records are joined on `doc_id` and `record` |
| `results/extra/`, `results/sensitivity/`, `paper/figures/` | | Additional tables, sensitivity analyses S1-S3 and the paper's figures |
| `results/APPROVED` | | SHA-256 of the approved notice table and label mapping; `reproduce.py` refuses to compare other inputs |

### Cross-library study (RQ3–RQ4, new in version 2.0)

| File | Rows | What it holds |
|---|---|---|
| `results/crosslib/library_pyholidays.csv` | 3,206 | `holidays` v0.110 national calendars for PK, IN, BD, LK, NP, BT, MV and AF (eight countries), 2007-2026 |
| `results/crosslib/library_dateholidays.csv` | 1,409 | `date-holidays` 4.0.1 national calendars for PK, IN, BD and LK (the countries it covers), 2007-2026, with each holiday's type |
| `results/crosslib/library_jollyday.csv` | 1,226 | Jollyday 2.25.0 national calendars for PK, IN, BD, MV and AF (the countries it covers), 2007-2026, with each holiday's type |
| `results/crosslib/dateholidays_stderr.txt`, `jollyday_stderr.txt` | | Extraction logs (for `date-holidays`, three 25-hour durations were rounded to one day and logged) |
| `results/label_map_crosslib.csv` | 22 | Mapping from `date-holidays` and Jollyday Pakistan labels to the notice holiday names (RQ3) |
| `results/crosslib/codex/labels_codex.csv` | 22 | Second, independent coding of the same Pakistan labels (22 of 22 agree) |
| `results/crosslib/label_map_southasia.csv` | 243 | Final South Asia label map: which labels in the three libraries name the same holiday (RQ4) |
| `results/crosslib/codex/label_map_southasia_codex_before_adjudication.csv`, `results/crosslib/label_map_southasia_claude.csv` | | The two independent South Asia codings before adjudication (234 of 243 labels grouped alike) |
| `results/crosslib/owner_label_check.csv` | 4 | The author's review of the adjudicated South Asia labels, with the evidence from each library's own rule files |
| `results/crosslib/pk/` | | RQ3: the frozen comparison run on `date-holidays` and Jollyday (inputs, per holiday-year pairs, accuracy, episodes, unresolved labels) |
| `results/crosslib/agreement/` | | RQ4: pairwise agreement per country and year, summaries, scope-versus-date breakdown; see its `README.md` |
| `results/crosslib/sensitivity/` | | Sensitivity of RQ3–RQ4 to the extraction and matching choices; see its `README.md` |
| `results/crosslib/library_search/` | | Registry search for other holiday libraries: queries, saved third-party registry responses (Maven Central), ranked and screened candidates, the search script; see its `README.md` |

### Code and documentation

| File | What it holds |
|---|---|
| `reproduce.py` | Rebuilds the analyses from saved inputs (see below) |
| `scripts/` | RQ1–RQ2 code, `make_numbers.py` (every number in the paper), `score_human.py` (scores the human check) |
| `scripts/crosslib/` | RQ3–RQ4 code: extraction for the three libraries (`dateholidays/`, `jollyday/`, `extract_pyholidays.py`), `pk_accuracy.py`, `agreement.py`, `scope_vs_date.py`, `sensitivity.py` |
| `paper/numbers.tex` | Every number in the paper as a LaTeX macro, written by `scripts/make_numbers.py` |
| `protocol.md` | Comparison rules, frozen 2026-12-12 before any comparison (public copy; see its first line) |
| `amendments.md` | Every change made after the freeze, with its date and whether results had been seen. RQ3–RQ4 were added after the Pakistan results were seen |
| [`DATA_RIGHTS.md`](DATA_RIGHTS.md), [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) | Licences of this deposit and upstream licences, credits and the files that carry upstream material |
| `CITATION.cff` | How to cite this version |

## How to rerun

Python 3.14 (the paper used 3.14.6) and the packages in `requirements.txt`, from the package root:

```
python -m pip install -r requirements.txt
python reproduce.py
python reproduce.py --crosslib
```

`python reproduce.py` rebuilds the frozen Python audit, its figures and sensitivity outputs, and the manuscript numbers
from saved inputs. `python reproduce.py --crosslib` rebuilds the RQ3–RQ4 comparisons and manuscript numbers. It uses
the saved cross-library sensitivity table unless the additional environments are installed. Both start from the saved
notices, registry results, codings, human scores and calendar extracts.
`python scripts/score_human.py results/human_check_form_owner.csv` rescores the human check.
`python reproduce.py --from-scratch` also re-extracts all 94 `holidays` releases (needs `uv` and network,
about an hour; Windows only for now, because `scripts/extract_releases.py` assumes the `Scripts/python.exe` layout of
Windows virtual environments).

To redo the extractions (all commands from the package root):

- `date-holidays`: Node 22.19.0. `npm ci --prefix scripts/crosslib/dateholidays` installs `date-holidays` 4.0.1 and
  `temporal-polyfill` 1.0.9 as pinned in `package-lock.json`; then
  `node scripts/crosslib/dateholidays/extract.js > results/crosslib/library_dateholidays.csv 2> results/crosslib/dateholidays_stderr.txt`.
  `extract_interval.js` (used by `sensitivity.py`) sets the Node process time zone to `Asia/Karachi` itself.
- Jollyday: OpenJDK 17.0.20.1 and Maven 3.9.9. `mvn -q -f scripts/crosslib/jollyday/pom.xml compile exec:java` runs
  `Extract.java` against Jollyday 2.25.0 (pinned in `pom.xml`) and writes the CSV to standard output; save it as UTF-8
  to `results/crosslib/library_jollyday.csv`.
- `holidays`: run `scripts/crosslib/extract_pyholidays.py` with the Python of an environment that has `holidays` 0.110
  installed, for example on Windows
  `data/envs/v0.110/Scripts/python.exe scripts/crosslib/extract_pyholidays.py > results/crosslib/library_pyholidays.csv`
  in a shell with UTF-8 redirection (`data/envs/v0.110/` is created by `--from-scratch`).

The `sensitivity.py` step of `--crosslib` reruns `date-holidays` and the archived `holidays` v0.105; when those are not
installed it is skipped and the saved `results/crosslib/sensitivity/sensitivity.csv` is used. All extractions query
national calendars without subdivisions. The extractors keep 2007–2026. The date-holidays extractor also queries 2006
to retain holidays that spill into January 2007. Library output can change between releases; the saved extracts are
the ones analysed.

## How the notices were collected

1. Official links cited in the library's Pakistan source file (State Bank circulars, Cabinet Division notices).
2. An independent search of every State Bank of Pakistan circular letter published 2007-2026, through the State Bank's
   circular search, keeping the "Bank and Public Holidays" category.

State Bank circulars count as evidence of a national public holiday only under the class rule in `protocol.md`: class A
(the circular says the Government of Pakistan or the Election Commission declared it) counts alone; class B counts only
with a confirming federal notice; class C (bank-only closures) is excluded.

## Quality checks

- Hashes. For the 62 library-cited links, `results/notice_files.csv` records the SHA-256
  of the originally saved file, of a later fetch and of the original source bytes. The first two match for
  6 files and differ for 56
  (old Wayback wrapper pages change between downloads), so the original-bytes hash is the one used.
- Two entries of the notice dates. The first entry was made by Claude Code under the author's direction. Codex
  re-entered all 208 records in the re-entry frame, which excludes bank-only closures. The seed 20261212
  selected the first 42 records (20% rounded up). The second pass covered 166. Date sets
  agreed on all records in both passes (42 of 42 and 166 of
  166). Codex worked from copies of the documents and an empty form. Disagreements and
  their resolution are in `results/recheck_adjudication.csv`.
- Human check. The author re-entered a seeded random sample of 25 records (seed 20261213) from
  the documents alone, without opening the results. Declared dates and issue dates agreed in 25 of
  25. Base classes agreed in 25 of 25 after recoding B_confirmed to B
  and cabinet to F. Raw class codes matched in 21 of
  25; the `class_agree` column of `results/recheck_scores_human.csv` is this raw comparison. Scope was
  outside the check (`results/human_check_form_owner.csv`, `results/recheck_key_human.csv`,
  `results/recheck_scores_human.csv`). The checker is the author, who knew the study and its results; the scoring
  script was written before the form was filled.
- Label maps. The Pakistan labels of the two added libraries were coded twice (22 of 22
  agree). The 243 South Asia labels were coded twice; 234 were grouped alike before
  adjudication; the author reviewed the adjudicated labels (`results/crosslib/owner_label_check.csv`).
- Registry search. The search targeted 8 registries with three queries each. It retrieved
  21 of 24 queries, with up to 20 ranked hits per query. All three PyPI searches
  were unavailable. Among the screened results and supplementary leads, 2 packages other than
  Python holidays had verified independent movable Pakistan dates throughout 2007–2026: `date-holidays` and Jollyday,
  the two studied (`results/crosslib/library_search/`).

## Use of AI tools

The first entry of the notice dates was made by Claude Code and the blinded second entry by Codex (OpenAI). Claude
Code and Codex also assisted with searching and screening sources and packages, mapping calendar labels, and writing
the analysis and reproduction scripts. The author made the research decisions, checked the sample described above and
reviewed the adjudicated labels.

## Known gaps

- Federal notice pages (Cabinet Division, Ministry of Interior) were searched only to confirm class B circulars, not
  independently for every year.
- Some holiday-years have no eligible evidence and are marked `unknown`; they are excluded from every denominator.
- The 94 release extracts used Python 3.12.14.
- RQ3 compares one release each of `date-holidays` and Jollyday (the latest on 2026-12-14), not their release history;
  for Python `holidays` it uses the two snapshots v0.105 and v0.110.
- RQ4 has no official reference outside Pakistan. Nepal and Bhutan had only one library yielding rows and remain
  outside the pairwise analysis.
- The human check covers 25 records and was done by the author, not by an independent person.

## Conflict of interest

The author contributes to the Python `holidays` library, including pull requests #3903, #3913 and #3929, which changed
Pakistan's holiday data and first appear in release v0.107, and wrote Daftar and HolidayOps, tools for collecting and
using holiday notices. The primary analysis uses releases v0.19–v0.105, which predate these contributions.

## How to cite

Syed Ahmer Shah (2026). Pakistan Public Holidays 2007–2026: Official Notices and Three Open-Source Holiday Libraries (Version 2.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25199036
