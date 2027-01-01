"""Install each stable `holidays` release in scope and record its Pakistan holidays for 2007-2026.

Usage: python extract_releases.py data/envs OUT_DIR [VERSION ...]

Follows protocol v1, "Releases": stable PyPI releases v0.19 to v0.110 inclusive, one isolated install per release,
default national calendar, no subdivision, default observed behaviour, original labels kept.

Writes to OUT_DIR:
  releases.csv          version, first upload time (UTC), artifact file and SHA-256, Python, dependencies, status
  library_holidays.csv  version, year, date, label (one row per holiday-date pair, labels split as the library lists them)

Blinding: this script prints only counts and failures. Do not open library_holidays.csv until the source table has been
approved and its SHA-256 recorded (protocol v1, "Before running the comparison").
"""
import csv
import json
import subprocess
import sys
import urllib.request

from packaging.version import Version

from audit_paths import ROOT, child, results_dir, within

PY = "3.12"  # old releases predate Python 3.14; 3.12 is the newest interpreter installed here that they all target
YEARS = range(2007, 2027)
LO, HI = Version("0.19"), Version("0.110")

DUMP = r'''
import json, sys, importlib.metadata as md
import holidays
cls = getattr(holidays, "Pakistan", None) or getattr(holidays, "PK")
h = cls(years=range(2007, 2027))
rows = []
for d in sorted(h):
    names = h.get_list(d) if hasattr(h, "get_list") else [h[d]]
    for n in dict.fromkeys(names):
        rows.append([d.year, d.isoformat(), n])
deps = sorted(f"{x.metadata['Name']}=={x.version}" for x in md.distributions())
json.dump({"rows": rows, "deps": deps, "python": sys.version.split()[0]}, sys.stdout)
'''


def releases():
    with urllib.request.urlopen("https://pypi.org/pypi/holidays/json", timeout=60) as r:
        data = json.load(r)
    out = []
    for v, files in data["releases"].items():
        try:
            V = Version(v)
        except Exception:
            continue
        if V.is_prerelease or not (LO <= V <= HI) or not files or all(f.get("yanked") for f in files):
            continue
        files = [f for f in files if not f.get("yanked")]
        first = min(f["upload_time_iso_8601"] for f in files)
        wheel = next((f for f in files if f["packagetype"] == "bdist_wheel"), files[0])
        out.append((V, v, first, wheel["filename"], wheel["digests"]["sha256"]))
    return sorted(out)


def main():
    work = ROOT / "data" / "envs"
    if within(sys.argv[1], work) != work:
        raise ValueError("Release environments must use data/envs")
    out = results_dir(sys.argv[2])
    only = set(sys.argv[3:])
    work.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    rel_rows, hol_rows = [], []
    for _, v, first, fname, sha in releases():
        if only and v not in only:
            continue
        env = child(work, f"v{v}")
        status, py, deps = "ok", "", ""
        try:
            create = not env.exists()
            if create:
                subprocess.run(["uv", "venv", "--python", PY, "--quiet", "--", str(env)], check=True)
            interpreter = child(child(env, "Scripts"), "python.exe")
            if create:
                subprocess.run(["uv", "pip", "install", "--quiet", "--python", str(interpreter),
                                f"holidays=={v}"], check=True, capture_output=True, text=True)
            res = subprocess.run([str(interpreter), "-I", "-c", DUMP],
                                 capture_output=True, text=True, timeout=300)
            if res.returncode:
                status = "extract_failed: " + res.stderr.strip().splitlines()[-1][:200]
            else:
                d = json.loads(res.stdout)
                py, deps = d["python"], " ".join(d["deps"])
                hol_rows += [[v, *r] for r in d["rows"]]
        except subprocess.CalledProcessError as e:
            status = "install_failed: " + ((e.stderr or "").strip().splitlines() or [""])[-1][:200]
        rel_rows.append([v, first, fname, sha, py, deps, status])
        print(v, status if status != "ok" else "ok", flush=True)
    with child(out, "releases.csv").open("w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["version", "first_upload_utc", "artifact", "artifact_sha256", "python", "dependencies", "status"])
        w.writerows(rel_rows)
    with child(out, "library_holidays.csv").open("w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["version", "year", "date", "label"])
        w.writerows(hol_rows)
    ok = sum(r[-1] == "ok" for r in rel_rows)
    print(f"{ok}/{len(rel_rows)} releases extracted; {len(hol_rows)} holiday rows written (not shown)")


if __name__ == "__main__":
    main()
