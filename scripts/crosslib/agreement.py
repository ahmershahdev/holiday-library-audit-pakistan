"""Compare public holiday dates in three library extracts for 2007–2026.

Usage from the repository root: python scripts/crosslib/agreement.py
The script reads results/crosslib/library_*.csv and writes the agreement tables
and their README under results/crosslib/agreement/.
"""

import csv
from collections import Counter, defaultdict
from datetime import date
from itertools import combinations
from pathlib import Path
from typing import NamedTuple


CROSSLIB = Path(__file__).resolve().parents[2] / "results" / "crosslib"
OUTPUT = CROSSLIB / "agreement"
YEARS = range(2007, 2027)
COMPARISON_COUNTRIES = ("PK", "IN", "BD", "LK", "MV", "AF")
COUNTRIES = (*COMPARISON_COUNTRIES, "NP", "BT")
SOURCES = {
    "date-holidays": ("library_dateholidays.csv", "public"),
    "holidays": ("library_pyholidays.csv", None),
    "jollyday": ("library_jollyday.csv", "PUBLIC_HOLIDAY"),
}

PAIR_COLUMNS = (
    "country", "year", "lib_a", "lib_b", "shared_days", "a_only_days",
    "b_only_days", "union_days", "jaccard", "exact", "shift_1_2_days",
    "shift_pairs", "only_in_one",
)
SUMMARY_COLUMNS = (
    "country", "lib_a", "lib_b", "years", "exact_years", "exact_pct",
    "a_days", "b_days", "shared_days", "union_days", "pooled_jaccard",
    "shift_1_2_days", "shift_pairs", "only_in_one",
)
ALL_COLUMNS = (
    "country", "year", "library_count", "covering_libraries", "all_agree_days",
    "not_all_agree_days", "union_days",
)
DROPPED_COLUMNS = (
    "library", "country", "input_rows", "kept_rows", "dropped_rows", "dropped_types",
)


class PairCounts(NamedTuple):
    shared: int
    a_only: int
    b_only: int
    shift_pairs: int

    @property
    def shift_1_2_days(self):
        """Count both days in each matched pair."""
        return 2 * self.shift_pairs

    @property
    def unpaired(self):
        return self.a_only + self.b_only - self.shift_1_2_days

    @property
    def union(self):
        return self.shared + self.a_only + self.b_only

    @property
    def exact(self):
        return self.a_only == self.b_only == 0


def load_labeled_inputs():
    """Load public calendars indexed by library, country, year, then date."""
    calendars = defaultdict(lambda: defaultdict(set))
    covered = set()
    input_rows = Counter()
    dropped_types = defaultdict(Counter)
    for library, (filename, public_type) in SOURCES.items():
        with (CROSSLIB / filename).open(encoding="utf-8-sig", newline="") as source:
            for row in csv.DictReader(source):
                country = row["country"]
                if country not in COUNTRIES:
                    continue
                if row["library"] != library:
                    raise ValueError(f"{filename}: unexpected library {row['library']!r}")
                key = (library, country)
                covered.add(key)
                year = int(row["year"])
                if year not in YEARS:
                    continue
                input_rows[key] += 1
                if public_type is not None and row["type"] != public_type:
                    dropped_types[key][row["type"]] += 1
                    continue
                day = date.fromisoformat(row["date"])
                calendars[library, country, year][day].add(row["label"])
    coverage = {
        country: [library for library in SOURCES if (library, country) in covered]
        for country in COUNTRIES
    }
    return calendars, coverage, input_rows, dropped_types


def load_inputs():
    labeled, coverage, input_rows, dropped_types = load_labeled_inputs()
    calendars = defaultdict(set, {key: set(days) for key, days in labeled.items()})
    return calendars, coverage, input_rows, dropped_types


def match_shifts(only_a, only_b):
    """Return pairs in date order, with at most two days between their dates.

    For a1 < a2 and b1 < b2, replacing crossing pairs (a1, b2), (a2, b1)
    with (a1, b1), (a2, b2) preserves eligibility and cannot increase total
    absolute distance. The replacement also pairs the earliest date with an
    earlier partner, so it wins a tie on date order. A suffix dynamic program
    therefore needs only to skip either first date or match the two together.
    """
    days_a, days_b = sorted(only_a), sorted(only_b)
    empty = (0, 0, ())  # Negative pair count, total distance, chronological pairs.
    next_row = [empty] * (len(days_b) + 1)
    for day_a in reversed(days_a):
        row = [empty] * (len(days_b) + 1)
        for j in reversed(range(len(days_b))):
            day_b = days_b[j]
            best = min(next_row[j], row[j + 1])
            distance = abs((day_a - day_b).days)
            if 1 <= distance <= 2:
                count, cost, pairs = next_row[j + 1]
                pair = (min(day_a, day_b), max(day_a, day_b))
                best = min(best, (count - 1, cost + distance, (pair,) + pairs))
            row[j] = best
        next_row = row
    return next_row[0][2]


