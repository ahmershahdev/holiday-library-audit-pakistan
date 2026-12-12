"""Extra tables asked for by the reviews (results/review*_codex_2026-12-12.md). Writes results/extra/*.csv.

1. episodes_by_release.csv  episodes opened and closed at each release (primary and follow-up)
2. timing_by_occasion.csv   exact agreement cross-tabulated by occasion type x notice timing x release-year position
3. s3_same_years.csv        primary score on the S3 holiday-years, with the primary (full) date sets and with S3's
4. coverage.csv             holiday-years by year: eligible, unknown-only; plus the reason for each unknown
5. transitions.csv          per holiday-year change between v0.106 and v0.107 (fixed, broken, still wrong)
"""
import collections
import csv
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
R = ROOT / "results"
OUT = R / "extra"
OUT.mkdir(exist_ok=True)


def rows(p):
    return list(csv.DictReader(open(p, encoding="utf8")))


def write(name, header, data):
    with open(OUT / name, "w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(data)


vkey = lambda v: tuple(map(int, v.split(".")))
pairs = rows(R / "comparison" / "pairs.csv")
eps = rows(R / "comparison" / "episodes.csv")

# 1
opened = collections.Counter((e["analysis"], e["start_version"]) for e in eps)
closed = collections.Counter((e["analysis"], e["end_version"]) for e in eps if e["outcome"] == "fixed")
vers = sorted({p["version"] for p in pairs}, key=vkey)
write("episodes_by_release.csv", ["analysis", "version", "opened", "closed"],
      [[a, v, opened[(a, v)], closed[(a, v)]] for a in ("primary", "follow-up") for v in vers
       if opened[(a, v)] or closed[(a, v)]])

# 2
ct = collections.defaultdict(lambda: [0, 0])
for p in pairs:
    k = (p["analysis"], p["occasion_type"], "before" if p["before_final_notice"] == "True" else "after", p["timing"])
    ct[k][0] += 1
    ct[k][1] += p["exact"] == "True"
write("timing_by_occasion.csv", ["analysis", "occasion", "notice", "timing", "pairs", "exact", "exact_pct"],
      [[*k, n, e, f"{100 * e / n:.1f}"] for k, (n, e) in sorted(ct.items())])

# 3
s3 = rows(R / "sensitivity" / "S3_uncited_only" / "pairs.csv")
s3k = {(p["holiday"], p["year"]) for p in s3 if p["analysis"] == "primary"}
prim = [p for p in pairs if p["analysis"] == "primary" and (p["holiday"], p["year"]) in s3k]
s3p = [p for p in s3 if p["analysis"] == "primary"]
write("s3_same_years.csv", ["date_sets", "holiday_years", "pairs", "exact", "exact_pct"],
      [["primary (all evidence)", len(s3k), len(prim), sum(p["exact"] == "True" for p in prim),
        f"{100 * sum(p['exact'] == 'True' for p in prim) / len(prim):.1f}"],
       ["S3 (uncited evidence only)", len(s3k), len(s3p), sum(p["exact"] == "True" for p in s3p),
        f"{100 * sum(p['exact'] == 'True' for p in s3p) / len(s3p):.1f}"]])

# 4
nd = rows(R / "notice_dates.csv")
g = collections.defaultdict(list)
for r in nd:
    g[(r["holiday"], int(r["year"]))].append(r)
cov = collections.defaultdict(lambda: [0, 0, []])
for (h, y), rs in g.items():
    st = {r["status"] for r in rs}
    if "eligible" in st:
        cov[y][0] += 1
    elif "unknown" in st:
        cov[y][1] += 1
        cov[y][2].append(f"{h}: " + "; ".join(sorted({r['note'] or r['class'] for r in rs if r['status'] == 'unknown'}))[:120])
write("coverage.csv", ["year", "eligible_holiday_years", "unknown_holiday_years", "unknown_reasons"],
      [[y, *cov[y][:2], " | ".join(cov[y][2])] for y in sorted(cov)])

# 5
by = {(p["version"], p["holiday"], p["year"]): p for p in pairs}
tr = collections.Counter()
det = []
for (v, h, y), p in by.items():
    if v != "0.106":
        continue
    q = by.get(("0.107", h, y))
    if not q:
        continue
    a, b = p["exact"] == "True", q["exact"] == "True"
    k = {(True, True): "right in both", (False, True): "fixed", (True, False): "broken", (False, False): "wrong in both"}[(a, b)]
    tr[k] += 1
    if k != "right in both":
        det.append([h, y, k, p["library"], q["library"], p["official"]])
write("transitions.csv", ["holiday", "year", "change", "v0.106", "v0.107", "official"], sorted(det, key=lambda r: (r[1], r[0])))
write("transitions_summary.csv", ["change", "holiday_years"], sorted(tr.items()))
print("extra tables written:", sorted(x.name for x in OUT.iterdir()))
print(dict(tr))
