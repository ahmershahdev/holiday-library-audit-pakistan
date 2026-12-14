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

# Seeded sample prepared for the author's human check (results/recheck_key_human.csv)
if (R / "recheck_key_human.csv").exists():
    out["HumanSampleN"] = len(rows(R / "recheck_key_human.csv"))
    # Human check by the author (scored by scripts/score_human.py from results/human_check_form_owner.csv). Class codes in
    # the final table carry the later confirmation step (B_confirmed, B_open) and spell F as "cabinet"; compare base codes.
    _hs = rows(R / "recheck_scores_human.csv")
    _base = lambda c: {"B_confirmed": "B", "B_open": "B", "cabinet": "F"}.get(c.strip(), c.strip().upper())
    out["HumanFilled"] = sum(1 for x in _hs if x["dates_human"])
    out["HumanDatesAgree"] = sum(x["dates_agree_final"] == "True" for x in _hs)
    out["HumanDatesAgreeCodex"] = sum(x["dates_agree_codex"] == "True" for x in _hs)
    out["HumanIssueAgree"] = sum(x["issue_agree"] == "True" for x in _hs)
    out["HumanClassAgree"] = sum(_base(x["class_final"]) == _base(x["class_human"]) for x in _hs)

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

# Cross-library comparison for Pakistan (amendment 2026-12-14, added after the Pakistan results were seen).
# One release per library over the same eligible holiday-years: date-holidays 4.0.1 and Jollyday 2.25.0
# (results/crosslib/pk/<library>/, from scripts/crosslib/pk_accuracy.py) and holidays v0.105 (last primary release) and
# v0.110 (latest, includes the author's fixes) taken from results/comparison/pairs.csv. Aggregation repeats compare.py.
def per_version(path, analysis, version):
    c = collections.defaultdict(collections.Counter)
    for r in rows(path):
        if r["analysis"] != analysis or r["version"] != version:
            continue
        for part in ("All", r["occasion_type"].replace("-", "").capitalize()):
            k = c[part]
            k["N"] += 1
            k["Exact"] += r["exact"] == "True"
            k["Wrong"] += r["wrong_date"] == "True"
            for col in ("correct", "missing", "extra", "union"):
                k[col.capitalize()] += int(r[col])
    if not c:
        raise SystemExit(f"no pairs for {analysis} {version} in {path}")
    res = {}
    for part, k in c.items():
        res[part] = {"N": k["N"], "Exact": k["Exact"], "ExactPct": round(100 * k["Exact"] / k["N"], 1),
                     "Wrong": k["Wrong"], "Correct": k["Correct"], "Missing": k["Missing"], "Extra": k["Extra"],
                     "Union": k["Union"], "DayPct": round(100 * k["Correct"] / k["Union"], 1) if k["Union"] else ""}
    return res


_X = R / "crosslib" / "pk"
_xlibs = {}
for tag, lib in (("Dh", "date-holidays"), ("Jd", "jollyday")):
    if (_X / lib / "pairs.csv").exists():
        _v = rows(_X / lib / "inputs" / "releases.csv")
        if len(_v) != 1:
            raise SystemExit(f"{lib}: expected one release")
        out[f"X{tag}Version"] = _v[0]["version"]
        out[f"X{tag}ReleaseDate"] = _v[0]["first_upload_utc"][:10]
        _xlibs[tag] = per_version(_X / lib / "pairs.csv", "follow-up", _v[0]["version"])
        # Check against compare.py's own summary for the same library
        _a = {(r["group"], r["value"]): r for r in rows(_X / lib / "accuracy.csv")}
        for part, key in (("All", ("all", "")), ("Fixed", ("occasion", "fixed")), ("Lunar", ("occasion", "lunar")),
                          ("Oneoff", ("occasion", "one-off"))):
            if key in _a:
                s, a = _xlibs[tag][part], _a[key]
                if (str(s["N"]), str(s["Exact"]), str(s["ExactPct"]), str(s["DayPct"]), str(s["Wrong"])) != \
                        (a["holiday_years"], a["exact"], a["exact_pct"], a["day_agreement_pct"], a["wrong_date"]):
                    raise SystemExit(f"{lib} {part}: per-version aggregation differs from accuracy.csv")
        _lm = rows(_X / lib / "inputs" / "label_map.csv")
        out[f"X{tag}Labels"] = len(_lm)
