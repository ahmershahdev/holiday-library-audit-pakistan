"""Score the human check of the seeded 25-document sample (amendment 2026-12-14).

Usage: python scripts/score_human.py [FORM_CSV]
Default form: human_check_package/form.csv (filled by the human checker).

Compares, for each sampled record, the human's entry with
  (a) the final adjudicated record in results/notice_dates.csv, and
  (b) the blinded Codex re-entry (results/recheck_codex_form*.csv, matched by source file),
and writes results/recheck_scores_human.csv plus a one-line summary. Written on 2026-12-14, before the form was filled.
Date fields are compared as sets of YYYY-MM-DD days; holiday, issue date and class as given.
"""
import csv
import sys

from audit_paths import RESULTS, ROOT, csv_path


def rows(p):
    with p.open(encoding="utf8") as source:
        return list(csv.DictReader(source))


def days(s):
    return frozenset(d.strip() for d in (s or "").replace("|", ";").split(";") if d.strip())


def main():
    form = csv_path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "human_check_package" / "form.csv")
    human = {r["doc_id"]: r for r in rows(form)}
    key = rows(RESULTS / "recheck_key_human.csv")
    final = {}
    for r in rows(RESULTS / "notice_dates.csv"):
        final.setdefault(r["record"], r)
    # Codex entries keyed by record, via the two blinded Codex runs
    codex = {}
    for kname, fname in (("recheck_key.csv", "recheck_codex_form.csv"),
                         ("recheck_key_rest.csv", "recheck_codex_form_rest.csv")):
        if (RESULTS / kname).exists() and (RESULTS / fname).exists():
            cf = {r["doc_id"]: r for r in rows(RESULTS / fname)}
            for k in rows(RESULTS / kname):
                if k["doc_id"] in cf:
                    codex[k["record"]] = cf[k["doc_id"]]
    out, n_filled, agree_final, agree_codex = [], 0, 0, 0
    for k in key:
        h, f, c = human.get(k["doc_id"], {}), final[k["record"]], codex.get(k["record"])
        hd = days(h.get("declared_dates"))
        if hd:
            n_filled += 1
        af = hd == days(f["declared_dates"]) if hd else ""
        ac = (hd == days(c["declared_dates"])) if (hd and c) else ""
        agree_final += af is True
        agree_codex += ac is True
        out.append({
            "doc_id": k["doc_id"], "record": k["record"],
            "holiday_final": f["holiday"], "holiday_human": h.get("holiday", ""),
            "dates_final": f["declared_dates"], "dates_human": h.get("declared_dates", ""),
            "dates_codex": c["declared_dates"] if c else "",
            "dates_agree_final": af, "dates_agree_codex": ac,
            "issue_final": f["issue_date"], "issue_human": h.get("issue_date", ""),
            "issue_agree": (h.get("issue_date", "").strip() == f["issue_date"]) if h.get("issue_date") else "",
            "class_final": f["class"], "class_human": h.get("class", ""),
            "class_agree": (h.get("class", "").strip().upper() == f["class"].upper()) if h.get("class") else "",
            "notes_human": h.get("notes", ""),
        })
    with open(RESULTS / "recheck_scores_human.csv", "w", newline="", encoding="utf8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(f"filled {n_filled}/{len(key)}; exact date-set agreement with final record {agree_final}/{n_filled}; "
          f"with Codex entry {agree_codex}/{n_filled}")


if __name__ == "__main__":
    main()
