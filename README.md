<p align="center">
  <img src="assets/icon.png" width="96" height="96" alt="Calendar grid with a crescent moon: the project icon">
</p>

<h1 align="center">Holiday Library Audit: Pakistan</h1>

<p align="center">
  How accurate are open-source holiday libraries? Python <a href="https://github.com/vacanza/holidays"><code>holidays</code></a>
  (94 releases), JavaScript <a href="https://github.com/commenthol/date-holidays"><code>date-holidays</code></a> and Java
  <a href="https://github.com/focus-shift/jollyday">Jollyday</a> checked against official notices for Pakistan, 2007–2026,
  with a comparison across six South Asian countries.
</p>

<p align="center">
  <a href="https://doi.org/10.5281/zenodo.25199036"><img src="https://zenodo.org/badge/DOI/10.5281/zenodo.25199036.svg" alt="DOI 10.5281/zenodo.25199036"></a>
  <a href="https://github.com/ahmershahdev/holiday-library-audit-pakistan/actions/workflows/reproduce.yml"><img src="https://github.com/ahmershahdev/holiday-library-audit-pakistan/actions/workflows/reproduce.yml/badge.svg" alt="Reproduce workflow status"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/code-MIT-1e4fd8" alt="Code licence: MIT"></a>
  <a href="DATA_RIGHTS.md"><img src="https://img.shields.io/badge/data-CC%20BY%204.0%20%7C%20CC%20BY--SA%204.0-4cc22e" alt="Data licences: CC BY 4.0, and CC BY-SA 4.0 for the date-holidays extract"></a>
</p>

<p align="center">
  <a href="https://ahmershah.dev/researches/holiday-library-audit-pakistan">Study overview</a> ·
  <a href="#reproduce">Reproduce</a> ·
  <a href="DATASET.md">Dataset guide</a> ·
  <a href="https://github.com/ahmershahdev/holiday-library-audit-pakistan/wiki">Research wiki</a> ·
  <a href="#citation">Cite the dataset</a>
</p>

A calendar library can predict a holiday before the government confirms it.
What happens if the final notice gives a different date? This study checks
how often Python releases match Pakistan's official dates and how long a
disagreement persists. It also compares three libraries using the same
notices and measures agreement between calendars across South Asia.

