"""List the distinct holiday labels in the extracted library calendars, without dates (protocol v1, "Measures").

Usage: python list_labels.py LIBRARY_CSV OUT_CSV

The protocol requires the label mapping to be approved from names before dates are joined. This script reads only the
label column and writes each distinct label with the number of releases that use it, plus a proposed mapping column
for the owner to check. Run it after the source table is approved.
"""
import collections
import csv
import re
import sys

from audit_paths import csv_path

PROPOSE = [
    (r"kashmir", "Kashmir Solidarity Day"),
    (r"pakistan day", "Pakistan Day"),
    (r"labou?r", "Labour Day"),
    (r"independence", "Independence Day"),
    (r"iqbal", "Iqbal Day"),
    (r"ashura|muharram|moharram", "Ashura"),
    (r"fitr", "Eid-ul-Fitr"),
    (r"adha|azha", "Eid-ul-Azha"),
    (r"love for the prophet|ishq", "Youm-e-Ishq-e-Rasool"),
    (r"milad|mawlid|prophet", "Eid Milad-un-Nabi"),
    (r"quaid|jinnah", "Quaid-e-Azam Day"),
    (r"election", "General Election"),
    (r"benazir|bhutto", "Benazir Bhutto martyrdom day"),
    (r"ishq", "Youm-e-Ishq-e-Rasool"),
    (r"takbeer", "Youm-e-Takbeer"),
]

lib, out = map(csv_path, sys.argv[1:3])
versions = collections.defaultdict(set)
for r in csv.DictReader(open(lib, encoding="utf8")):
    versions[r["label"]].add(r["version"])
with open(out, "w", newline="", encoding="utf8") as f:
    w = csv.writer(f)
    w.writerow(["library_label", "holiday", "releases_using_label", "approved_by_owner"])
    for label in sorted(versions):
        guess = next((h for p, h in PROPOSE if re.search(p, label, re.I)), "")
        w.writerow([label, guess, len(versions[label]), ""])
print(f"{len(versions)} distinct labels written; mapping column is a proposal until approved")
