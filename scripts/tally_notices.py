"""Sort the fetched Pakistan notices by what their wording can prove, and count them by year.

Usage: python tally_notices.py RAW_DIR NOTICES_CSV CONFIRMATIONS_CSV CLASSES_CSV TALLY_CSV
       python tally_notices.py --from-classes CLASSES_CSV CONFIRMATIONS_CSV TALLY_CSV
The second form refreshes Class B status and coverage from existing classifications when raw notices are unavailable.
RAW_DIR is the folder written by fetch_notices.py. CONFIRMATIONS_CSV is filled by hand: one row per class B notice
checked against a final government notice. Only confirmed rows count in coverage. Classes follow protocol.md, "When a State Bank circular counts":
  A        State Bank notice that says the Government or Election Commission declared or notified the holiday
           (a notice naming a city or province goes to "check": class A must be nationwide)
  B        State Bank notice headed "public holiday" that does not say who declared it
  cabinet  a Cabinet Division notice
  check    the script cannot decide (scanned PDF, missing text, bank holiday wording); a person must read it
  other    not a notice from an issuing body (Pakistan Stock Exchange, Cabinet Division index page)
Counts are notices, not holidays: one notice can cover several days. No holiday dates are extracted and nothing is compared with a library. A person must confirm every class.
"""
import collections
import csv
import html
import pathlib
import re
import sys

from pypdf import PdfReader

LOCAL = re.compile(r"Islamabad|Rawalpindi|Karachi|Lahore|Punjab|Sindh|Balochistan|Khyber|Gilgit|Azad", re.I)
DECLARED = re.compile(r"(declared|notified)\s+by\s+(the\s+)?(Government|Election Commission)|Government Notification", re.I)


def text_of(path):
    if path.suffix == ".pdf":
        t = " ".join(p.extract_text() or "" for p in PdfReader(path).pages)
    else:
        t = path.read_text(encoding="utf8", errors="replace")
        t = re.sub(r"(?is)<(script|style).*?</\1>", " ", t)
        t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"\s+", " ", t)


def classify(url, t):
    if "psx.com.pk" in url or "cabinet.gov.pk/Detail" in url:
        return "other"
    if "cabinet.gov.pk" in url:
        return "cabinet"
    start = re.search(r"remain closed|remain close|shall remain closed", t, re.I)
    if not start or re.search(r"bank holiday", t, re.I):
        return "check"
    if not re.search(r"p\s*u\s*b\s*l\s*i\s*c\s+h\s*o\s*l\s*i\s*d\s*a\s*y", t, re.I):
        return "check"
    # the body ends at the sign-off; 700 characters is a fallback that stops before the site footer
    body = t[start.start():start.start() + 700]
    body = re.split(r"Yours|Sincerely|Encl", body, maxsplit=1, flags=re.I)[0] + (" Government Notification" if re.search(r"Encl\W+Government Notification", body, re.I) else "")
    if LOCAL.search(body):
        return "check"
    return "A" if DECLARED.search(body) else "B"


def year_of(url):
    # the last year in the original address, not the Wayback Machine capture date
    years = re.findall(r"(?<!\d)(20[0-2]\d)(?!\d)", url.split("/http", 1)[-1])
    if years:
        return years[-1]
    short = re.search(r"[-_](\d\d)\.pdf$|-\d+_(\d\d)\.pdf$", url)
    return "20" + (short.group(1) or short.group(2)) if short else ""


if sys.argv[1:2] == ["--from-classes"]:
    classes, confirm, tally = map(pathlib.Path, sys.argv[2:])
    with classes.open(encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f))
else:
    raw, src, confirm, classes, tally = map(pathlib.Path, sys.argv[1:])
    rows = []
    with src.open(encoding="utf8", newline="") as f:
        for source in csv.DictReader(f):
            url = source["url"]
            kind = classify(url, text_of(raw / source["raw_file"]))
            rows.append({
                "year": year_of(url) if kind != "other" else "",
                "class": kind,
                "url": url,
                "sha256": source["sha256"],
            })

with confirm.open(encoding="utf8", newline="") as f:
    status = {row["notice_url"]: row["status"] for row in csv.DictReader(f)}
for row in rows:
    if row["class"] in {"B", "B_confirmed", "B_open"}:
        row["class"] = "B_confirmed" if status.get(row["url"]) == "confirmed" else "B_open"
rows.sort(key=lambda r: (r["year"], r["url"].split("/http", 1)[-1]))
with classes.open("w", newline="", encoding="utf8") as f:
    w = csv.DictWriter(f, ["year", "class", "url", "sha256"])
    w.writeheader()
    w.writerows(rows)
count = collections.Counter((r["year"], r["class"]) for r in rows)
kinds = ["A", "B_confirmed", "cabinet", "B_open", "check"]  # the first three are usable
with tally.open("w", newline="", encoding="utf8") as f:
    w = csv.writer(f)
    w.writerow(["year", *kinds, "usable", "total"])
    for y in range(2007, 2027):
        n = [count[(str(y), k)] for k in kinds]
        w.writerow([y, *n, sum(n[:3]), sum(n)])
    n = [sum(v for (y, k), v in count.items() if k == kind) for kind in kinds]
    w.writerow(["all", *n, sum(n[:3]), sum(n)])
print(tally.read_text(), "other:", sum(r["class"] == "other" for r in rows))
