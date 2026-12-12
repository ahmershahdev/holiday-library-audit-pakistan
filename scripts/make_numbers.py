"""Write paper/numbers.tex: every number quoted in the paper text, as LaTeX macros, computed from results/.

Usage: python make_numbers.py   (run by reproduce.py after the comparison)
"""
import collections
import csv
import pathlib
import statistics

ROOT = pathlib.Path(__file__).resolve().parent.parent
R = ROOT / "results"
out = {}


def rows(p):
    return list(csv.DictReader(open(p, encoding="utf8")))


def acc(prefix, path):
    for r in rows(path):
        key = (r["analysis"], r["group"], r["value"])
        name = {"primary": "P", "follow-up": "F"}[r["analysis"]]
        part = {"all": "All", "occasion": r["value"].replace("-", "").capitalize(),
                "notice": {"before": "Before", "on_or_after": "After"}.get(r["value"], ""),
                "timing": r["value"].replace("-", "").capitalize()}[r["group"]]
        if r["group"] == "timing":
            part = "Timing" + part
        for col, tag in (("holiday_years", "N"), ("exact", "Exact"), ("exact_pct", "ExactPct"),
                         ("day_agreement_pct", "DayPct"), ("missing_days", "Missing"), ("extra_days", "Extra"),
                         ("wrong_date", "Wrong")):
            out[f"{prefix}{name}{part}{tag}"] = r[col]


# Source table
nd = rows(R / "notice_dates.csv")
st = collections.Counter(r["status"] for r in nd)
out["SrcRecords"] = len(nd)
out["SrcEligible"] = st["eligible"]
out["SrcUnknown"] = st["unknown"]
out["SrcClassC"] = st["excluded_class_C"]
out["SrcScope"] = st["excluded_scope"]
out["SrcSuperseded"] = st["superseded"]
out["SrcCitedOnly"] = sum(r["cited_by_library"] == "yes" and r["found_independently"] == "no" for r in nd)
out["SrcBoth"] = sum(r["cited_by_library"] == "yes" and r["found_independently"] == "yes" for r in nd)
out["SrcCited"] = sum(r["cited_by_library"] == "yes" for r in nd)
out["SrcIndepOnly"] = sum(r["cited_by_library"] == "no" and r["found_independently"] == "yes" for r in nd)
out["SrcFederal"] = sum(r["issuer"] != "State Bank of Pakistan" for r in nd)
conf = rows(R / "class_b_confirmations.csv")
out["ConfFound"] = sum(c["status"] == "confirmed" for c in conf)
out["ConfNotFound"] = sum(c["status"] == "not_found" for c in conf)

# Second coder
sc = rows(R / "recheck_scores.csv")
out["RecheckN"] = len(sc)
out["RecheckDates"] = sum(r["dates_agree"] == "True" for r in sc)
out["RecheckIssue"] = sum(r["issue_agree"] == "True" for r in sc)
out["RecheckClass"] = sum(r["class_agree"] == "True" for r in sc)

# Releases
rel = rows(R / "library" / "releases.csv")
out["Releases"] = len(rel)
import datetime as _d
_rd = {r["version"]: _d.datetime.fromisoformat(r["first_upload_utc"].replace("Z", "+00:00")) for r in rel}
out["GapOneOSixSeven"] = (_rd["0.107"].date() - _rd["0.106"].date()).days

# Accuracy, main and sensitivity
acc("", R / "comparison" / "accuracy.csv")
for tag, d in (("SOne", "S1_fitr2024_sixday"), ("SOneA", "S1a_prespecified"), ("STwo", "S2_unconfirmed_B"), ("SThree", "S3_uncited_only")):
    acc(tag, R / "sensitivity" / d / "accuracy.csv")

# Per-release exact agreement
def per_release(path):
    by = collections.defaultdict(list)
    for r in rows(path):
        by[r["version"]].append(r["exact"] == "True")
    return {v: (sum(x), len(x)) for v, x in by.items()}


pr = per_release(R / "comparison" / "pairs.csv")
for v, tag in (("0.105", "OneOFive"), ("0.106", "OneOSix"), ("0.107", "OneOSeven"), ("0.110", "OneTen")):
    out[f"Rel{tag}Exact"], out[f"Rel{tag}N"] = pr[v]
pr3 = per_release(R / "sensitivity" / "S3_uncited_only" / "pairs.csv")
for v, tag in (("0.105", "OneOFive"), ("0.107", "OneOSeven")):
    out[f"SThreeRel{tag}Exact"], out[f"SThreeRel{tag}N"] = pr3[v]

# Size of lunar errors in the primary releases: shift of the first library date against the first official date
import datetime as _dt
shift = collections.Counter()
for r in rows(R / "comparison" / "pairs.csv"):
    if r["analysis"] == "primary" and r["occasion_type"] == "lunar" and r["exact"] != "True":
        o = sorted(_dt.date.fromisoformat(d) for d in r["official"].split(";") if d)
        lib = sorted(_dt.date.fromisoformat(d) for d in r["library"].split(";") if d)
        shift["none" if not lib else (lib[0] - o[0]).days] += 1
out["LunarErrN"] = sum(shift.values())
out["LunarErrShiftOneTwo"] = sum(v for k, v in shift.items() if k in (-2, -1, 1, 2))
out["LunarErrSameStart"] = shift[0]