def compare_pair(dates_a, dates_b):
    only_a = dates_a - dates_b
    only_b = dates_b - dates_a
    return PairCounts(len(dates_a & dates_b), len(only_a), len(only_b),
                      len(match_shifts(only_a, only_b)))


def jaccard(shared, union):
    return f"{shared / union:.6f}" if union else ""


def pair_tables(calendars, coverage):
    detail, summary = [], []
    for country in COUNTRIES:
        for lib_a, lib_b in combinations(coverage[country], 2):
            annual_counts = []
            for year in YEARS:
                counts = compare_pair(calendars[lib_a, country, year],
                                      calendars[lib_b, country, year])
                annual_counts.append(counts)
                detail.append((country, year, lib_a, lib_b, counts.shared, counts.a_only,
                               counts.b_only, counts.union, jaccard(counts.shared, counts.union),
                               str(counts.exact).lower(), counts.shift_1_2_days,
                               counts.shift_pairs, counts.unpaired))
            years = len(annual_counts)
            exact_years = sum(counts.exact for counts in annual_counts)
            shared = sum(counts.shared for counts in annual_counts)
            a_only = sum(counts.a_only for counts in annual_counts)
            b_only = sum(counts.b_only for counts in annual_counts)
            union = shared + a_only + b_only
            summary.append((country, lib_a, lib_b, years, exact_years,
                            f"{100 * exact_years / years:.2f}", shared + a_only,
                            shared + b_only, shared, union, jaccard(shared, union),
                            sum(counts.shift_1_2_days for counts in annual_counts),
                            sum(counts.shift_pairs for counts in annual_counts),
                            sum(counts.unpaired for counts in annual_counts)))
    return detail, summary


def all_library_tables(calendars, coverage):
    detail, summary = [], []
    for country, libraries in coverage.items():
        library_count = len(libraries)
        library_names = ", ".join(libraries)
        if library_count < 2:
            row = (country, "", library_count, library_names, "", "", "")
            summary.append(row)
            detail.append(row)
            continue

        annual = []
        shared_total = union_total = 0
        for year in YEARS:
            date_sets = [calendars[library, country, year] for library in libraries]
            shared = len(set.intersection(*date_sets))
            union = len(set.union(*date_sets))
            shared_total += shared
            union_total += union
            annual.append((country, year, library_count, library_names,
                           shared, union - shared, union))
        total = (country, "", library_count, library_names,
                 shared_total, union_total - shared_total, union_total)
        summary.append(total)
        detail.append(total)
        detail.extend(annual)
    return detail, summary


def dropped_table(input_rows, dropped_types):
    rows = []
    for library in SOURCES:
        for country in COUNTRIES:
            key = (library, country)
            dropped = sum(dropped_types[key].values())
            breakdown = ", ".join(f"{kind}={count}" for kind, count in
                                  sorted(dropped_types[key].items()))
            total = input_rows[key]
            rows.append((library, country, total, total - dropped, dropped, breakdown))
    return rows


README = """# Cross-library public holiday agreement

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
"""


def write_csv(filename, columns, rows):
    with (OUTPUT / filename).open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(columns)
        writer.writerows(rows)


def print_table(filename, columns, rows):
    print(f"\n{filename}")
    lines = [columns, *(tuple(map(str, row)) for row in rows)]
    widths = [max(map(len, column)) for column in zip(*lines)]
    for row in lines:
        print("  ".join(cell.ljust(width) for cell, width in zip(row, widths)).rstrip())


def main():
    calendars, coverage, input_rows, dropped_types = load_inputs()
    pairs, summary = pair_tables(calendars, coverage)
    all_detail, all_summary = all_library_tables(calendars, coverage)
    dropped = dropped_table(input_rows, dropped_types)

    OUTPUT.mkdir(exist_ok=True)
    write_csv("pairs_year.csv", PAIR_COLUMNS, pairs)
    write_csv("summary_country.csv", SUMMARY_COLUMNS, summary)
    write_csv("all_libs_country.csv", ALL_COLUMNS, all_detail)
    write_csv("dropped_by_type.csv", DROPPED_COLUMNS, dropped)
    with (OUTPUT / "README.md").open("w", encoding="utf-8", newline="\n") as output:
        output.write(README)

    print_table("summary_country.csv", SUMMARY_COLUMNS, summary)
    print_table("all_libs_country.csv (country rows)", ALL_COLUMNS, all_summary)
    print_table("dropped_by_type.csv", DROPPED_COLUMNS, dropped)


if __name__ == "__main__":
    main()
