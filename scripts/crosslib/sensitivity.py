"""Reproduce the cross-library sensitivity table.

Run from the repository root with python scripts/crosslib/sensitivity.py.
"""

import ast
import collections
import csv
import datetime as dt
import io
from itertools import combinations
import os
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

sys.dont_write_bytecode = True

import agreement
import scope_vs_date


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = agreement.CROSSLIB / "sensitivity" / "sensitivity.csv"
COLUMNS = ("analysis", "setting", "country", "pair", "metric", "value")
DATE_HOLIDAYS = "date-holidays"


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def extract_csv(command):
    output = subprocess.run(command, check=True, stdout=subprocess.PIPE).stdout
    return list(csv.DictReader(io.StringIO(output.decode("utf-8"), newline="")))


def date_sets(rows):
    calendars = collections.defaultdict(set)
    for row in rows:
        day = dt.date.fromisoformat(row["date"])
        calendars[row["library"], row["country"], day.year].add(day)
    return calendars


def all_covering_metrics(shared, union):
    return {"intersection_days": shared, "union_days": union,
            "agreement_pct": f"{100 * shared / union:.2f}"}


def setting_metrics(baseline, coverage, date_holidays_rows, add_bd_observances):
    calendars = collections.defaultdict(set, {
        key: dates for key, dates in baseline.items() if key[0] != DATE_HOLIDAYS
    })
    calendars.update(date_sets(
        row for row in date_holidays_rows
        if row["type"] == "public" or
        (add_bd_observances and row["country"] == "BD" and row["type"] == "observance")
    ))

    pair_years, pair_summary = agreement.pair_tables(calendars, coverage)
    for values in pair_summary:
        row = dict(zip(agreement.SUMMARY_COLUMNS, values))
        if row["country"] in {"PK", "BD"}:
            yield row["country"], f"{row['lib_a']}/{row['lib_b']}", {"jaccard": row["pooled_jaccard"]}

    _, all_summary = agreement.all_library_tables(calendars, coverage)
    totals = {country: (shared, union) for country, _, _, _, shared, _, union in all_summary
              if country in agreement.COMPARISON_COUNTRIES}
    shared, union = map(sum, zip(*totals.values()))
    bd_shared, bd_union = totals["BD"]
    yield "BD", "all-covering", {"intersection_days": bd_shared, "union_days": bd_union}
    yield "pooled", "all-covering", all_covering_metrics(shared, union)
    exact_column = agreement.PAIR_COLUMNS.index("exact")
    yield "pooled", "all-pairs", {
        "exact_pair_years": sum(row[exact_column] == "true" for row in pair_years),
        "pair_years": len(pair_years),
    }


def load_notice_rules():
    # Reuse the two standard-library functions from compare.py. Its other code
    # needs packaging.version for time-to-fix and release ordering.
    source = ROOT / "scripts" / "compare.py"
    module = ast.parse(source.read_bytes(), filename=str(source))
    names = {"norm", "official_sets"}
    module.body = [statement for statement in module.body
                   if isinstance(statement, ast.FunctionDef) and statement.name in names]
    namespace = {"collections": collections, "dt": dt, "re": re, "unicodedata": unicodedata}
    exec(compile(module, str(source), "exec"), namespace)
    return namespace["norm"], namespace["official_sets"]


def pakistan_notice_metrics(interval):
    norm, official_sets = load_notice_rules()
    official = official_sets(read_csv(ROOT / "results" / "notice_dates.csv"))
    mapping = {norm(row["library_label"]): row["holiday"]
               for row in read_csv(ROOT / "results" / "label_map_crosslib.csv")
               if row["library"] == DATE_HOLIDAYS}
    library = collections.defaultdict(set)
    for row in interval:
        if row["country"] == "PK" and row["type"] == "public":
            holiday = mapping.get(norm(row["label"]))
            if holiday:
                day = dt.date.fromisoformat(row["date"])
                library[holiday, day.year].add(day)

    counts = collections.Counter()
    for key, event in official.items():
        if event is None:
            continue
        dates, _, occasion_type = event
        predicted = library[key]
        counts["eligible_holiday_years"] += 1
        counts["exact_holiday_years"] += dates == predicted
        if occasion_type == "lunar":
            counts["eligible_lunar_holiday_years"] += 1
            counts["exact_lunar_holiday_years"] += dates == predicted
        counts["correct_days"] += len(dates & predicted)
        counts["union_days"] += len(dates | predicted)
    return {**counts, "day_agreement_pct": f"{100 * counts['correct_days'] / counts['union_days']:.1f}"}


