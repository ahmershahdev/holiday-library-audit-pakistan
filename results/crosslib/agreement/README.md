# Cross-library public holiday agreement

Run `python scripts/crosslib/agreement.py` from the repository root. It reads
`library_pyholidays.csv`, `library_dateholidays.csv`, and `library_jollyday.csv`
in `results/crosslib/`. This exploratory analysis compares the supplied library
calendars for 2007–2026. It uses the library names as recorded in the CSVs.

A library covers a country if its input has any row for that country, before
type filtering. For the study years, all Python `holidays` rows are retained,
`date-holidays` retains rows with `type` equal to `public`, and `jollyday` retains
rows with `type` equal to `PUBLIC_HOLIDAY`. Each retained date contributes once
to its library's country-year set, regardless of the number of labels or rows
on that date. A covering library with no retained dates in a year contributes
an empty set for that year.

PK, IN, BD, LK, MV, and AF are the countries for cross-library comparison.
NP and BT appear with their single covering library in the all-library table.

## pairs_year.csv

Unit A compares each pair of covering libraries in each country-year. First
identify the dates present only in A and the dates present only in B. Consider
candidate matches between these two sets within one or two calendar days in
either direction, within the same country-year. Choose the matching with the
most pairs, using each date at most once. Break ties by the smallest sum of
absolute distances in days, then by the lexicographically earliest sorted list
of pairs written as (earlier date, later date). The dynamic program scans the
sorted dates of each library and can skip a date or pair the two current dates.
Uncrossing pairs preserves eligibility and cannot increase total distance. It
also improves date order in a tie, so an optimal matching is available among
pairs that preserve the order of dates in both libraries.

Each pair adds one to `shift_pairs` and two days to `shift_1_2_days`. Each
remaining disagreeing day counts as `only_in_one`. Matching uses calendar
proximity alone. Jaccard and exact agreement use the original dates.

| Column | Meaning |
| --- | --- |
| `country` | Country code. |
| `year` | Year from the input. |
| `lib_a` | First covering library in alphabetical order. |
| `lib_b` | Second covering library in alphabetical order. |
| `shared_days` | Dates in both libraries. |
| `a_only_days` | Dates in A and absent from B. |
| `b_only_days` | Dates in B and absent from A. |
| `union_days` | Distinct dates in either library, including shared dates once. |
| `jaccard` | Shared days divided by union days. Blank when the union is empty. |
| `exact` | `true` when the date sets are equal, including two empty sets. Otherwise `false`. |
| `shift_1_2_days` | Matched disagreeing days, two per matched pair. |
| `shift_pairs` | Number of matched pairs. |
| `only_in_one` | Disagreeing days left unmatched. |

## summary_country.csv

One row per country and pair of covering libraries. Day counts are sums of
the corresponding yearly counts. Pooled Jaccard weights years by union size.

| Column | Meaning |
| --- | --- |
| `country`, `lib_a`, `lib_b` | Same identifiers as in `pairs_year.csv`. |
| `years` | Number of years compared. |
| `exact_years` | Number of years with identical date sets. |
| `exact_pct` | Exact years divided by years compared, expressed as a percentage. |
| `a_days` | Total dates reported by A, including shared dates. |
| `b_days` | Total dates reported by B, including shared dates. |
| `shared_days` | Total dates reported by both libraries. |
| `union_days` | Total distinct dates reported by either library. |
| `pooled_jaccard` | Total shared days divided by total union days. Blank when the pooled union is empty. |
| `shift_1_2_days` | Total matched disagreeing days, two per matched pair. |
| `shift_pairs` | Total matched pairs across years. |
| `only_in_one` | Total disagreeing days left unmatched. |

## all_libs_country.csv

Unit B compares all covering libraries at once. Each country has a country
row, followed by its annual comparisons where at least two libraries cover it.
For a multi-library country, the country row sums the annual counts. Coverage-only
rows have blank day counts.

| Column | Meaning |
| --- | --- |
| `country` | Country code. |
| `year` | Year from the input, or blank on the country row. |
| `library_count` | Number of covering libraries. |
| `covering_libraries` | Covering library names in alphabetical order, separated by commas. |
| `all_agree_days` | Distinct dates present in every covering library. |
| `not_all_agree_days` | Union minus intersection. These dates appear in at least one covering library and are absent from at least one. |
| `union_days` | Distinct dates present in at least one covering library. |

## dropped_by_type.csv

One row per input library and country, including combinations with no input
rows. Counts refer to CSV rows before dates are deduplicated.

| Column | Meaning |
| --- | --- |
| `library` | Library name as recorded in the input. |
| `country` | Country code. |
| `input_rows` | Rows present in the input during the study period. |
| `kept_rows` | Rows in the study period retained by the type rule. |
| `dropped_rows` | Rows in the study period rejected by the type rule. |
| `dropped_types` | Rejected types and counts as `type=count`, separated by commas. Blank when no rows were dropped. |

Jaccard values are printed to six decimal places and exact percentages to two.

## scope_vs_date.csv and scope_vs_date_year.csv

Run `python scripts/crosslib/scope_vs_date.py` from the repository root. It
uses the same input filter and reads `results/crosslib/label_map_southasia.csv`
to assign a canonical key to every public label in the six comparison countries.
The yearly table has one row per country, library pair, and year. The country
table sums those counts by country and pair.

`total` counts dates present in exactly one library of the pair. Each of those
days contributes to one class. If it carries multiple distinct keys, use the
first in sorted order and increment `multi_key_days` once. Overlap and length
use all dates for the chosen key in each library in the same year, including
dates shared by both libraries.

| Column | Meaning |
| --- | --- |
| `scope` | The other library has no date with the key that year. |
| `span_same_len` | Dates for the key overlap, and both libraries have the same number of dates for it. |
| `span_diff_len` | Dates for the key overlap, and the libraries have different numbers of dates for it. |
| `date_le2` | Dates for the key do not overlap, and the disagreeing day is at most two days from the nearest date with that key in the other library. |
| `date_3to7` | Dates for the key do not overlap, and the nearest date with that key in the other library is three to seven days away. |
| `date_gt7` | Dates for the key do not overlap, and the nearest date with that key in the other library is more than seven days away. |
