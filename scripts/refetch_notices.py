"""Download again every notice listed in results/pakistan_notices.csv and check it against the recorded SHA-256.

Usage: python refetch_notices.py NOTICES_CSV RAW_DIR OUT_CSV
Files are saved as RAW_DIR/<first 12 hex of the recorded hash>.<ext>. A mismatch is recorded, never overwritten silently.

Amendment 2026-12-12: Wayback wrapper pages change over time (the toolbar is re-rendered), so the 2026-12-11 hashes of
HTML wrapper pages cannot be reproduced. The script also fetches the archive's original bytes (the `id_` form of each
capture) and records their SHA-256 as `original_sha256`; that hash is reproducible and is the one used from now on.
"""
import csv
import hashlib
import pathlib
import re
import sys
import time
import urllib.request

from audit_paths import child, csv_path, raw_dir

src, raw, out = csv_path(sys.argv[1]), raw_dir(sys.argv[2]), csv_path(sys.argv[3])
raw.mkdir(parents=True, exist_ok=True)
rows = list(csv.DictReader(src.open(encoding="utf8")))
with out.open("w", newline="", encoding="utf8") as f:
    w = csv.writer(f)
    w.writerow(["url", "recorded_sha256", "fetched_sha256", "match", "file", "original_url", "original_sha256", "original_file"])
    for r in rows:
        url, want = r["url"], r["sha256"]
        name = r["raw_file"] or (want[:12] + ".bin")
        path = child(raw, name)
        body = path.read_bytes() if path.exists() else b""
        if hashlib.sha256(body).hexdigest() != want:
            body = b""
            direct = re.sub(r"(/web/\d+)/", r"\1id_/", url, count=1) if url.lower().endswith(".pdf") else url
            for attempt in range(3):
                try:
                    req = urllib.request.Request(direct, headers={"User-Agent": "Mozilla/5.0 (research script)"})
                    with urllib.request.urlopen(req, timeout=90) as resp:
                        body = resp.read()
                    break
                except Exception:
                    time.sleep(10 * (attempt + 1))
            if body:
                path.write_bytes(body)
        got = hashlib.sha256(body).hexdigest() if body else ""
        orig = re.sub(r"(/web/\d+)/", r"\1id_/", url, count=1) if "web.archive.org" in url else url
        ob = b""
        for attempt in range(3):
            try:
                req = urllib.request.Request(orig, headers={"User-Agent": "Mozilla/5.0 (research script)"})
                with urllib.request.urlopen(req, timeout=90) as resp:
                    ob = resp.read()
                break
            except Exception:
                time.sleep(10 * (attempt + 1))
        osha = hashlib.sha256(ob).hexdigest() if ob else ""
        oname = ""
        if ob:
            oname = osha[:12] + pathlib.Path(name).suffix
            original = child(raw, "original")
            original.mkdir(exist_ok=True)
            child(original, oname).write_bytes(ob)
        w.writerow([url, want, got, got == want, name, orig, osha, oname])
        print(("ok  " if got == want else "DIFF") + " " + url[-70:], flush=True)
