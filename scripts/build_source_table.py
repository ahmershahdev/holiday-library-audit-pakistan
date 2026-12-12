"""Build the source table (results/notice_dates.csv) from both collection routes, applying protocol v1.

Usage: python build_source_table.py

Inputs (all in results/):
  cited_notice_dates.csv      dates entered from the 62 library-cited links (entered 2026-12-12)
  independent_parsed.csv      parser proposals for every SBP holiday circular found independently
  class_b_confirmations.csv   federal notices confirming class B circulars
Manual corrections to the parser proposals are listed in CORRECTIONS below, each with its reason. Every independent row
was read against its declaring text on 2026-12-12 (Claude Code); the second check is the blind 20% re-entry.

Status values: eligible | unknown (class B without federal confirmation, live-only without archive capture, or partial
evidence) | superseded | excluded_scope | excluded_class_C | not_a_holiday_notice.
"""
import csv
import pathlib
import re

R = pathlib.Path(__file__).resolve().parent.parent / "results"
RAW = pathlib.Path(__file__).resolve().parent.parent / "data" / "raw"
ROOT = R.parent
rel = lambda p: pathlib.Path(str(p)).resolve().relative_to(ROOT).as_posix()  # portable path, relative to the paper folder

# (year, circular letter number) -> fields to override, with the reason
CORRECTIONS = {
    (2007, 28): dict(cls="C", why="Ramazan Zakat bank holiday; parser read as B"),
    (2023, 4): dict(cls="C", why="Ramazan Zakat bank holiday; parser read as B"),
    (2014, 12): dict(cls="not_a_holiday_notice", why="Panel of auditors circular"),
    (2008, 37): dict(holiday="Benazir Bhutto martyrdom day", occasion_type="one-off", why="Name not in parser list"),
    (2012, 22): dict(holiday="Youm-e-Ishq-e-Rasool", occasion_type="one-off", why="Name not in parser list"),
    (2011, 7): dict(holiday="Cricket semi-final half day", occasion_type="one-off", status="excluded_scope",
                    why="Half-day holiday from 12 noon; not a full-day national holiday"),
    (2018, 9): dict(dates="2018-06-15;2018-06-16;2018-06-17;2018-06-18", why="Range '15th June to 18th June' cut short by parser"),
    (2025, 13): dict(dates="2025-06-06;2025-06-07;2025-06-08;2025-06-09", why="Range 'June 06 to June 09' cut short by parser"),
    (2023, 11): dict(status="superseded", why="Replaced by BPRD CL 12/2023 (28-30 June) enclosing the government notification"),
    (2014, 30): dict(cls="A", holiday="Eid-ul-Azha", occasion_type="lunar", dates="2014-10-06;2014-10-07;2014-10-08",
                     archive="http://web.archive.org/web/20180224025157/http://www.sbp.org.pk:80/bprd/2014/CL30.htm",
                     sha="af54ae692614", why="Not fetched in the batch run; fetched and read separately"),
    (2014, 32): dict(cls="A", holiday="Ashura", occasion_type="lunar", dates="2014-11-03;2014-11-04",
                     sha="46cab4e2fe68", why="Not fetched in the batch run; fetched and read separately; same circular as the cited copy"),
}
CORRECTIONS[(2026, 13)] = dict(archive="https://web.archive.org/web/20261212143559id_/https://www.sbp.org.pk/circulars/bprd-circular-letter-no-13-of-2026", sha="b85be137ebfd",
                               why="Live only until archived by Save Page Now 2026-12-12 at owner's request")

CORRECTIONS[(2021, 2)] = dict(cls="B", why="Adjudicated after blind re-entry (Codex D028): 'as announced by the Government' refers to the one-minute silence, not the holiday; no declaring authority for the holiday")

# Circulars that declare two holidays: split into one record per holiday
SPLITS = {
    (2015, 35): [("Eid Milad-un-Nabi", "lunar", "2015-12-24"), ("Quaid-e-Azam Day", "fixed", "2015-12-25")],
    (2012, 2): [("Eid Milad-un-Nabi", "lunar", "2012-02-05"), ("Kashmir Solidarity Day", "fixed", "2012-02-05")],
}

