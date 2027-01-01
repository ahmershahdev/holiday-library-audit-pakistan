"""Fetch every holiday circular found by independent_search.py, store it, and check for a public archive capture.

Usage: python fetch_independent.py HITS_CSV RAW_DIR OUT_CSV

For each circular: downloads the live page, records its SHA-256, extracts the declaring sentence, and asks the Wayback
Machine availability API for a capture of the live URL or of the old-format URL (/bprd/YYYY/CLn.htm). Protocol v1 keeps
live-only notices pending until a public capture is verified, so `archive_url` decides eligibility later.
"""
import csv
import gzip
import hashlib
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request

from audit_paths import child, csv_path, raw_dir

UA = {"User-Agent": "Mozilla/5.0 (research script)", "Accept-Encoding": "identity"}


def get(url):
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                b = r.read()
                return gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b
        except Exception:
            time.sleep(5 * (i + 1))
    return b""


def closest(url):
    b = get("https://archive.org/wayback/available?url=" + urllib.parse.quote(url, safe=""))
    try:
        s = json.loads(b)["archived_snapshots"]["closest"]
        return s["url"] if s.get("available") and s.get("status") == "200" else ""
    except Exception:
        return ""


def text_of(b):
    t = b.decode("utf8", "replace")
    t = re.sub(r"(?is)<(script|style).*?</\1>", "", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"\s+", " ", t)


def main():
    hits, raw, out = csv_path(sys.argv[1]), raw_dir(sys.argv[2]), csv_path(sys.argv[3])
    raw.mkdir(parents=True, exist_ok=True)
    rows = []
    for h in csv.DictReader(open(hits, encoding="utf8")):
        if "Circular Letter" not in h["number"]:
            continue
        m = re.search(r"No\.?\s*(\d+) of (\d{4})", h["number"])
        n, y = (int(m.group(1)), m.group(2)) if m else (None, h["year"])
        b = get(h["url"])
        sha = hashlib.sha256(b).hexdigest() if b else ""
        if b:
            child(raw, sha[:12] + ".html").write_bytes(b)
        t = text_of(b) if b else ""
        s = re.search(r"(remain closed|closed|holiday).{0,380}", t[t.find("Dear"):] if "Dear" in t else t, re.I)
        arch = closest(h["url"])
        if not arch and n is not None:
            for old in (f"www.sbp.org.pk/bprd/{y}/CL{n}.htm", f"www.sbp.org.pk/bprd/{y}/CL{n:02d}.htm"):
                arch = closest(old)
                if arch:
                    break
        rows.append([h["year"], h["number"], h["date"], h["title"], h["url"], sha, arch,
                     (s.group(0) if s else "")[:400]])
        print(h["year"], n, "archived" if arch else "LIVE ONLY", flush=True)
    with open(out, "w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["year", "number", "date", "title", "live_url", "live_sha256", "archive_url", "declaring_text"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
