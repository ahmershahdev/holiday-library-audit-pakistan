"""Frozen comparison (protocol v1, "Measures"). Run only after the source table is approved and the re-entry check is done.

Usage: python compare.py SOURCE_CSV LIBRARY_CSV RELEASES_CSV LABEL_MAP_CSV OUT_DIR

Inputs
  SOURCE_CSV     approved notice table (results/notice_dates.csv): holiday, year, declared_dates, status, public_date, occasion_type
  LIBRARY_CSV    results/library/library_holidays.csv: version, year, date, label
  RELEASES_CSV   results/library/releases.csv: version, first_upload_utc, status
  LABEL_MAP_CSV  approved mapping: library_label, holiday (blank holiday = not a national holiday we compare)

Outputs in OUT_DIR
  pairs.csv          one row per release x eligible holiday-year: official, library, correct, missing, extra, flags
  accuracy.csv       counts and percentages by analysis (primary/follow-up), occasion type and timing group
  episodes.csv       time-to-fix episodes
  unresolved_labels.csv  library labels with no mapping row

Rule for holiday-years with several records: see official_sets() (amended 2026-12-12 before results were seen).
"""
import collections
import csv
import datetime as dt
import re
import sys
import unicodedata

from packaging.version import Version

from audit_paths import child, csv_path, results_dir

PRIMARY_LAST = Version("0.105")
# Pakistan Standard Time is UTC+5 with no daylight saving since 2009; every release in scope is from 2022 onward.
PKT = dt.timezone(dt.timedelta(hours=5))


