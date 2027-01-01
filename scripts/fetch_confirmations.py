"""Download the candidate government notices that may confirm class B State Bank circulars.

Usage: python fetch_confirmations.py CANDIDATES_CSV RAW_DIR OUTPUT_CSV
Reads candidate_url from CANDIDATES_CSV (Wayback Machine addresses), saves each file to RAW_DIR (kept out of git) and
records status, type, size and SHA-256. A download is not a confirmation: a person reads each file and fills
class_b_confirmations.csv.
"""
import csv
import hashlib
import re
import sys
import time
import urllib.request

from audit_paths import child, csv_path, raw_dir

src, raw, out = csv_path(sys.argv[1]), raw_dir(sys.argv[2]), csv_path(sys.argv[3])
raw.mkdir(parents=True, exist_ok=True)
rows = [r for r in csv.DictReader(src.open(encoding="utf8")) if r["candidate_url"]]
with out.open("w", newline="", encoding="utf8") as f:
    w = csv.writer(f)
    w.writerow(["holiday", "candidate_url", "status", "type", "bytes", "sha256", "raw_file"])
    for r in rows:
        url = r["candidate_url"]
        # "id_" asks the Wayback Machine for the original file instead of its wrapper page
        direct = re.sub(r"(/web/\d+)/", r"\1id_/", url, count=1)
        status, kind, body = "", "", b""
        for attempt in range(3):
            try:
                req = urllib.request.Request(direct, headers={"User-Agent": "Mozilla/5.0 (research script)"})
                with urllib.request.urlopen(req, timeout=90) as resp:
                    status, kind, body = resp.status, resp.headers.get_content_type(), resp.read()
                break
            except Exception as e:
                status = getattr(e, "code", type(e).__name__)
                if status == 404:
                    break
                time.sleep(10 * (attempt + 1))
        digest = hashlib.sha256(body).hexdigest() if body else ""
        ext = {b"%PDF": ".pdf", b"\xff\xd8\xff\xe0": ".jpg", b"\xff\xd8\xff\xe1": ".jpg", b"\x89PNG": ".png"}.get(body[:4], ".html")
        name = digest[:12] + ext if body else ""
        if body:
            child(raw, name).write_bytes(body)
        w.writerow([r["holiday"], url, status, kind, len(body), digest, name])
        f.flush()
        print(r["holiday"], status, kind, len(body), name, flush=True)
        time.sleep(2)
