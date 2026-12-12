"""Attribute the v0.106 -> v0.107 changes to the author's pull requests by installing the library at each merge commit.

Usage: python attribute_prs.py   (needs uv and network). Writes results/extra/pr_attribution.csv.
"""
import csv, json, pathlib, subprocess, sys, collections
ROOT = pathlib.Path(__file__).resolve().parent.parent
ENV = ROOT / "data" / "envs_pr"
COMMITS = [("before #3903", sys.argv[1]), ("#3903", "287e59661a7dc8b3642da91a091bdf4049257efc"),
           ("#3913", "a5f4f6e178e102adb0b0857c3a7aabf1e650ca56"), ("#3929", "766854948c3b547d1215bb4968f27d988fca59c6")]
DUMP = ("import holidays,json;h=holidays.Pakistan(years=range(2007,2027));"
        "print(json.dumps(sorted([[str(d),n] for d,n in h.items()])))")
lmap = {r["library_label"]: r["holiday"] for r in csv.DictReader(open(ROOT / "results" / "label_map.csv", encoding="utf8"))}
# Installs from git have no compiled translations, so labels appear in the source language. Only #3929 adds one that the
# label map (built from wheels) lacks; map it to the same holiday (checked 2026-12-12).
lmap.setdefault("Youm-e-Ishq-e-Rasool", "Youm-e-Ishq-e-Rasool")
pairs = [p for p in csv.DictReader(open(ROOT / "results" / "comparison" / "pairs.csv", encoding="utf8")) if p["version"] == "0.106"]
official = {(p["holiday"], p["year"]): set(p["official"].split(";")) for p in pairs}
res = {}
for tag, sha in COMMITS:
    d = ENV / sha[:10]
    if not (d / "Scripts" / "python.exe").exists():
        subprocess.run(["uv", "venv", "-q", "-p", "3.12", str(d)], check=True)
        subprocess.run(["uv", "pip", "install", "-q", "-p", str(d / "Scripts" / "python.exe"),
                        f"holidays @ git+https://github.com/vacanza/holidays@{sha}"], check=True)
    out = subprocess.run([str(d / "Scripts" / "python.exe"), "-c", DUMP], capture_output=True, text=True, check=True).stdout
    lib = collections.defaultdict(set)
    for day, names in json.loads(out):
        for n in names.split("; "):
            h = lmap.get(n)
            if h:
                lib[(h, day[:4])].add(day)
    res[tag] = {k: lib.get(k, set()) == v for k, v in official.items()}
    print(tag, sum(res[tag].values()), "of", len(official), "holiday-years exact", flush=True)
rows = []
tags = [t for t, _ in COMMITS]
for a, b in zip(tags, tags[1:]):
    fixed = sorted(k for k in official if not res[a][k] and res[b][k])
    broke = sorted(k for k in official if res[a][k] and not res[b][k])
    rows.append([b, len(fixed), len(broke), "; ".join(f"{h} {y}" for h, y in fixed)])
with open(ROOT / "results" / "extra" / "pr_attribution.csv", "w", newline="", encoding="utf8") as f:
    w = csv.writer(f); w.writerow(["pull_request", "holiday_years_fixed", "holiday_years_broken", "fixed"]); w.writerows(rows)
for r in rows: print(r[:3])
