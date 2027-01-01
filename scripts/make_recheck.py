"""Build the blind re-entry package for the second checker (protocol v1, "Ground truth"; amendment 2026-12-12).

Usage: python make_recheck.py SOURCE_CSV PACKAGE_DIR [SEED]
Choose a new directory under data/packages/ to protect existing forms.

Draws a seeded random 20% of notice records (rounded up), copies only their source documents into PACKAGE_DIR under
neutral names, and writes an empty entry form plus the entry rules. Nothing from SOURCE_CSV except the document file and
its URL goes into the package. The sample key (record id <-> package id) is written next to SOURCE_CSV, not into the
package.
"""
import csv
import math
import random
import shutil
import sys

from audit_paths import PACKAGES, ROOT, child, csv_path, raw_dir, within

RULES = """# Entry rules (read fully before starting)

You are the second, independent coder for a study of Pakistan's national public holidays. For each document listed in
`form.csv`, read the document in `docs/` and fill in the empty columns. Work only from the document. Do not search the
web, do not open any file outside this folder, and do not use your own knowledge of holiday dates.

Columns to fill:

- `issuer`: who issued the document (e.g. State Bank of Pakistan, Cabinet Division, Ministry of Interior).
- `notice_no`: the number printed on the document (e.g. "BPRD Circular Letter No. 14 of 2022").
- `issue_date`: the date printed on the document, YYYY-MM-DD.
- `holiday`: the occasion named, in plain English (e.g. Eid-ul-Fitr, Ashura, Pakistan Day). If the document names two
  occasions on different days, write both separated by " | " and give the dates for each in the same order.
- `declared_dates`: every calendar day the document declares closed or a holiday, YYYY-MM-DD separated by ";". Include
  weekend days only if the document names them. Do not include days declared as working days.
- `class`: A if the document says the Government of Pakistan or the Election Commission declared/notified the holiday
  (or encloses that notification); B if it calls the day a public holiday without naming who declared it; C if it is a
  bank holiday or a closure for public dealing only; F if it is itself a federal government notice (Cabinet Division,
  Interior Ministry).
- `scope`: national, or describe the limit (e.g. "six-day workweek offices only", "half day", "banks only").
- `notes`: anything unclear, e.g. a date you could not read.

When done, save `form.csv` in place (UTF-8, same columns) and write one line in `done.txt` with the number of rows filled.
"""


def main():
    src = csv_path(sys.argv[1])
    pkg = within(sys.argv[2], *PACKAGES)
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 20261212
    with src.open(encoding="utf8") as source:
        rows = [r for r in csv.DictReader(source)
                if r["status"] in ("eligible", "unknown", "superseded", "excluded_scope")]
    docs = {}
    for r in rows:  # one document can hold several records; sample documents' records together by record id
        docs.setdefault(r["record"], r)
    ids = sorted(docs)
    mode = sys.argv[4] if len(sys.argv) > 4 else "sample20"
    keyname = "recheck_key.csv"
    if mode == "rest":  # every record not in the 20% sample (full AI re-check, added 2026-12-12)
        with child(src.parent, "recheck_key.csv").open(encoding="utf8") as previous:
            done = {r[1] for r in csv.reader(previous)}
        sample = [i for i in ids if i not in done]
        k, keyname = len(sample), "recheck_key_rest.csv"
    elif mode.startswith("human"):  # small seeded sample for a human checker, e.g. human25
        k = int(mode[5:])
        sample = sorted(random.Random(seed).sample(ids, k))
        keyname = "recheck_key_human.csv"
    else:
        k = math.ceil(0.2 * len(ids))
        sample = sorted(random.Random(seed).sample(ids, k))
    pkg.mkdir(parents=True, exist_ok=False)
    (pkg / "docs").mkdir()
    key, form = [], []
    for n, rid in enumerate(sample, 1):
        r = docs[rid]
        path = raw_dir(ROOT / r["local_file"])
        pid = f"D{n:03d}"
        name = pid + path.suffix
        shutil.copyfile(path, pkg / "docs" / name)
        key.append([pid, rid, r["local_file"]])
        form.append([pid, "docs/" + name, r["archive_original_url"], "", "", "", "", "", "", "", ""])
    with open(pkg / "form.csv", "w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["doc_id", "file", "source_url", "issuer", "notice_no", "issue_date", "holiday", "declared_dates",
                    "class", "scope", "notes"])
        w.writerows(form)
    (pkg / "RULES.md").write_text(RULES, encoding="utf8")
    with open(child(src.parent, keyname), "w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["doc_id", "record", "local_file"])
        w.writerows(key)
    print(f"seed {seed}: {k} of {len(ids)} records sampled into {pkg}")


if __name__ == "__main__":
    main()
