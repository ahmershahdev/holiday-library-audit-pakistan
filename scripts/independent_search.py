"""Independent search of State Bank of Pakistan BPRD circular letters, 2007-2026 (protocol v1, "Ground truth").

Usage: python independent_search.py OUT_CSV

For each year, pages through the live BPRD circular search (the old /bprd/YYYY/index.htm pages now redirect there) and
lists every circular letter in the "Bank and Public Holidays" category or whose title mentions a holiday or closure. It does not use the library's citations. The
caller then flags which hits the library cited (same document, any URL) and reads the new ones.
"""
import csv
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request

from audit_paths import csv_path

UA = {"User-Agent": "Mozilla/5.0 (research script)"}
KEY = re.compile(r"holiday|closed|closure|bank holiday", re.I)


def get(url, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return r.read().decode("utf8", "replace"), r.geturl()
        except Exception as e:
            err = e
            time.sleep(5 * (i + 1))
    return None, repr(err)


def wayback(url):
    q = "https://archive.org/wayback/available?url=" + urllib.parse.quote(url)
    body, _ = get(q)
    try:
        snap = json.loads(body)["archived_snapshots"]["closest"]
        return snap["url"] if snap.get("available") else None
    except Exception:
        return None


SEARCH = ("https://www.sbp.org.pk/circulars/search-result/search_doc=&department=BPRD&category="
          "&circular-type=&circular_start_date={y}-01-01&circular_end_date={y}-12-31/P{off}")
BOX = re.compile(r'<div class="publication-box-new">(.*?)</div>\s*(?=<div class="publication-box-new">|$)', re.S)


def records(page):
    for m in re.finditer(r'<div class="publication-box-new">(.*?)(?=<div class="publication-box-new">|<footer|$)', page, re.S):
        box = m.group(1)
        link = re.search(r'<h4[^>]*>\s*<a href="([^"]+)">(.*?)</a>', box, re.S)
        if not link:
            continue
        num = re.search(r'<p class="mb-3 date">(.*?)</p>', box, re.S)
        date = re.search(r'<p class="date">\s*([A-Z][a-z]+ \d{1,2} \d{4})', box)
        cat = re.search(r'<span class="cat">(.*?)</span>', box, re.S)
        clean = lambda x: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip() if x else ""
        yield (link.group(1), clean(link.group(2)), clean(num.group(1) if num else ""),
               date.group(1) if date else "", clean(cat.group(1) if cat else ""))


def main():
    out = csv_path(sys.argv[1])
    rows = []
    for y in range(2007, 2027):
        seen, off, total = set(), 0, 0
        while True:
            page, where = get(SEARCH.format(y=y, off=off))
            recs = list(records(page or ""))
            new = [r for r in recs if r[0] not in seen]
            if not new:
                break
            for r in new:
                seen.add(r[0])
                total += 1
                if "holiday" in r[4].lower() or KEY.search(r[1]):
                    rows.append([y, *r])
            off += 30
        print(y, "records:", total, "holiday items:", sum(1 for r in rows if r[0] == y), flush=True)
    with open(out, "w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["year", "url", "title", "number", "date", "category"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
