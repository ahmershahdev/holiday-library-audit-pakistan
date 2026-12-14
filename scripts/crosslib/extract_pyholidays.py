"""Extract python-holidays national calendars (default categories, no subdivision) for South Asia, 2007-2026.

Run with the release environment of the version under study, e.g.:
  data/envs/v0.110/Scripts/python scripts/crosslib/extract_pyholidays.py > results/crosslib/library_pyholidays.csv
"""
import csv
import sys

import holidays

w = csv.writer(sys.stdout, lineterminator="\n")
w.writerow(["library", "version", "country", "year", "date", "label", "type"])
for c in ["PK", "IN", "BD", "LK", "NP", "BT", "MV", "AF"]:
    for y in range(2007, 2027):
        cal = holidays.country_holidays(c, years=y, language="en_US") if "en_US" in getattr(
            holidays.country_holidays(c), "supported_languages", ()) else holidays.country_holidays(c, years=y)
        for d, names in sorted(cal.items()):
            for name in names.split("; "):
                w.writerow(["holidays", holidays.__version__, c, y, d.isoformat(), name, "public"])