[Trace Ashura in 2007](https://github.com/ahmershahdev/holiday-library-audit-pakistan/wiki/Tracing-a-holiday)
from one notice to a comparison where the library got one day right and
missed the other.

**[Zenodo dataset v2.0](https://doi.org/10.5281/zenodo.25199036)** ·
[All versions](https://doi.org/10.5281/zenodo.25132997) ·
[Python-only v1.0](https://doi.org/10.5281/zenodo.25132998)

The manuscript *When the Moon Decides the Holiday: An Empirical Study of
Holiday Data in Open-Source Libraries* has been submitted for peer review.
The data and results match Zenodo v2.0. The repository has a clearer axis
label in Figure 2 and updated documentation.

## Main results

| | Pairs (release × holiday-year) | Exact date-set agreement |
|---|---:|---:|
| Primary window, releases v0.19–v0.105 | 16,465 | **68.9%** |
| &nbsp;&nbsp;Fixed-date holidays | 9,701 | 98.9% |
| &nbsp;&nbsp;Lunar holidays | 6,319 | 27.6% |
| &nbsp;&nbsp;One-off holidays | 445 | 0.0% |
| Follow-up window, releases v0.106–v0.110 | 925 | **93.7%** |

- In the primary window, exact agreement was 58.4% before the final notice
  and 70.2% on or after it.
- Of 62 disagreement episodes in that window, eight ended with a fix.
  The median time for those eight was 151.5 days. The other 54 remained
  open at v0.105.
- Release v0.107 closed 53 of 54 follow-up episodes. Exact matches rose
  from 131 of 185 holiday-years in v0.106 to 184 of 185 in v0.107.

### Three libraries, one reference (RQ3)

Each snapshot uses the same 185 eligible holiday-years. Python `holidays`
v0.105 closes the primary window. Version 0.110 includes the author's fixes.

| Library | Release | All | Fixed-date (109) | Lunar (71) | One-off (5) |
|---|---|---:|---:|---:|---:|
| `holidays` (Python) | v0.105 | 131 (70.8%) | 100.0% | 31.0% | 0.0% |
| `holidays` (Python) | v0.110 | 184 (99.5%) | 100.0% | 98.6% | 100.0% |
| `date-holidays` (JavaScript) | 4.0.1 | 118 (63.8%) | 100.0% | 12.7% | 0.0% |
| Jollyday (Java) | 2.25.0 | 123 (66.5%) | 100.0% | 19.7% | 0.0% |

### Agreement across South Asia (RQ4)

In Pakistan, India, Bangladesh, Sri Lanka, the Maldives, and Afghanistan,
library pairs listed identical dates in 3 of 240 library-pair years. Only
Pakistan has an official reference in this study. The regional comparison
measures agreement between libraries. The [amendments](amendments.md)
record that RQ3 and RQ4 were added after the Python results were known.

The author contributes to `holidays` and wrote Daftar and HolidayOps. The 89
primary releases predate his [Pakistan corrections](results/extra/pr_attribution.csv),
which first appear in v0.107.

## What is in it

| Path | What it holds |
|---|---|
| `results/notice_dates.csv` | 266 notice records (194 eligible): holiday, declared dates, issuer, notice number, dates, evidence class, source URL, Wayback Machine capture where one exists (263 of 266), SHA-256 |
| `results/library/` | The 94 stable releases that support Pakistan (v0.19–v0.110) and each release's Pakistan calendar for 2007–2026 |
| `results/comparison/` | The frozen comparison: every pair, accuracy tables and time-to-fix episodes |
| `results/sensitivity/` | Sensitivity analyses S1–S3 |
| `results/extra/` | Timing, coverage, transitions and pull-request attribution tables |
| `results/recheck_*.csv` | Blinded second entry of every dated record, agreement scores and adjudication |
| `results/human_check_form_owner.csv`, `results/recheck_*_human.csv` | The author's check of a seeded sample of 25 records |
| `results/crosslib/` | RQ3–RQ4: calendars of the three libraries, Pakistan accuracy, South Asia agreement, label maps, sensitivity analyses and the package-registry search |
| `protocol.md`, `amendments.md` | Comparison rules frozen before any comparison, and every later change with its date |
| `paper/figures/`, `paper/numbers.tex` | The paper's figures and every number it prints |
| `DATASET.md` | Full dataset description, collection method and known gaps |

The repository includes factual records and source links. It excludes the
government documents themselves. Archive links are available for 263 of 266
records, including all 194 eligible records. The SHA-256 values refer to
the retrieved source bytes.

## Reproduce

Use Python 3.12 or later in a virtual environment. From the repository root,
run both commands after installing the dependencies.

```bash
python -m pip install -r requirements.txt
python reproduce.py
python reproduce.py --crosslib
```

The first run checks the approved notice and label hashes, then rebuilds the
Python audit, figures, and manuscript numbers. The second recomputes the
cross-library comparisons from saved calendars. It uses the archived
cross-library sensitivity table unless the Node dependencies and the
`holidays` v0.105 environment are available.

The [workflow](.github/workflows/reproduce.yml) checks the tracked tables
and numbers and regenerates both figures. See the
[reproduction guide](https://github.com/ahmershahdev/holiday-library-audit-pakistan/wiki/Reproduction)
for output checks and troubleshooting. The
[dataset guide](DATASET.md#how-to-rerun) explains the optional extractions,
including the Windows-only `--from-scratch` mode for Python releases.

## Method in brief

1. Collect the notices cited by the library and independently search the
   State Bank of Pakistan's holiday circulars for 2007–2026.
2. Apply the [protocol](protocol.md) and [amendments](amendments.md).
   Class B circulars require a confirming federal notice. Exclude bank-only
   closures and omit holiday-years with unresolved evidence.
3. Request each stable release's Pakistan calendar in its own environment.
4. Compare each holiday's complete set of dates with the official set for
   that year. Track disagreements until a fix or the end of the window.

AI tools assisted with data entry, coding and checking: the first entry of the notice dates was made with Claude Code
and a blinded second entry with OpenAI Codex; differences were resolved from the source documents. Details are in
`DATASET.md` and `amendments.md`.

## Citation

> Syed Ahmer Shah (2026). *Pakistan Public Holidays 2007–2026: Official
> Notices and Three Open-Source Holiday Libraries* (Version 2.0) [Data set].
> Zenodo. [10.5281/zenodo.25199036](https://doi.org/10.5281/zenodo.25199036)

GitHub's **Cite this repository** button uses [`CITATION.cff`](CITATION.cff).
Use the version DOI above for the three-library comparisons. If you use
the original Python-only tables, cite [version 1.0](https://doi.org/10.5281/zenodo.25132998).
The [study page](https://ahmershah.dev/researches/holiday-library-audit-pakistan)
explains the comparison and links to both versions.

## Licences and reuse

The terms depend on the files you use.

| Material | Terms |
| --- | --- |
| Original replication code | [MIT](LICENSE) |
| Original reference tables, aggregate analyses, and documentation | [CC BY 4.0](DATA_RIGHTS.md) |
| `date-holidays` data extract and adaptations of that data | [CC BY-SA 4.0](DATA_RIGHTS.md) |
| Material from upstream libraries | [Third-party notices and credits](THIRD_PARTY_NOTICES.md) |

Government notices remain under their publishers' terms. The Zenodo v2.0
archive calls the [data rights summary](DATA_RIGHTS.md)
[`LICENSE.md`](https://github.com/ahmershahdev/holiday-library-audit-pakistan/blob/fc7a0a575d637b38cb7e15587f501fc00e5624c0/LICENSE.md).

## Feedback

Follow the [contribution guide](CONTRIBUTING.md) to report a disputed
date or a reproduction problem. Use the [security policy](SECURITY.md)
for sensitive reports.

## Related research

[PDF page labels and citation navigation](https://github.com/ahmershahdev/pdf-page-labels)
examines another way software can change what a reader sees. It checks
whether a document loader keeps the page label and whether a citation
opens the right page.

[Truck warning deadlines](https://github.com/ahmershahdev/truck-warning-deadlines)
asks how much a correct prediction helps if it arrives too late. Its
[research guide](https://github.com/ahmershahdev/truck-warning-deadlines/wiki)
shows how a fall in complete failures can coincide with fewer advance warnings.

## Author

**Syed Ahmer Shah**, Independent Researcher ·
[ORCID 0009-0003-8008-8400](https://orcid.org/0009-0003-8008-8400) ·
[ahmershah.dev](https://ahmershah.dev) · hey@ahmershah.dev