def norm(label):
    s = unicodedata.normalize("NFKC", label).lower()
    s = re.sub(r"[^\w\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def load(path):
    with path.open(encoding="utf8") as source:
        return list(csv.DictReader(source))


def official_sets(rows):
    """Amended rule (2026-12-12, before any results were seen): a holiday-year is eligible if it has at least one
    eligible record. Its official date set is the union of the eligible records' dates. If a record that is not eligible
    (unknown, live-only, unconfirmed class B) names a date outside that set, the evidence conflicts or is incomplete and
    the holiday-year is unknown. Superseded and excluded records are ignored."""
    groups = collections.defaultdict(list)
    for r in rows:
        if r["status"] in ("eligible", "unknown"):
            groups[(r["holiday"], int(r["year"]))].append(r)
    out = {}
    for key, rs in groups.items():
        good = [r for r in rs if r["status"] == "eligible"]
        dates = {dt.date.fromisoformat(d) for r in good for d in r["declared_dates"].split(";")}
        other = {dt.date.fromisoformat(d) for r in rs if r["status"] != "eligible" for d in r["declared_dates"].split(";")}
        if good and other <= dates:
            public = max(dt.date.fromisoformat(r["public_date"]) for r in good)
            out[key] = (dates, public, good[0]["occasion_type"])
        else:
            out[key] = None  # unknown: excluded from denominators
    return out


def main():
    src, lib, rel, lmap = map(csv_path, sys.argv[1:5])
    outdir = results_dir(sys.argv[5])
    outdir.mkdir(parents=True, exist_ok=True)
    official = official_sets(load(src))
    mapping = {norm(r["library_label"]): r["holiday"] for r in load(lmap)}
    releases = []
    for r in load(rel):
        if r["status"] != "ok":
            continue
        t = dt.datetime.fromisoformat(r["first_upload_utc"].replace("Z", "+00:00")).astimezone(PKT).date()
        releases.append((Version(r["version"]), r["version"], t))
    releases.sort()

    libsets = collections.defaultdict(set)
    unresolved = collections.Counter()
    for r in load(lib):
        key = norm(r["label"])
        if key not in mapping:
            unresolved[r["label"]] += 1
            continue
        if mapping[key]:
            libsets[(r["version"], mapping[key], int(r["year"]))].add(dt.date.fromisoformat(r["date"]))

    pairs = []
    for V, v, rdate in releases:
        for (hol, year), ev in sorted(official.items()):
            if ev is None:
                continue
            O, public, otype = ev
            L = libsets.get((v, hol, year), set())
            timing = "historical" if year < rdate.year else ("same-year" if year == rdate.year else "future-year")
            pairs.append({
                "analysis": "primary" if V <= PRIMARY_LAST else "follow-up",
                "version": v, "release_date_pkt": rdate.isoformat(), "holiday": hol, "year": year,
                "occasion_type": otype, "timing": timing,
                "before_final_notice": rdate < public, "same_day_as_notice": rdate == public,
                "official": ";".join(sorted(map(str, O))), "library": ";".join(sorted(map(str, L))),
                "correct": len(O & L), "missing": len(O - L), "extra": len(L - O), "union": len(O | L),
                "exact": O == L, "wrong_date": bool(O - L) and bool(L - O),
            })
    with open(child(outdir, "pairs.csv"), "w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=list(pairs[0]) if pairs else ["empty"])
        w.writeheader()
        w.writerows(pairs)

    agg = collections.defaultdict(lambda: collections.Counter())
    for p in pairs:
        for group in [("all",), ("occasion", p["occasion_type"]), ("timing", p["timing"]),
                      ("notice", "before" if p["before_final_notice"] else "on_or_after")]:
            c = agg[(p["analysis"], *group)]
            c["holiday_years"] += 1
            c["exact"] += p["exact"]
            c["wrong_date"] += p["wrong_date"]
            for k in ("correct", "missing", "extra", "union"):
                c[k] += p[k]
    with open(child(outdir, "accuracy.csv"), "w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["analysis", "group", "value", "holiday_years", "exact", "exact_pct", "wrong_date",
                    "correct_days", "missing_days", "extra_days", "union_days", "day_agreement_pct"])
        for key, c in sorted(agg.items()):
            group, value = (key[1], key[2] if len(key) > 2 else "")
            w.writerow([key[0], group, value, c["holiday_years"], c["exact"],
                        round(100 * c["exact"] / c["holiday_years"], 1), c["wrong_date"], c["correct"],
                        c["missing"], c["extra"], c["union"],
                        round(100 * c["correct"] / c["union"], 1) if c["union"] else ""])

    # Time to fix: per analysis, per holiday-year, walk releases in upload order.
    episodes = []
    by_key = collections.defaultdict(list)
    for p in pairs:
        by_key[(p["analysis"], p["holiday"], p["year"])].append(p)
    for (analysis, hol, year), ps in by_key.items():
        ps.sort(key=lambda p: Version(p["version"]))
        O, public, _ = official[(hol, year)]
        before = [p for p in ps if dt.date.fromisoformat(p["release_date_pkt"]) < public]
        after = [p for p in ps if dt.date.fromisoformat(p["release_date_pkt"]) >= public]
        open_ep = None
        if before and not before[-1]["exact"]:
            open_ep = {"start": public, "start_reason": "notice public, latest release disagreed",
                       "start_version": before[-1]["version"]}
        for p in after:
            d = dt.date.fromisoformat(p["release_date_pkt"])
            if open_ep is None and not p["exact"]:
                open_ep = {"start": d, "start_reason": "first disagreeing release after notice",
                           "start_version": p["version"]}
            elif open_ep is not None and p["exact"]:
                episodes.append([analysis, hol, year, open_ep["start"], open_ep["start_reason"],
                                 open_ep["start_version"], p["version"], d, (d - open_ep["start"]).days, "fixed"])
                open_ep = None
        if open_ep is not None:
            last = ps[-1]
            d = dt.date.fromisoformat(last["release_date_pkt"])
            episodes.append([analysis, hol, year, open_ep["start"], open_ep["start_reason"], open_ep["start_version"],
                             last["version"], d, (d - open_ep["start"]).days, "censored"])
    with open(child(outdir, "episodes.csv"), "w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["analysis", "holiday", "year", "start_pkt", "start_reason", "start_version", "end_version",
                    "end_pkt", "days", "outcome"])
        w.writerows(episodes)

    with open(child(outdir, "unresolved_labels.csv"), "w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["library_label", "rows"])
        w.writerows(sorted(unresolved.items()))
    print(f"{len(pairs)} release x holiday-year pairs; {len(episodes)} episodes; {len(unresolved)} unresolved labels")


if __name__ == "__main__":
    main()