if _xlibs:
    _xlibs["PyOneOFive"] = per_version(R / "comparison" / "pairs.csv", "primary", "0.105")
    _xlibs["PyOneTen"] = per_version(R / "comparison" / "pairs.csv", "follow-up", "0.110")
    out["XPyOneOFiveReleaseDate"] = _rd["0.105"].date().isoformat()
    out["XPyOneTenReleaseDate"] = _rd["0.110"].date().isoformat()
    for tag, res in _xlibs.items():
        for part, d in res.items():
            for k, v in d.items():
                out[f"X{tag}{part}{k}"] = v
    _ns = {res["All"]["N"] for res in _xlibs.values()}
    if len(_ns) != 1:
        raise SystemExit(f"cross-library: libraries cover different numbers of holiday-years {_ns}")
    out["XHY"] = _ns.pop()
    _first = {(m["library"], m["library_label"]): m["holiday"] for m in rows(R / "label_map_crosslib.csv")}
    out["XLabels"] = len(_first)
    _sec = R / "crosslib" / "codex" / "labels_codex.csv"  # second, independent coding of the same labels
    if _sec.exists():
        _second = {(m["library"], m["library_label"]): m["holiday"] for m in rows(_sec)}
        out["XLabelsSecond"] = len(_second)
        out["XLabelsAgree"] = sum(_second.get(k) == v for k, v in _first.items())
    out["XUnresolved"] = sum(len(rows(_X / lib / "unresolved_labels.csv")) for lib in ("date-holidays", "jollyday"))