# Found by extending the search to Nov-Dec 2006 (notices for January 2007 holidays). Read 2026-12-12.
EXTRA = [
    dict(year=2007, holiday="Eid-ul-Azha", occasion_type="lunar", declared_dates="2007-01-01;2007-01-02",
         notice_no="BPRD CL 31/2006", issue_date="2006-12-26", cls="A",
         source_url="https://www.sbp.org.pk/circulars/bprd-circular-letter-no-31-of-2006",
         archive_original_url="https://web.archive.org/web/20261212143455id_/https://www.sbp.org.pk/circulars/bprd-circular-letter-no-31-of-2006",
         original_sha256="05b230d08559c086f875e41578b823ed246ff11916ed79d24fe1e9f61ff17dfe",
         note="Declared by the Government of Pakistan; issued in 2006 for January 2007; archived by Save Page Now 2026-12-12 at owner's request"),
    dict(year=2026, holiday="Eid-ul-Azha", occasion_type="lunar", declared_dates="2026-05-26;2026-05-27;2026-05-28",
         notice_no="Cabinet Division No.10-01/2026-Min-II", issue_date="2026-05-20", cls="cabinet", issuer="Cabinet Division",
         source_url="https://cabinet.gov.pk", archive_original_url="https://web.archive.org/web/20260715114627id_/https://cabinet.gov.pk/SiteImage/Misc/files/Holidays/2026/Eid-ul-Azha-holidays-Notification-20_05_2026.pdf",
         original_sha256="7ea98f2cd6070f7033e2fb44625eab662f162ae431521a34be5730eeb9cd982d", folder="federal",
         note="Federal press release (found by Codex search, read by Claude Code); SBP CL 12/2026 is live only"),
]

COLS = ["record", "year", "holiday", "occasion_type", "declared_dates", "status", "issuer", "notice_no", "issue_date",
        "class", "confirming_issuer", "confirming_date", "public_date", "source_url", "archive_original_url",
        "original_sha256", "local_file", "cited_by_library", "found_independently", "note"]


def key_of(notice_no):
    m = re.search(r"CL (\d+)/(\d{4})", notice_no) or re.search(r"No\.?\s*(\d+) of (\d{4})", notice_no)
    return (int(m.group(2)), int(m.group(1))) if m else None


def month_date(s):
    import datetime as dt
    return dt.datetime.strptime(s, "%B %d %Y").date().isoformat() if s else ""


