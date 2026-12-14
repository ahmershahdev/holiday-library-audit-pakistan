# Public-holiday library search

Search and screening snapshot **2026-12-14**. The input contains 356 native ranked hits from six registries, 32 further hits from saved Maven Central responses, and earlier web-discovery leads. PyPI's three native rankings were unavailable. Its public APIs do not provide ranked text search, and the scripted HTML requests did not return readable results. [Dated query log](queries-2026-12-14.csv) | [PyPI API reference](https://docs.pypi.org/api/) | [pip search documentation](https://pip.pypa.io/en/latest/cli/pip_search/)

## Procedure

1. Request the first 20 results in native registry order for each of `holiday`, `holidays` and `public holidays` across PyPI, npm, Maven Central, Packagist, RubyGems, crates.io, NuGet and Go. Keep shorter returned pages and record unavailable searches in the query log. The collector's initial Maven queries timed out. The three separately retrieved Solr responses contain 11, 20 and 1 returned positions respectively. Merge their saved document order and reported versions. The logs preserve the initial timeout and identify the saved inputs. [Ranked snapshot](ranked-2026-12-14.csv) | [Maven Central search documentation](https://central.sonatype.org/search/rest-api-guide/)
2. Retain the 35 previously unranked records and the one identity found only in the older npm cache, `feiertagejs`, as web leads. The dated native results supply the ranked positions. Decide eligibility once per registry/package identity and apply that decision to all occurrences. Use the registry description and README first, then inspect release sources or provider documentation when eligibility or coverage is unclear. Preserve captured versions and download figures as row metadata. Where a package appears at multiple versions, the reason or evidence identifies the release inspected when it matters. [Earlier candidate file](candidates.csv) | [Final screening data](screened.csv)
3. Include open-source libraries that return national public holidays for two or more countries. This includes business-day libraries with usable country calendars, derivatives and clients of publicly available holiday feeds. Exclude single-country packages, paid-service clients, market-only calendars, tools that require caller-provided calendars, type declarations and application or build artifacts that lack a usable library entry point. A Google Calendar API key can provide access to a public feed. Record hosted dependencies and local runtime licence-key requirements. When available evidence fails to establish eligibility, record an exclusion with that limitation in the reason. [Google Calendar holiday documentation](https://support.google.com/calendar/answer/13748345?hl=en) | [Nager.Date documentation](https://github.com/nager/Nager.Date#how-can-i-use-it)
4. Check for a national public-holiday calendar for Pakistan and then India, Bangladesh, Sri Lanka, Nepal, Bhutan, Maldives and Afghanistan. `covers_PK` gives Pakistan separately. `south_asia_codes` lists the other verified ISO country codes, `none` means the inspected catalog supplied none of those codes and `unknown` means coverage was unverified. An included package can cover Pakistan with fixed rules or dated data for a subset of the years. A hosted catalog, source mapping or archived extract can establish country coverage. The recorded evidence states when the live response or historical span was unverified. [Final screening data](screened.csv)
5. For Pakistan, `computed` and `dated` require evidence that the package supplies movable Islamic dates, including both Eids, in each year from 2007 through 2026 independently of Python `holidays`. `fixed` means the tested or inspected Pakistan rules contain fixed dates only. `partial` means some movable dates are evidenced and the complete audit span is unverified or outside the documented range. `python-baseline` identifies Python `holidays` itself and `python-derived` identifies its downstream data. `unknown` leaves the historical dates or lineage unresolved. The two independent packages counted in the last column each returned both Eids, Ashura and Mawlid in all 20 years in the paper's pinned extracts. [date-holidays extract](../library_dateholidays.csv) | [Jollyday extract](../library_jollyday.csv) | [Python baseline extract](../library_pyholidays.csv)

## Counts

Ranked hits count native query positions. Distinct, screened in and coverage columns count package identities across the native hits and supplementary leads. Of the 36 unranked records, 19 add identities absent from the native results. Coverage and movable counts require affirmative evidence. Counts are bounded by the captured results and the available documentation. The unresolved exclusions and unknown coverage entries are recorded in the CSV. [Final screening data](screened.csv)

| Registry | Ranked hits | Distinct | Screened in | Covering PK | Independent PK movable (2007-2026) |
|---|---:|---:|---:|---:|---:|
| PyPI | 0 | 6 | 3 | 1 | 0 |
| npm | 60 | 58 | 6 | 2 | 1 |
| Maven Central | 32 | 34 | 4 | 1 | 1 |
| Packagist | 60 | 41 | 16 | 4 | 0 |
| RubyGems | 56 | 51 | 5 | 3 | 0 |
| crates.io | 60 | 36 | 10 | 6 | 0 |
| NuGet | 60 | 49 | 8 | 0 | 0 |
| Go | 60 | 42 | 15 | 1 | 0 |
| **Total** | **388** | **317** | **67** | **18** | **2** |

## Independent Pakistan coverage

- **Movable dates across 2007-2026.** npm `date-holidays` 4.0.1 uses Hijri rules. Maven Central `de.focus-shift:jollyday-core` 2.25.0 combines calculations with notification-based overrides for 2023-2026. These are the paper's two independent comparators. [date-holidays Pakistan rules](https://github.com/commenthol/date-holidays/blob/v4.0.1/data/countries/PK.yaml) | [Jollyday Pakistan rules](https://github.com/focus-shift/jollyday/blob/v2.25.0/jollyday-core/src/main/resources/holidays/Holidays_pk.xml)
- **Fixed dates.** Packagist `spatie/holidays` 2.9.4, crates.io `spatie-holidays` 1.0.4 and Go `github.com/spatie/holidays-go` v0.1.2 share the Spatie calendar lineage and leave Pakistan's variable-holiday list empty. [PHP rules](https://github.com/spatie/holidays/blob/2.9.4/src/Countries/Pakistan.php) | [Rust rules](https://github.com/spatie/holidays-rust/blob/v1.0.4/src/countries/pakistan.rs) | [Go rules](https://github.com/spatie/holidays-go/blob/v0.1.2/country_pakistan.go)
- **Dated coverage with a limited verified span.** RubyGems `national_holidays` 5.0.4 bundles Pakistan dates for 2017-2021. Packagist `aeon-php/calendar-holidays` 1.0.12 bundles Google Calendar dates for 2019-2024. npm `public-holidays` 0.2.2, Packagist `topaz/holidays` v1.01 and RubyGems `google_holiday_calendar` 0.1.4 and `holidays_from_google_calendar` 1.0.0 read Google's public feeds. Country coverage for those clients follows the feed mapping and archived extract. Packagist `afiqiqmal/country-holiday` 1.1.3 and its crates.io port `country-holiday` 0.1.0 read Office Holidays. Pakistan's full audit span was unverified for these hosted sources. [CharlieHR Pakistan data](https://github.com/CharlieHR/national-holidays-config/blob/6b5192e1cd701e67bceef845b554004e95d41bc6/conf/pk/pakistan01.yml) | [Google feed mapping](https://github.com/aeon-php/calendar-holidays/blob/1.0.12/resources/countries.json) | [Archived Google Pakistan dates](https://github.com/aeon-php/calendar-holidays/blob/1.0.12/src/Aeon/Calendar/Holidays/data/regional/google_calendar/PK.json) | [Office Holidays Pakistan dates](https://www.officeholidays.com/countries/pakistan)

The 18 confirmed PK packages include the Python baseline and three Rust packages that derive their dates from Python `holidays` (`holidays`, `holidays2` and `py-holidays-rs`). The HolidayFYI Rust client has documented Pakistan coverage, with its historical span and data lineage unresolved. [Python-derived Rust source](https://github.com/mapbox-jp/holidays-rs/blob/7966de94bf1a2253be664fbc93016c7ba1da91fe/README.md) | [holidays2 source](https://github.com/chardoncs/holidays2/blob/v0.2.0/README.md) | [py-holidays-rs generator](https://github.com/Billy-Sheppard/py-holidays-rs/blob/d0db2f03965135736a618ba786a78363b7ec624d/gen_holidays.py) | [HolidayFYI catalog](https://holidayfyi.com/country/)

## Reproduce

Run from the paper root. `merge` reads the saved raw files offline, replaces the corresponding Maven query rows in the dated ranking and updates the query log. Repeating it with the same raw snapshots yields the same rows. `count` validates consistency of duplicate decisions and prints the Markdown table above from the frozen screening CSV.

```console
python -B results/crosslib/library_search/library_search.py merge 2026-12-14
python -B results/crosslib/library_search/library_search.py count
```

`python -B results/crosslib/library_search/library_search.py collect` queries current rankings and writes dated rankings and a query log using the UTC collection date. It gives Maven Central's Solr endpoint a 60-second timeout. A live collection may give different positions, versions and download figures, and leaves screening pending. Offline merge uses the fields in the saved Solr responses. Unavailable metadata stays blank in those raw-derived ranked rows. Verified Maven licence information from package evidence appears in the screening CSV.

