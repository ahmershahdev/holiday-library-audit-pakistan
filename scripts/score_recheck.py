"""Compare the second checker's entries with the first entry, before any adjudication.

Usage: python score_recheck.py SOURCE_CSV KEY_CSV FILLED_FORM_CSV OUT_CSV

Reports exact date-set agreement per record (protocol v1), plus agreement on issue date and class. Every difference is
written to OUT_CSV for adjudication from the source document.
"""
import csv
import sys

from audit_paths import csv_path

src, keyf, formf, out = map(csv_path, sys.argv[1:5])
allrows = list(csv.DictReader(open(src, encoding="utf8")))
first = {r["record"]: r for r in allrows}
by_doc = {}
for r in allrows:  # one document can declare several holidays; compare the document's full date set
    by_doc.setdefault(r["original_sha256"], set()).update(r["declared_dates"].split(";"))
key = {r["doc_id"]: r["record"] for r in csv.DictReader(open(keyf, encoding="utf8"))}
rows, agree, n = [], {"dates": 0, "issue_date": 0, "class": 0}, 0
for f in csv.DictReader(open(formf, encoding="utf8")):
    rec = first[key[f["doc_id"]]]
    n += 1
    a = by_doc[rec["original_sha256"]]
    b = {d.strip() for d in f["declared_dates"].replace("|", ";").split(";") if d.strip()}
    cls_first = "F" if rec["class"] == "cabinet" else rec["class"].split("_")[0]
    same = {"dates": a == b, "issue_date": rec["issue_date"] == f["issue_date"].strip(),
            "class": cls_first == f["class"].strip().upper()}
    for k, v in same.items():
        agree[k] += v
    rows.append([f["doc_id"], rec["record"], rec["holiday"], f["holiday"], ";".join(sorted(a)), ";".join(sorted(b)),
                 same["dates"], rec["issue_date"], f["issue_date"], same["issue_date"], cls_first, f["class"],
                 same["class"], f["scope"], f["notes"]])
with open(out, "w", newline="", encoding="utf8") as fh:
    w = csv.writer(fh)
    w.writerow(["doc_id", "record", "holiday_first", "holiday_second", "dates_first", "dates_second", "dates_agree",
                "issue_first", "issue_second", "issue_agree", "class_first", "class_second", "class_agree",
                "scope_second", "notes_second"])
    w.writerows(rows)
for k, v in agree.items():
    print(f"{k}: {v}/{n} agree ({100 * v / n:.1f}%)")