def pakistan_archived_dates():
    env = ROOT / "data" / "envs" / "v0.105"
    python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    rows = extract_csv([python, "-B", "-X", "utf8", Path(__file__).with_name("extract_pyholidays.py")])
    if {row["version"] for row in rows} != {"0.105"}:
        raise ValueError(f"Expected holidays 0.105 in {env}")
    return date_sets(row for row in rows if row["country"] == "PK")


def build_rows():
    labeled, coverage, _, _ = agreement.load_labeled_inputs()
    baseline = collections.defaultdict(set, {key: set(days) for key, days in labeled.items()})
    python_rows = read_csv(agreement.CROSSLIB / "library_pyholidays.csv")
    if {row["version"] for row in python_rows} != {"0.110"}:
        raise ValueError("Expected holidays 0.110 in the baseline extract")
    nominal = read_csv(agreement.CROSSLIB / "library_dateholidays.csv")
    interval = extract_csv(["node", Path(__file__).with_name("dateholidays") / "extract_interval.js"])
    if {(row["version"], row["country"]) for row in interval} != {
        (row["version"], row["country"]) for row in nominal
    }:
        raise ValueError("Interval and nominal date-holidays extracts must use the same version and country coverage")

    rows = []

    def add(analysis, setting, country, pair, metrics):
        rows.extend((analysis, setting, country, pair, metric, value) for metric, value in metrics.items())

    for setting, dates, add_bd in (
        ("nominal_public", nominal, False),
        ("interval_public", interval, False),
        ("nominal_bd_observances", nominal, True),
        ("interval_bd_observances", interval, True),
    ):
        for country, pair, metrics in setting_metrics(baseline, coverage, dates, add_bd):
            add("date_holidays_settings", setting, country, pair, metrics)

    _, all_summary = agreement.all_library_tables(baseline, coverage)
    for setting, countries in (
        ("with_sri_lanka", agreement.COMPARISON_COUNTRIES),
        ("without_sri_lanka", set(agreement.COMPARISON_COUNTRIES) - {"LK"}),
    ):
        shared = sum(row[4] for row in all_summary if row[0] in countries)
        union = sum(row[6] for row in all_summary if row[0] in countries)
        add("sri_lanka_pool", setting, "pooled", "all-covering", all_covering_metrics(shared, union))

    for setting, label_map in (
        ("adjudicated_map", scope_vs_date.LABEL_MAP),
        ("alternate_map", agreement.CROSSLIB / "label_map_southasia_claude.csv"),
    ):
        indexed = scope_vs_date.index_calendars(labeled, scope_vs_date.load_label_map(label_map))
        _, summary = scope_vs_date.scope_tables(indexed, coverage)
        for country, lib_a, lib_b, *counts in summary:
            if country == "LK":
                metrics = dict(zip(scope_vs_date.COUNT_COLUMNS, counts))
                add("sri_lanka_scope", setting, country, f"{lib_a}/{lib_b}",
                    {metric: metrics[metric] for metric in ("scope", "date_gt7")})

    add("pakistan_notices", "interval_public", "PK", "date-holidays/notices",
        pakistan_notice_metrics(interval))

    archived = baseline.copy()
    for year in agreement.YEARS:
        archived.pop(("holidays", "PK", year), None)
    archived.update(pakistan_archived_dates())
    for setting, calendars in (("holidays_0.110", baseline), ("holidays_0.105", archived)):
        for lib_a, lib_b in combinations(coverage["PK"], 2):
            exact_years = [year for year in agreement.YEARS
                           if calendars[lib_a, "PK", year] == calendars[lib_b, "PK", year]]
            pair = f"{lib_a}/{lib_b}"
            add("pakistan_library_versions", setting, "PK", pair,
                {"exact_pair_years": len(exact_years), "pair_years": len(agreement.YEARS)})
            rows.extend(("pakistan_library_versions", setting, "PK", pair, "exact_year", year)
                        for year in exact_years)
    return rows


def main():
    rows = build_rows()
    OUTPUT.parent.mkdir(exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(COLUMNS)
        writer.writerows(rows)
    agreement.print_table(OUTPUT.name, COLUMNS, rows)


if __name__ == "__main__":
    main()
