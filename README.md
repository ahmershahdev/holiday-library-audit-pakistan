<p align="center">
  <img src="assets/icon.png" width="96" height="96" alt="Calendar grid with a crescent moon: the project icon">
</p>

<h1 align="center">Holiday Library Audit: Pakistan</h1>

<p align="center">
  How accurate is an open-source holiday library? An audit of 94 releases of the Python
  <a href="https://github.com/vacanza/holidays"><code>holidays</code></a> library against official notices for Pakistan, 2007–2026.
</p>

<p align="center">
  <a href="https://doi.org/10.5281/zenodo.25132998"><img src="https://zenodo.org/badge/DOI/10.5281/zenodo.25132998.svg" alt="DOI 10.5281/zenodo.25132998"></a>
  <a href="https://github.com/ahmershahdev/holiday-library-audit-pakistan/actions/workflows/reproduce.yml"><img src="https://github.com/ahmershahdev/holiday-library-audit-pakistan/actions/workflows/reproduce.yml/badge.svg" alt="Reproduce workflow status"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/code-MIT-1e4fd8" alt="Code licence: MIT"></a>
  <a href="LICENSE-DATA.md"><img src="https://img.shields.io/badge/data-CC%20BY%204.0-4cc22e" alt="Data licence: CC BY 4.0"></a>
</p>

---

Software that counts working days often takes public holidays from an open-source library. In Pakistan, the government
announces many holidays only shortly before they happen, and the dates of the lunar ones depend on moon sighting. This
repository holds the reference table, the library calendars and the code behind a study that measures how often
releases of the `holidays` library match Pakistan's official dates, and how long a wrong date stays wrong.

The archived, citable version is on Zenodo: **[doi:10.5281/zenodo.25132998](https://doi.org/10.5281/zenodo.25132998)**.
The accompanying paper is being prepared for journal submission.

## Main results

| | Pairs (release × holiday-year) | Exact date-set agreement |
|---|---:|---:|
| Primary window, releases v0.19–v0.105 | 16,465 | **68.9%** |
| &nbsp;&nbsp;Fixed-date holidays | 9,701 | 98.9% |
| &nbsp;&nbsp;Lunar holidays | 6,319 | 27.6% |
| &nbsp;&nbsp;One-off holidays | 445 | 0.0% |
| Follow-up window, releases v0.106–v0.110 | 925 | **93.7%** |

- Agreement was 58.4% for releases published before the final notice and 70.2% for releases on or after it.
- Of 62 disagreement episodes in the primary window, 8 were fixed (median 151.5 days); 54 were still open at v0.105.
- Release v0.107 closed 53 of the 54 follow-up episodes: agreement rose from 131 of 185 holiday-years in v0.106
  to 184 of 185.

The author contributes to the `holidays` library; the three pull requests behind the v0.107 fixes are attributed in
`results/extra/pr_attribution.csv`. The 89 primary-window releases predate those contributions.

## What is in it

| Path | What it holds |
|---|---|
| `results/notice_dates.csv` | 266 notice records (194 eligible): holiday, declared dates, issuer, notice number, dates, evidence class, source URL, Wayback Machine capture where one exists (263 of 266), SHA-256 |
| `results/library/` | The 94 stable releases that support Pakistan (v0.19–v0.110) and each release's Pakistan calendar for 2007–2026 |
| `results/comparison/` | The frozen comparison: every pair, accuracy tables and time-to-fix episodes |
| `results/sensitivity/` | Sensitivity analyses S1–S3 |
| `results/extra/` | Timing, coverage, transitions and pull-request attribution tables |
| `results/recheck_*.csv` | Blinded second entry of every dated record, agreement scores and adjudication |
| `protocol.md`, `amendments.md` | Comparison rules frozen before any comparison, and every later change with its date |
| `paper/figures/`, `paper/numbers.tex` | The paper's figures and every number it prints |
| `DATASET.md` | Full dataset description, collection method and known gaps |

Government notices are not redistributed. Each record gives the notice's link, its archived copy and the SHA-256 of
the archived bytes, so anyone can retrieve the same document and check it.

## Reproduce

Requires Python 3.12 or later.

```bash
pip install -r requirements.txt
python reproduce.py
```

`reproduce.py` checks that the notice table and label mapping match the hashes in `results/APPROVED`, then rebuilds
every comparison table, sensitivity analysis, figure and `paper/numbers.tex` from the stored inputs. The
[Reproduce workflow](.github/workflows/reproduce.yml) runs it on Linux for every push and checks that every table is
byte-identical to the committed one and every number in `paper/numbers.tex` matches. (The figure PDFs are rebuilt too;
their bytes depend on the platform's PDF encoder. On Windows every output, figures included, is byte-identical.) `python reproduce.py --from-scratch` also re-extracts all 94 library releases (needs network access and
[`uv`](https://docs.astral.sh/uv/); about an hour).

The scripts that collected the notices, built the paper and packaged the deposit are included for transparency; they
expect the raw notice archive, which is not redistributed.

## Method in brief

1. Official notices were collected from links cited in the library's Pakistan source file and from an independent search
   of every State Bank of Pakistan holiday circular for 2007–2026, then confirmed against federal notices.
2. Each notice was archived, hashed and classified under rules frozen in `protocol.md` before any comparison.
3. Every stable release supporting Pakistan was installed in its own environment and asked for its Pakistan calendar.
4. Each release's date set for each holiday-year was compared with the official one; disagreements were tracked across
   releases as episodes until fixed.

AI tools assisted with data entry, coding and checking: the first entry of the notice dates was made with Claude Code
and a blinded second entry with OpenAI Codex; differences were resolved from the source documents. Details are in
`DATASET.md` and `amendments.md`.

## Citation

If you use this dataset, please cite it:

> Shah, Syed Ahmer (2026). *Pakistan Public Holidays 2007–2026: Official Notices and the Python holidays Library*
> (Version 1.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25132998

GitHub's "Cite this repository" button uses [`CITATION.cff`](CITATION.cff).

## Licence

Code (`scripts/`, `reproduce.py`): [MIT](LICENSE). Tables and documentation: [CC BY 4.0](LICENSE-DATA.md).
Government notices remain under their publishers' terms.

## Author

**Syed Ahmer Shah**, Independent Researcher ·
[ORCID 0009-0003-8008-8400](https://orcid.org/0009-0003-8008-8400) ·
[ahmershah.dev](https://ahmershah.dev) · hey@ahmershah.dev