# Cross-library agreement in South Asia, RQ4 (amendment 2026-12-14, exploratory; no official reference outside Pakistan).
# Read only from results/crosslib/agreement/ (scripts/crosslib/agreement.py, scope_vs_date.py) and the two label maps.
# Macro names: \nY<Country><Pair><Field>; pairs DhPy = date-holidays/holidays, DhJd = date-holidays/Jollyday,
# PyJd = holidays/Jollyday. Percentages have one decimal.
_Y = R / "crosslib" / "agreement"
if (_Y / "summary_country.csv").exists():
    _ctag = {"PK": "Pk", "IN": "In", "BD": "Bd", "LK": "Lk", "MV": "Mv", "AF": "Af", "NP": "Np", "BT": "Bt"}
    _ltag = {"date-holidays": "Dh", "holidays": "Py", "jollyday": "Jd"}
    _pct = lambda a, b: f"{100 * a / b:.1f}" if b else ""
    _sum = rows(_Y / "summary_country.csv")
    _sc = {(r["country"], r["lib_a"], r["lib_b"]): r for r in rows(_Y / "scope_vs_date.csv")}
    _py = rows(_Y / "pairs_year.csv")
    if len(_sum) != len(_sc):
        raise SystemExit("RQ4: summary_country.csv and scope_vs_date.csv list different pairs")
    _tot = collections.Counter()
    for r in _sum:
        k = (r["country"], r["lib_a"], r["lib_b"])
        s = _sc[k]
        p = f"Y{_ctag[k[0]]}{_ltag[k[1]]}{_ltag[k[2]]}"
        n = {c: int(r[c]) for c in ("years", "exact_years", "a_days", "b_days", "shared_days", "union_days",
                                    "shift_1_2_days", "shift_pairs", "only_in_one")}
        m = {c: int(s[c]) for c in ("scope", "span_same_len", "span_diff_len", "date_le2", "date_3to7", "date_gt7",
                                    "total", "multi_key_days")}
        dis = n["union_days"] - n["shared_days"]
        if m["total"] != dis or n["shift_1_2_days"] + n["only_in_one"] != dis or \
                sum(m[c] for c in ("scope", "span_same_len", "span_diff_len", "date_le2", "date_3to7", "date_gt7")) != dis:
            raise SystemExit(f"RQ4 {k}: disagreeing days do not add up")
        if n["years"] != sum(x["country"] == k[0] and x["lib_a"] == k[1] and x["lib_b"] == k[2] for x in _py) or \
                n["exact_years"] != sum(x["country"] == k[0] and x["lib_a"] == k[1] and x["lib_b"] == k[2]
                                        and x["exact"] == "true" for x in _py):
            raise SystemExit(f"RQ4 {k}: summary differs from pairs_year.csv")
        span = m["span_same_len"] + m["span_diff_len"]
        datall = m["date_le2"] + m["date_3to7"] + m["date_gt7"]
        vals = {"Years": n["years"], "ExactYears": n["exact_years"], "ADays": n["a_days"], "BDays": n["b_days"],
                "Shared": n["shared_days"], "Union": n["union_days"], "JaccardPct": _pct(n["shared_days"], n["union_days"]),
                "Disagree": dis, "ShiftDays": n["shift_1_2_days"], "ShiftPairs": n["shift_pairs"],
                "OnlyInOne": n["only_in_one"], "Scope": m["scope"], "SpanSame": m["span_same_len"],
                "SpanDiff": m["span_diff_len"], "Span": span, "DateLeTwo": m["date_le2"],
                "DateThreeSeven": m["date_3to7"], "DateGtSeven": m["date_gt7"], "Date": datall,
                "MultiKey": m["multi_key_days"]}
        for c in ("Scope", "Span", "SpanDiff", "DateLeTwo", "DateGtSeven", "Date"):
            vals[c + "Pct"] = _pct(vals[c], dis)
        for c, v in vals.items():
            out[p + c] = v
        _tot["pairs"] += 1
        _tot["pairyears"] += n["years"]
        _tot["exact"] += n["exact_years"]
        _tot["exactpairs"] += n["exact_years"] > 0
    out["YPairs"] = _tot["pairs"]
    out["YPairYears"] = _tot["pairyears"]
    out["YExactPairYears"] = _tot["exact"]
    out["YPairsWithExact"] = _tot["exactpairs"]
    _yrs = sorted({int(x["year"]) for x in _py})
    out["YFirstYear"], out["YLastYear"] = _yrs[0], _yrs[-1]
    # Years with identical date sets, per pair that has any; Sri Lanka yearly Jaccard (first, middle, last years)
    for r in _sum:
        if int(r["exact_years"]):
            out[f"Y{_ctag[r['country']]}{_ltag[r['lib_a']]}{_ltag[r['lib_b']]}ExactYearList"] = ", ".join(
                x["year"] for x in _py if (x["country"], x["lib_a"], x["lib_b"]) == (r["country"], r["lib_a"], r["lib_b"])
                and x["exact"] == "true")
    _lk = {int(x["year"]): int(x["shared_days"]) / int(x["union_days"]) for x in _py
           if (x["country"], x["lib_a"], x["lib_b"]) == ("LK", "date-holidays", "holidays")}
    _mid = [v for y, v in _lk.items() if _yrs[0] < y < _yrs[-1]]
    out["YLkDhPyJaccardFirstPct"] = f"{100 * _lk[_yrs[0]]:.1f}"
    out["YLkDhPyJaccardLastPct"] = f"{100 * _lk[_yrs[-1]]:.1f}"
    out["YLkDhPyJaccardMidMinPct"] = f"{100 * min(_mid):.1f}"
    out["YLkDhPyJaccardMidMaxPct"] = f"{100 * max(_mid):.1f}"
    out["YSecondYear"], out["YPenultimateYear"] = _yrs[1], _yrs[-2]
    # Coverage (all_libs_country.csv country rows) and all-library agreement
    _cov = [r for r in rows(_Y / "all_libs_country.csv") if not r["year"]]
    out["YCountries"] = len(_cov)
    out["YCompareCountries"] = sum(int(r["library_count"]) >= 2 for r in _cov)
    out["YSingleLibCountries"] = sum(int(r["library_count"]) == 1 for r in _cov)
    out["YThreeLibCountries"] = sum(int(r["library_count"]) == 3 for r in _cov)
    for lib, t in _ltag.items():
        out[f"YCov{t}"] = sum(lib in [x.strip() for x in r["covering_libraries"].split(",")] for r in _cov)
    for r in _cov:
        t = _ctag[r["country"]]
        out[f"Y{t}LibCount"] = r["library_count"]
        if r["union_days"]:
            out[f"Y{t}AllAgree"] = r["all_agree_days"]
            out[f"Y{t}NotAllAgree"] = r["not_all_agree_days"]
            out[f"Y{t}AllUnion"] = r["union_days"]
            out[f"Y{t}AllAgreePct"] = _pct(int(r["all_agree_days"]), int(r["union_days"]))
    # Type filter: rows dropped as non-public
    _dr = rows(_Y / "dropped_by_type.csv")
    out["YDroppedRows"] = sum(int(r["dropped_rows"]) for r in _dr)
    for r in _dr:
        if int(r["dropped_rows"]):
            out[f"YDropped{_ltag[r['library']]}{_ctag[r['country']]}"] = r["dropped_rows"]
    # Label map: final (adjudicated) map and the second, independent coding; agreement = labels whose group of
    # labels sharing a key within the country is identical in both maps (key names themselves may differ).
    def _lmap(p):
        return {(x["country"], x["library"], x["library_label"]): x["holiday_key"] for x in rows(p)}
    _lm1 = _lmap(R / "crosslib" / "label_map_southasia.csv")
    _lm2 = _lmap(R / "crosslib" / "label_map_southasia_claude.csv")
    if set(_lm1) != set(_lm2):
        raise SystemExit("RQ4: the two label maps list different labels")
    def _groups(m):
        g = collections.defaultdict(set)
        for k, v in m.items():
            g[(k[0], v)].add(k)
        return {k: frozenset(g[(k[0], v)]) for k, v in m.items()}
    _g1, _g2 = _groups(_lm1), _groups(_lm2)
    out["YLabels"] = len(_lm1)
    out["YLabelsSameGroup"] = sum(_g1[k] == _g2[k] for k in _lm1)
    out["YLabelsDiffGroup"] = len(_lm1) - out["YLabelsSameGroup"]
    out["YKeys"] = len({(k[0], v) for k, v in _lm1.items()})
    # Before adjudication: the first coding as it was before the three Jollyday labels were adjudicated
    _lm0 = _lmap(R / "crosslib" / "codex" / "label_map_southasia_codex_before_adjudication.csv")
    _g0 = _groups(_lm0)
    out["YLabelsSameGroupBefore"] = sum(_g0[k] == _g2[k] for k in _lm0)
    out["YLabelsDiffGroupBefore"] = len(_lm0) - out["YLabelsSameGroupBefore"]

