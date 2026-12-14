"""Pakistan accuracy of date-holidays and Jollyday with the frozen comparison (amendment 2026-12-14).

Usage: python scripts/crosslib/pk_accuracy.py
Builds, for each library, the inputs that scripts/compare.py expects (PK rows of public type only, one release with its
publication time, the library's rows of results/label_map_crosslib.csv) and runs compare.py unchanged into
results/crosslib/pk/<library>/. The python holidays v0.110 result is already in results/comparison (follow-up).
"""
import csv
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
X = ROOT / "results" / "crosslib"
LIBS = {  # library: (extract file, public type, release version, first publication UTC and where it was read)
    "date-holidays": ("library_dateholidays.csv", "public", "4.0.1", "2026-12-05T19:02:10.586Z"),  # npm registry time
    "jollyday": ("library_jollyday.csv", "PUBLIC_HOLIDAY", "2.25.0", "2026-12-08T10:55:24Z"),  # Maven Central Last-Modified
}


def main():
    lmap = list(csv.DictReader(open(ROOT / "results" / "label_map_crosslib.csv", encoding="utf8")))
    for lib, (fname, ptype, ver, utc) in LIBS.items():
        out = X / "pk" / lib
        inp = out / "inputs"
        inp.mkdir(parents=True, exist_ok=True)
        rows = [r for r in csv.DictReader(open(X / fname, encoding="utf8")) if r["country"] == "PK"]
        kept = [r for r in rows if r["type"] == ptype]
        bad = {r["version"] for r in kept} - {ver}
        if bad:
            raise SystemExit(f"{lib}: extract has versions {bad}, expected {ver}")
        with open(inp / "library.csv", "w", newline="", encoding="utf8") as f:
            w = csv.writer(f)
            w.writerow(["version", "year", "date", "label"])
            w.writerows([ver, r["year"], r["date"], r["label"]] for r in kept)
        with open(inp / "releases.csv", "w", newline="", encoding="utf8") as f:
            w = csv.writer(f)
            w.writerow(["version", "first_upload_utc", "status"])
            w.writerow([ver, utc, "ok"])
        with open(inp / "label_map.csv", "w", newline="", encoding="utf8") as f:
            w = csv.writer(f)
            w.writerow(["library_label", "holiday", "releases_using_label", "approved_by_owner"])
            w.writerows([m["library_label"], m["holiday"], 1, m["approved_by_owner"]] for m in lmap if m["library"] == lib)
        subprocess.run([sys.executable, str(ROOT / "scripts" / "compare.py"), str(ROOT / "results" / "notice_dates.csv"),
                        str(inp / "library.csv"), str(inp / "releases.csv"), str(inp / "label_map.csv"), str(out)],
                       check=True)
        print(f"{lib} {ver}: {len(kept)} of {len(rows)} PK rows are public type")


if __name__ == "__main__":
    main()
