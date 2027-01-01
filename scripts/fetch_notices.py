"""Open every official Pakistan link cited in the holidays library and record what it returns.

Usage: python fetch_notices.py PATH_TO_HOLIDAYS_REPO RAW_DIR OUTPUT_CSV
A .pdf link that does not return a PDF is marked not_a_pdf. Raw pages go to RAW_DIR (kept out of git). A 200 only means the page opened, not that its dates were checked.
"""
import csv
import hashlib
import html
import pathlib
import re
import sys
import time
import urllib.request

from audit_paths import child, csv_path, raw_dir

repo, raw, out = pathlib.Path(sys.argv[1]), raw_dir(sys.argv[2]), csv_path(sys.argv[3])
raw.mkdir(parents=True, exist_ok=True)
text = (repo / "holidays" / "countries" / "pakistan.py").read_text(encoding="utf8")
urls = {u.rstrip(")>.,") for u in re.findall(r"https?://[^\s\"]+", text)}
urls = sorted(u for u in urls if re.search(r"sbp\.org\.pk|cabinet\.gov\.pk|psx\.com\.pk", u))
with out.open("w", newline="", encoding="utf8") as f:
    w = csv.writer(f)
    w.writerow(["url", "status", "type", "bytes", "sha256", "mentions_holiday", "raw_file"])
    for url in urls:
        status, kind, body = "", "", b""
        for attempt in range(3):
            try:
                # "id_" asks the Wayback Machine for the original file instead of its wrapper page
                direct = re.sub(r"(/web/\d+)/", r"\1id_/", url, count=1) if url.lower().endswith(".pdf") else url
                req = urllib.request.Request(direct, headers={"User-Agent": "Mozilla/5.0 (research script)"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    status, kind, body = r.status, r.headers.get_content_type(), r.read()
                break
            except Exception as e:
                status = getattr(e, "code", type(e).__name__)
                if status == 404:
                    break
                time.sleep(10 * (attempt + 1))
        if url.lower().endswith(".pdf") and body and body[:4] != b"%PDF":
            status = "not_a_pdf"
        digest = hashlib.sha256(body).hexdigest() if body else ""
        name, hit = "", ""
        if body:
            name = digest[:12] + (".pdf" if body[:4] == b"%PDF" else ".html")
            child(raw, name).write_bytes(body)
            if name.endswith(".html"):
                plain = html.unescape(re.sub(r"<[^>]+>", " ", body.decode("utf8", "replace")))
                hit = bool(re.search(r"holiday|closed", plain, re.I))
        w.writerow([url, status, kind, len(body), digest, hit, name])
        f.flush()
        time.sleep(2)