# Cross-library sensitivity analyses (2026-12-14). Read only from results/crosslib/sensitivity/sensitivity.csv
# (scripts/crosslib/sensitivity.py). Macro names: \nZ...; settings NomPub = nominal_public, IntPub = interval_public,
# NomObs = nominal_bd_observances, IntObs = interval_bd_observances; pairs as in \nY. Jaccards are percentages with one
# decimal, like \nY...JaccardPct. Baseline rows are checked against the \nY macros computed above.
_Z = R / "crosslib" / "sensitivity" / "sensitivity.csv"
if _Z.exists():
    _zr = rows(_Z)
    _zset = {"nominal_public": "NomPub", "interval_public": "IntPub", "nominal_bd_observances": "NomObs",
             "interval_bd_observances": "IntObs"}
    _zpair = {"date-holidays/holidays": "DhPy", "date-holidays/jollyday": "DhJd", "holidays/jollyday": "PyJd"}
    _zver = {"holidays_0.110": "OneTen", "holidays_0.105": "OneOFive"}

    def _z(analysis, setting, country, pair, metric):
        v = [r["value"] for r in _zr if (r["analysis"], r["setting"], r["country"], r["pair"], r["metric"]) ==
             (analysis, setting, country, pair, metric)]
        if len(v) != 1:
            raise SystemExit(f"sensitivity.csv: expected one row for {analysis} {setting} {country} {pair} {metric}")
        return v[0]

    for s, st in _zset.items():
        for c, ct in (("PK", "Pk"), ("BD", "Bd")):
            for p, pt in _zpair.items():
                out[f"Z{st}{ct}{pt}JaccardPct"] = f"{100 * float(_z('date_holidays_settings', s, c, p, 'jaccard')):.1f}"
        out[f"Z{st}BdAllAgree"] = _z("date_holidays_settings", s, "BD", "all-covering", "intersection_days")
        out[f"Z{st}BdAllUnion"] = _z("date_holidays_settings", s, "BD", "all-covering", "union_days")
        out[f"Z{st}BdAllAgreePct"] = f"{100 * int(out[f'Z{st}BdAllAgree']) / int(out[f'Z{st}BdAllUnion']):.1f}"
        out[f"Z{st}PoolAgree"] = _z("date_holidays_settings", s, "pooled", "all-covering", "intersection_days")
        out[f"Z{st}PoolUnion"] = _z("date_holidays_settings", s, "pooled", "all-covering", "union_days")
        out[f"Z{st}PoolAgreePct"] = _z("date_holidays_settings", s, "pooled", "all-covering", "agreement_pct")
        out[f"Z{st}ExactPairYears"] = _z("date_holidays_settings", s, "pooled", "all-pairs", "exact_pair_years")
        out[f"Z{st}PairYears"] = _z("date_holidays_settings", s, "pooled", "all-pairs", "pair_years")
    for s, st in (("with_sri_lanka", "WithLk"), ("without_sri_lanka", "WithoutLk")):
        for m, mt in (("intersection_days", "Agree"), ("union_days", "Union"), ("agreement_pct", "AgreePct")):
            out[f"ZPool{st}{mt}"] = _z("sri_lanka_pool", s, "pooled", "all-covering", m)
    for s, st in (("adjudicated_map", "Adj"), ("alternate_map", "Alt")):
        out[f"ZLk{st}MapScope"] = _z("sri_lanka_scope", s, "LK", "date-holidays/holidays", "scope")
        out[f"ZLk{st}MapDateGtSeven"] = _z("sri_lanka_scope", s, "LK", "date-holidays/holidays", "date_gt7")
    for m, mt in (("eligible_holiday_years", "N"), ("exact_holiday_years", "Exact"),
                  ("eligible_lunar_holiday_years", "LunarN"), ("exact_lunar_holiday_years", "LunarExact"),
                  ("correct_days", "Correct"), ("union_days", "Union"), ("day_agreement_pct", "DayPct")):
        out[f"ZPkIntDh{mt}"] = _z("pakistan_notices", "interval_public", "PK", "date-holidays/notices", m)
    out["ZPkIntDhExactPct"] = round(100 * int(out["ZPkIntDhExact"]) / int(out["ZPkIntDhN"]), 1)
    for s, st in _zver.items():
        for p, pt in _zpair.items():
            out[f"ZPkVer{st}{pt}ExactYears"] = _z("pakistan_library_versions", s, "PK", p, "exact_pair_years")
            out[f"ZPkVer{st}{pt}Years"] = _z("pakistan_library_versions", s, "PK", p, "pair_years")
            _yl = [r["value"] for r in _zr if (r["analysis"], r["setting"], r["pair"], r["metric"]) ==
                   ("pakistan_library_versions", s, p, "exact_year")]
            if len(_yl) != int(out[f"ZPkVer{st}{pt}ExactYears"]):
                raise SystemExit(f"sensitivity.csv: exact_year rows differ from exact_pair_years for {s} {p}")
            if _yl:
                out[f"ZPkVer{st}{pt}ExactYearList"] = ", ".join(_yl)
    # Checks: the baseline rows must reproduce the \nX and \nY macros
    if "YPairYears" in out:
        _chk = []
        for c, ct in (("PK", "Pk"), ("BD", "Bd")):
            for pt in _zpair.values():
                _chk.append((f"ZNomPub{ct}{pt}JaccardPct", f"Y{ct}{pt}JaccardPct"))
                _chk.append((f"ZPkVerOneTen{pt}ExactYears", f"YPk{pt}ExactYears"))
                _chk.append((f"ZPkVerOneTen{pt}Years", f"YPk{pt}Years"))
        _chk += [("ZNomPubBdAllAgree", "YBdAllAgree"), ("ZNomPubBdAllUnion", "YBdAllUnion"),
                 ("ZNomPubExactPairYears", "YExactPairYears"), ("ZNomPubPairYears", "YPairYears"),
                 ("ZLkAdjMapScope", "YLkDhPyScope"), ("ZLkAdjMapDateGtSeven", "YLkDhPyDateGtSeven"),
                 ("ZPkVerOneTenPyJdExactYearList", "YPkPyJdExactYearList"), ("ZPkIntDhN", "XHY"),
                 ("ZPkIntDhLunarN", "XDhLunarN")]
        for a, b in _chk:
            if str(out[a]) != str(out[b]):
                raise SystemExit(f"sensitivity: {a}={out[a]} differs from {b}={out[b]}")
        _ya = sum(int(out[k]) for k in out if k.startswith("Y") and k.endswith("AllAgree") and len(k) == 11)
        _yu = sum(int(out[k]) for k in out if k.startswith("Y") and k.endswith("AllUnion") and len(k) == 11)
        if (str(_ya), str(_yu)) != (out["ZPoolWithLkAgree"], out["ZPoolWithLkUnion"]) or \
                (out["ZPoolWithLkAgree"], out["ZPoolWithLkUnion"]) != (out["ZNomPubPoolAgree"], out["ZNomPubPoolUnion"]):
            raise SystemExit("sensitivity: pooled all-covering counts differ from the \\nY country rows")
        if (int(out["ZPoolWithLkAgree"]) - int(out["YLkAllAgree"]), int(out["ZPoolWithLkUnion"]) - int(out["YLkAllUnion"])) \
                != (int(out["ZPoolWithoutLkAgree"]), int(out["ZPoolWithoutLkUnion"])):
            raise SystemExit("sensitivity: pooled counts without Sri Lanka differ from the \\nY country rows")