def main():
    cited = list(csv.DictReader(open(R / "cited_notice_dates.csv", encoding="utf8")))
    conf = {}
    for c in csv.DictReader(open(R / "class_b_confirmations.csv", encoding="utf8")):
        if c["status"] == "confirmed":
            hol, yr = c["holiday"].rsplit(" ", 1)
            conf[(hol.replace("Eid Milad-un-Nabi", "Eid Milad-un-Nabi"), int(yr))] = c
    out = []
    cited_keys = {}
    for r in cited:
        k = key_of(r["notice_no"])
        local = next(iter((RAW / "notices" / "original").glob(r["original_sha256"][:12] + "*")), "")
        row = {c: r.get(c, "") for c in COLS}
        row.update(local_file=rel(local), cited_by_library="yes", found_independently="no")
        out.append(row)
        if k:
            cited_keys.setdefault(k, []).append(row)
    for p in csv.DictReader(open(R / "independent_parsed.csv", encoding="utf8")):
        m = re.search(r"No\.?\s*(\d+)", p["number"])
        k = (int(p["year"]), int(m.group(1))) if m else None
        if k in cited_keys:
            for row in cited_keys[k]:
                row["found_independently"] = "yes"
            continue
        fix = CORRECTIONS.get(k, {})
        cls = fix.get("cls", p["class"])
        if cls in ("", "not_a_holiday_notice"):
            continue
        sha12 = fix.get("sha", p["live_sha256"][:12])
        local = next(iter((RAW / "independent").glob(sha12 + "*")), "")
        archive = fix.get("archive", p["archive_url"])
        parts = SPLITS.get(k) or [(fix.get("holiday", p["holiday"]), fix.get("occasion_type", p["occasion_type"]),
                                   fix.get("dates", p["declared_dates"]))]
        for hol, typ, dates in parts:
            year = int(dates[:4]) if dates else int(p["year"])
            status = fix.get("status")
            cissuer = cdate = ""
            if not status:
                if cls == "C":
                    status = "excluded_class_C"
                elif not archive:
                    status = "unknown"
                elif cls == "A":
                    status = "eligible"
                elif (hol, year) in conf:
                    status = "eligible"
                    cissuer, cdate = conf[(hol, year)]["confirming_issuer"], conf[(hol, year)]["confirming_date"]
                else:
                    status = "unknown"
            note = fix.get("why", "")
            if not archive and cls != "C":
                note = (note + "; " if note else "") + "live only: no public archive capture yet"
            if cls == "B" and status == "unknown" and archive:
                note = (note + "; " if note else "") + "class B: no confirming federal notice yet"
            issued = month_date(p["issue_date"])
            out.append(dict(record="", year=year, holiday=hol, occasion_type=typ, declared_dates=dates, status=status,
                            issuer="State Bank of Pakistan", notice_no=f"BPRD CL {k[1]:02d}/{k[0]}", issue_date=issued,
                            **{"class": "B_confirmed" if cissuer else cls}, confirming_issuer=cissuer,
                            confirming_date=cdate, public_date=cdate or issued, source_url=p["live_url"],
                            archive_original_url=archive, original_sha256=p["live_sha256"] if not fix.get("sha") else
                            __import__("hashlib").sha256(pathlib.Path(str(local)).read_bytes()).hexdigest() if local else
                            pathlib.Path(str(local)).stem, local_file=rel(local), cited_by_library="no",
                            found_independently="yes", note=note))
    for e in EXTRA:
        local = next(iter((RAW / e.get("folder", "independent")).glob(e["original_sha256"][:12] + "*")), "")
        arch = e["archive_original_url"]
        out.append(dict(record="", year=e["year"], holiday=e["holiday"], occasion_type=e["occasion_type"],
                        declared_dates=e["declared_dates"], status="eligible" if arch else "unknown",
                        issuer=e.get("issuer", "State Bank of Pakistan"), notice_no=e["notice_no"], issue_date=e["issue_date"],
                        **{"class": e["cls"]}, confirming_issuer="", confirming_date="", public_date=e["issue_date"],
                        source_url=e["source_url"], archive_original_url=arch, original_sha256=e["original_sha256"],
                        local_file=rel(local), cited_by_library="no", found_independently="yes",
                        note=e["note"] + ("" if arch else "; live only: no public archive capture yet")))
    # 2013 Eid-ul-Azha: the extension circular (CL 25/2013) becomes usable once its base declaration (CL 24/2013) is in
    # the table (protocol v1: add dates when a later notice explicitly extends an existing final declaration).
    base = [r for r in out if r["notice_no"] == "BPRD CL 24/2013" and r["status"] == "eligible"]
    for r in out:
        if r["notice_no"] == "BPRD CL 25/2013" and base:
            r["status"] = "eligible"
            r["note"] = "Extension of BPRD CL 24/2013 (15-17 Oct): adds 18 Oct"
    # Class B confirmed by a federal notice already in the table (same holiday-year and dates)
    federal = {(r["holiday"], int(r["year"])): r for r in out
               if r["issuer"] == "Cabinet Division" and r["status"] == "eligible"}
    for r in out:
        f = federal.get((r["holiday"], int(r["year"])))
        if r["class"] == "B" and r["status"] == "unknown" and r["archive_original_url"] and f \
                and set(f["declared_dates"].split(";")) == set(r["declared_dates"].split(";")):
            r.update(status="eligible", confirming_issuer="Cabinet Division", confirming_date=f["issue_date"],
                     public_date=f["issue_date"], note=(r["note"].replace("class B: no confirming federal notice yet",
                     "") + f" confirmed by {f['notice_no']}").strip("; "))
            r["class"] = "B_confirmed"
    out.sort(key=lambda r: (int(r["year"]), r["issue_date"], r["holiday"]))
    for i, r in enumerate(out, 1):
        r["record"] = f"N{i:03d}"
    with open(R / "notice_dates.csv", "w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(out)
    import collections
    print(len(out), "records", collections.Counter(r["status"] for r in out))


if __name__ == "__main__":
    main()
