"""Classify public holiday disagreements by canonical occasion.

Usage from the repository root: python scripts/crosslib/scope_vs_date.py
"""

import csv
from collections import Counter, defaultdict
from itertools import combinations

from agreement import (COMPARISON_COUNTRIES, CROSSLIB, OUTPUT, YEARS,
                       load_labeled_inputs, print_table, write_csv)


LABEL_MAP = CROSSLIB / "label_map_southasia.csv"
CLASSES = ("scope", "span_same_len", "span_diff_len", "date_le2", "date_3to7", "date_gt7")
COUNT_COLUMNS = (*CLASSES, "total", "multi_key_days")
PAIR_COLUMNS = ("country", "lib_a", "lib_b")


def load_label_map(path):
    label_map = {}
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            label = (row["country"], row["library"], row["library_label"])
            key = row["holiday_key"]
            if label in label_map:
                raise ValueError(f"{path.name}: duplicate map row for {label!r}")
            if not key.strip():
                raise ValueError(f"{path.name}: empty holiday_key for {label!r}")
            label_map[label] = key
    return label_map


def index_calendars(calendars, label_map):
    required_labels = {
        (country, library, label)
        for (library, country, _), days in calendars.items()
        if country in COMPARISON_COUNTRIES
        for labels in days.values()
        for label in labels
    }
    missing = required_labels - label_map.keys()
    if missing:
        details = "\n".join(f"  {label!r}" for label in sorted(missing))
        raise ValueError(f"{LABEL_MAP.name} is missing map rows for:\n{details}")

    indexed = {}
    for calendar, days in calendars.items():
        library, country, _ = calendar
        if country not in COMPARISON_COUNTRIES:
            continue
        keys_by_day = {}
        days_by_key = defaultdict(set)
        for day, labels in days.items():
            keys = sorted({label_map[country, library, label] for label in labels})
            keys_by_day[day] = keys
            for key in keys:
                days_by_key[key].add(day)
        indexed[calendar] = keys_by_day, days_by_key
    return indexed


def classify_day(day, dates, other_dates):
    if not other_dates:
        return "scope"
    if dates & other_dates:
        return "span_same_len" if len(dates) == len(other_dates) else "span_diff_len"
    distance = min(abs((day - other_day).days) for other_day in other_dates)
    if distance <= 2:
        return "date_le2"
    if distance <= 7:
        return "date_3to7"
    return "date_gt7"


def compare_pair(calendar_a, calendar_b):
    counts = Counter()
    for (keys_by_day, days_by_key), (other_keys, other_days) in (
        (calendar_a, calendar_b), (calendar_b, calendar_a),
    ):
        for day in keys_by_day.keys() - other_keys.keys():
            keys = keys_by_day[day]
            key = keys[0]
            counts["multi_key_days"] += len(keys) > 1
            category = classify_day(day, days_by_key[key], other_days.get(key))
            counts[category] += 1
            counts["total"] += 1
    return counts


def scope_tables(calendars, coverage):
    detail, summary = [], []
    empty_calendar = ({}, {})
    for country in COMPARISON_COUNTRIES:
        for lib_a, lib_b in combinations(coverage[country], 2):
            totals = Counter()
            for year in YEARS:
                counts = compare_pair(calendars.get((lib_a, country, year), empty_calendar),
                                      calendars.get((lib_b, country, year), empty_calendar))
                totals.update(counts)
                detail.append((country, lib_a, lib_b, year,
                               *(counts[column] for column in COUNT_COLUMNS)))
            summary.append((country, lib_a, lib_b,
                            *(totals[column] for column in COUNT_COLUMNS)))
    return detail, summary


def main():
    calendars, coverage, _, _ = load_labeled_inputs()
    indexed = index_calendars(calendars, load_label_map(LABEL_MAP))
    detail, summary = scope_tables(indexed, coverage)

    OUTPUT.mkdir(exist_ok=True)
    write_csv("scope_vs_date_year.csv", (*PAIR_COLUMNS, "year", *COUNT_COLUMNS), detail)
    write_csv("scope_vs_date.csv", (*PAIR_COLUMNS, *COUNT_COLUMNS), summary)
    print_table("scope_vs_date.csv", (*PAIR_COLUMNS, *COUNT_COLUMNS), summary)


if __name__ == "__main__":
    main()