# Added 2026-12-14 after full checks of the study. New macros
# only; every macro above is unchanged.
import calendar
import random as _random
import math as _math

# Seeds of the two date-entry samples, checked against the saved keys (scripts/make_recheck.py draws them this way).
_ids = sorted({r["record"] for r in dated})
for _tag, _seed, _key, _k in (("Recheck", 20261212, "recheck_key.csv", _math.ceil(0.2 * len(_ids))),
                              ("Human", 20261213, "recheck_key_human.csv", 25)):
    if (R / _key).exists():
        _saved = [x["record"] for x in rows(R / _key)]
        if sorted(_random.Random(_seed).sample(_ids, _k)) != _saved or len(_saved) != _k:
            raise SystemExit(f"seed {_seed} does not reproduce results/{_key}")
        out[f"{_tag}Seed"] = _seed

# Second entry of the remaining records: class agreement before adjudication. The saved score file holds the first
# entry after the corrections in recheck_adjudication.csv; undo those for rows whose saved classes now agree.
if (R / "recheck_scores_rest.csv").exists() and (R / "recheck_adjudication.csv").exists():
    _rs = {x["record"]: x for x in rows(R / "recheck_scores_rest.csv")}
    _undo = 0
    for a in rows(R / "recheck_adjudication.csv"):
        if a["doc_id"].endswith("-rest") and a["field"] == "class" and a["first_entry"] != a["second_entry"]:
            if _rs[a["record"]]["class_agree"] == "True":
                _undo += 1
    out["RecheckRestClassAgreeBefore"] = int(out["RecheckRestClassAgree"]) - _undo
    out["RecheckRestClassDiffBefore"] = int(out["RecheckRestN"]) - out["RecheckRestClassAgreeBefore"]
    out["RecheckRestClassDiff"] = int(out["RecheckRestN"]) - int(out["RecheckRestClassAgree"])