out["LunarErrShiftThreePlus"] = sum(v for k, v in shift.items() if isinstance(k, int) and abs(k) >= 3)
out["LunarErrEmpty"] = shift["none"]
cat = collections.Counter()
for r in rows(R / "comparison" / "pairs.csv"):
    if r["analysis"] == "primary" and r["occasion_type"] == "lunar" and r["exact"] != "True":
        m, e = int(r["missing"] or 0), int(r["extra"] or 0)
        cat["both" if m and e else "missing" if m else "extra"] += 1
out["LunarMissOnly"], out["LunarExtraOnly"], out["LunarBoth"] = cat["missing"], cat["extra"], cat["both"]

# Holiday-years and sample frame
g = collections.defaultdict(set)
for r in nd:
    g[(r["holiday"], r["year"])].add(r["status"])
out["HYEligible"] = sum("eligible" in v for v in g.values())
out["HYUnknown"] = sum("eligible" not in v and "unknown" in v for v in g.values())
dated = [r for r in nd if r["status"] in ("eligible", "unknown", "superseded", "excluded_scope")]
out["SampleFrame"] = len(dated)

# S3: holiday-years whose rebuilt date set differs from the primary one
prim = {(r["holiday"], r["year"]): r["official"] for r in rows(R / "comparison" / "pairs.csv") if r["analysis"] == "primary"}
s3 = {(r["holiday"], r["year"]): r["official"] for r in rows(R / "sensitivity" / "S3_uncited_only" / "pairs.csv")
      if r["analysis"] == "primary"}
out["SThreeHY"] = len(s3)
out["SThreeChanged"] = sum(1 for k, v in s3.items() if prim.get(k) != v)

_ep = rows(R / "comparison" / "episodes.csv")
out["EpFClosedOneOSeven"] = sum(x["analysis"] == "follow-up" and x["end_version"] == "0.107" for x in _ep)
out["EpPCensoredAtEntry"] = sum(x["analysis"] == "primary" and x["outcome"] == "censored" and x["start_version"] == "0.19"
                                for x in _ep)
out["SrcCitedOnlyN"] = out["SrcCitedOnly"]

# Full AI re-check of the remaining records (results/recheck_scores_rest.csv)
if (R / "recheck_scores_rest.csv").exists():
    _r = rows(R / "recheck_scores_rest.csv")
    out["RecheckRestN"] = len(_r)
    for k in ("dates", "issue", "class"):
        out[f"RecheckRest{k.capitalize()}Agree"] = sum(x[f"{k}_agree"] == "True" for x in _r)
    out["RecheckAllN"] = len(_r) + int(out.get("RecheckN", 0))

_pp = rows(R / "comparison" / "pairs.csv")
out["PReleasesN"] = len({x["version"] for x in _pp if x["analysis"] == "primary"})
out["PReleasesLast"] = sorted({x["version"] for x in _pp if x["analysis"] == "primary"}, key=lambda v: tuple(map(int, v.split("."))))[-1]
_open = {(e["holiday"], e["year"]) for e in _ep if e["analysis"] == "primary" and e["outcome"] == "censored"}
out["EpFLinked"] = sum((e["holiday"], e["year"]) in _open for e in _ep if e["analysis"] == "follow-up")
out["SThreeDropped"] = int(out["HYEligible"]) - int(out["SThreeHY"])

# Extra tables (scripts/extra_tables.py)
_x = R / "extra"
if (_x / "s3_same_years.csv").exists():
    _s = rows(_x / "s3_same_years.csv")
    out["SThreeSamePrimaryPct"], out["SThreeSamePrimaryExact"], out["SThreeSamePairs"] = _s[0]["exact_pct"], _s[0]["exact"], _s[0]["pairs"]
    _t = {r["change"]: r["holiday_years"] for r in rows(_x / "transitions_summary.csv")}
    out["TransFixed"], out["TransBroken"], out["TransStillWrong"] = _t.get("fixed", 0), _t.get("broken", 0), _t.get("wrong in both", 0)
if (_x / "pr_attribution.csv").exists():
    for r in rows(_x / "pr_attribution.csv"):
        tag = {"#3903": "A", "#3913": "B", "#3929": "C"}[r["pull_request"]]
        out[f"PR{tag}Fixed"], out[f"PR{tag}Broken"] = r["holiday_years_fixed"], r["holiday_years_broken"]

# Episodes
ep = rows(R / "comparison" / "episodes.csv")
for a, tag in (("primary", "P"), ("follow-up", "F")):
    e = [x for x in ep if x["analysis"] == a]
    fx = [int(x["days"]) for x in e if x["outcome"] == "fixed"]
    out[f"Ep{tag}N"] = len(e)
    out[f"Ep{tag}Fixed"] = len(fx)
    out[f"Ep{tag}Censored"] = sum(x["outcome"] == "censored" for x in e)
    out[f"Ep{tag}MedianFixed"] = f"{statistics.median(fx):g}" if fx else "--"

with open(ROOT / "paper" / "numbers.tex", "w", encoding="utf8") as f:
    f.write("% Generated by scripts/make_numbers.py from results/. Do not edit by hand.\n")
    for k, v in sorted(out.items()):
        f.write(f"\\newcommand{{\\n{k}}}{{{v}}}\n")
print(len(out), "macros written to paper/numbers.tex")
