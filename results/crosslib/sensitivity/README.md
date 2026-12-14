# Cross-library sensitivity analyses

From the repository root, run `python -B -S scripts/crosslib/sensitivity.py`.
The script prints the table and writes [sensitivity.csv](sensitivity.csv) in
UTF-8 with LF line endings. It uses the Python standard library, the existing
Node dependencies under `scripts/crosslib/dateholidays/`, and the archived
`holidays` installation under `data/envs/v0.105/`. It reads the saved library
extracts and consumes the Node helper's CSV from stdout.

Each row gives one `metric` and its `value` for an `analysis`, `setting`,
`country`, and `pair`. `holidays` means Python `holidays`. PK is Pakistan, BD
is Bangladesh, and LK is Sri Lanka. `pooled` combines the country counts. A
slash in `pair` joins the two sources being compared. `all-covering` uses
every library with coverage in that country. `all-pairs` counts each pair of
covering libraries separately for each country and year. The study years are
2007–2026.

## Date-holidays settings and the Sri Lanka pool

| `date_holidays_settings` setting | Dates counted |
| --- | --- |
| `nominal_public` | Use the published nominal-date extract and its public rows. |
| `interval_public` | Use every local civil date touched by each public event's half-open interval. An event ending at midnight excludes the date starting at that midnight. |
| `nominal_bd_observances` | Use nominal dates and include Bangladesh's date-holidays observance rows as well as public rows. |
| `interval_bd_observances` | Use touched dates and include Bangladesh's date-holidays observances as well as public rows. |

The interval helper queries 2006–2026, like the nominal extractor. It sets
Node's process time zone to `Asia/Karachi` to reproduce the library endpoints
observed in the diagnostic runs. The library's `caldate` dependency uses the process
time zone when constructing some end times, including the three 25-hour
events logged by the nominal extractor. The helper then uses each national
calendar's default time zone to convert those endpoints into local dates.
It assigns each date to its own year, keeping the January 2007 dates from
events that started in December 2006. Dates are deduplicated within each
library and country-year.

- `jaccard` divides the dates shared by a pair by the dates in either library,
  after summing both counts across years. Each setting reports every pair in
  Pakistan and Bangladesh.
- `intersection_days` counts dates listed by every covering library in the
  country-year. `union_days` counts dates listed by at least one. The
  Bangladesh rows sum those counts across years. The pooled rows sum across
  Pakistan, India, Bangladesh, Sri Lanka, Maldives and Afghanistan.
- `agreement_pct` is the pooled intersection divided by the pooled union,
  expressed as a percentage.
- `exact_pair_years` counts the country, pair and year combinations with
  identical date sets. `pair_years` counts all the combinations compared.

`sri_lanka_pool` reports the same intersection, union and percentage under
the nominal public-only setting. `with_sri_lanka` includes all six countries.
`without_sri_lanka` removes Sri Lanka's counts from both sums.

## Sri Lanka label maps

`sri_lanka_scope` compares the nominal public dates from date-holidays and
Python `holidays`. `adjudicated_map` uses `label_map_southasia.csv` and
`alternate_map` uses `label_map_southasia_claude.csv`. Both use the same
classification in `scope_vs_date.py`. A date present in only one library
gets a count for its first mapped occasion key in alphabetical order.

- `scope` counts these dates when the other library has no date for the
  mapped occasion that year.
- `date_gt7` counts these dates when the libraries have dates for the mapped
  occasion, the two occasion date sets have no shared dates that year, and
  the nearest date in the other library is more than seven days away.

## Pakistan notices and library versions

`pakistan_notices` compares date-holidays `interval_public` dates with the
approved notices. It uses the notice eligibility and label normalization
functions from `scripts/compare.py`, the approved Pakistan cross-library label
map, and the same holiday-year set comparisons.

- `eligible_holiday_years` counts all eligible combinations of mapped holiday
  and year. `exact_holiday_years` counts the combinations with identical
  date sets. `eligible_lunar_holiday_years` and `exact_lunar_holiday_years`
  give the same counts for lunar holidays.
- `correct_days` sums shared dates within eligible holiday-years. `union_days`
  sums the distinct dates listed by either source within those same
  holiday-years. `day_agreement_pct` divides the first sum by the second.

`pakistan_library_versions` compares Pakistan's nominal public date sets.
`holidays_0.110` uses the saved Python extract. `holidays_0.105` uses dates
re-extracted from the archived release environment for Pakistan. Each pair
has an `exact_pair_years` count and a `pair_years` denominator. Each matching
calendar year has its own `exact_year` row.

## Verification

Two runs with different Python hash seeds and caller time zones produced
byte-identical CSV, console output and interval extracts. The CSV SHA-256 is
`2c7359c07a3f70b167a1a750a61d13030b5ce7fe65d12b151c2d68405a4ec623`.
All 85 rows agree with the saved baseline tables. The Pakistan Python–Jollyday Jaccard,
the pooled counts without Sri Lanka, and the Pakistan pair-year denominators
were checked against the saved [agreement tables](../agreement/README.md).

The current Jollyday input has a different SHA-256 from the two reported in
earlier diagnostic runs. Both earlier hashes can be reconstructed by swapping rows within
the current file's same-date groups, confirming that the difference is row
order. The library input extracts retained their original bytes across both
runs.