# date-holidays, first extraction (before the code review of 2026-12-14): queries started in 2007, so the days of a
# holiday whose nominal date fell in 2006 were lost. In the saved extract these are the Pakistan public rows of a
# label run that starts on 1 January 2007. Re-score the saved pairs without them.
_dh = R / "crosslib" / "library_dateholidays.csv"
if _dh.exists() and (_X / "date-holidays" / "pairs.csv").exists():
    _pk = sorted((x["date"], x["label"]) for x in rows(_dh) if x["country"] == "PK" and x["type"] == "public")
    _lost = set()
    for d0, lab in _pk:
        if d0 == "2007-01-01":
            d = _dt.date(2007, 1, 1)
            while (d.isoformat(), lab) in set(_pk):
                _lost.add(d.isoformat())
                d += _dt.timedelta(days=1)
    _first = 0
    for x in rows(_X / "date-holidays" / "pairs.csv"):
        lib = {d for d in x["library"].split(";") if d} - _lost
        off = {d for d in x["official"].split(";") if d}
        _first += lib == off
    out["XDhFirstExtractExact"] = _first
    out["XDhFirstExtractLostDays"] = len(_lost)
_rounded = R / "crosslib" / "dateholidays_stderr.txt"
if _rounded.exists():
    out["XDhRoundedDays"] = sum(l.startswith("rounded ") for l in open(_rounded, encoding="utf8"))

# Afghanistan: years in which each library lists the victory day and the withdrawal/departure day (label map keys).
if (_Y / "summary_country.csv").exists():
    _afkey = {(x["library"], x["library_label"]): x["holiday_key"] for x in rows(R / "crosslib" / "label_map_southasia.csv")
              if x["country"] == "AF"}
    for _lib, _lt, _f, _ty in (("holidays", "Py", "library_pyholidays.csv", None),
                               ("jollyday", "Jd", "library_jollyday.csv", "PUBLIC_HOLIDAY")):
        _r = [x for x in rows(R / "crosslib" / _f) if x["country"] == "AF" and (_ty is None or x["type"] == _ty)]
        for _k, _kt in (("islamic_emirate_victory_day", "Victory"), ("american_withdrawal_day", "Withdrawal")):
            _d = [x["date"] for x in _r if _afkey.get((_lib, x["label"])) == _k]
            _yy = sorted({int(d[:4]) for d in _d})
            out[f"YAf{_lt}{_kt}Years"] = len(_yy)
            out[f"YAf{_lt}{_kt}FirstYear"], out[f"YAf{_lt}{_kt}LastYear"] = _yy[0], _yy[-1]
            _md = collections.Counter(d[5:] for d in _d)
            _main = _md.most_common(1)[0]
            out[f"YAf{_lt}{_kt}MainDayYears"] = _main[1]
            _mm, _dd = map(int, _main[0].split("-"))
            out[f"YAf{_lt}{_kt}MainDay"] = f"{_dd} {calendar.month_name[_mm]}"

# Labels marked "(estimated)" in the Python releases (Pakistan extract).
_lh = R / "library" / "library_holidays.csv"
if _lh.exists():
    _est = [x for x in rows(_lh) if "estimated" in x["label"].lower()]
    out["EstRows"] = len(_est)
    out["EstReleases"] = len({x["version"] for x in _est})
    _e105 = sorted({int(x["year"]) for x in _est if x["version"] == "0.105"})
    if _e105:
        out["EstOneOFiveFirstYear"], out["EstOneOFiveLastYear"] = _e105[0], _e105[-1]

# Registry search for candidate libraries (results/crosslib/library_search/screened.csv, Codex screening 2026-12-14).
_scr = ROOT / "results" / "crosslib" / "library_search" / "screened.csv"
if _scr.exists():
    _s = list(csv.DictReader(open(_scr, encoding="utf8")))
    _q = list(csv.DictReader(open(_scr.parent / "queries-2026-12-14.csv", encoding="utf8")))
    _ident = {(x["registry"], x["name"]) for x in _s}
    _inc = {(x["registry"], x["name"]) for x in _s if x["screen"] == "include"}
    _pk = {(x["registry"], x["name"]) for x in _s if x["screen"] == "include" and x["covers_PK"] == "yes"}
    _mov = {(x["registry"], x["name"]) for x in _s if x["screen"] == "include" and x["pk_movable"] == "computed"}
    out["SearchRegistries"] = len({x["registry"] for x in _q})
    out["SearchQueriesOK"] = sum(1 for x in _q if x["status"].startswith("retrieved"))
    out["SearchQueriesN"] = len(_q)
    out["SearchHits"] = sum(1 for x in _s if x["rank"])
    out["SearchDistinct"] = len(_ident)
    out["SearchIncluded"] = len(_inc)
    out["SearchCoverPK"] = len(_pk)
    out["SearchPKMovableIndep"] = len(_mov)

# One-decimal versions of the pooled all-library agreement percentages (the CSV gives two decimals).
for _k in [k for k in out if k.startswith("Z") and k.endswith("AgreePct")]:
    out[_k + "One"] = f"{float(out[_k]):.1f}"

with open(ROOT / "paper" / "numbers.tex", "w", encoding="utf8") as f:
    f.write("% Generated by scripts/make_numbers.py from results/. Do not edit by hand.\n")
    for k, v in sorted(out.items()):
        f.write(f"\\newcommand{{\\n{k}}}{{{v}}}\n")
print(len(out), "macros written to paper/numbers.tex")
