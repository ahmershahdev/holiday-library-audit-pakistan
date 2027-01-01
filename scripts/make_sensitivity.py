"""Derive the sensitivity source tables from the approved primary table (decided 2026-12-12, before any library output
was inspected).

S1 (six-day-week schedules): where a federal notice gives separate dates for five-day-week and six-day-week offices,
    primary uses the five-day set (protocol scope rule, as for Ashura 2017) and S1 uses the six-day set.
    Eid-ul-Fitr 2024 (decided before results). Eid-ul-Azha 2023 (Cabinet Division 22 June 2023: 28-30 June five-day,
    28 June-1 July six-day) was found AFTER results were seen and added to S1 only; the primary table is unchanged.
S2 (protocol v1, class B rule): add otherwise eligible unconfirmed class B circulars (archived, no known date or scope
    conflict) as eligible.

Usage: python make_sensitivity.py results/notice_dates.csv OUT_DIR
"""
import csv
import sys

from audit_paths import child, csv_path, results_dir

src, out = csv_path(sys.argv[1]), results_dir(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
rows = list(csv.DictReader(open(src, encoding="utf8")))
cols = list(rows[0].keys())


def write(name, rs):
    with open(child(out, name), "w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rs)


s1, n1 = [], 0
for r in rows:
    r = dict(r)
    six = {("Eid-ul-Fitr", "2024"): "2024-04-10;2024-04-11;2024-04-12;2024-04-13",
           ("Eid-ul-Azha", "2023"): "2023-06-28;2023-06-29;2023-06-30;2023-07-01"}
    if (r["holiday"], r["year"]) in six and r["status"] == "eligible":
        r["declared_dates"] = six[(r["holiday"], r["year"])]
        n1 += 1
    s1.append(r)
write("notice_dates_S1_fitr2024_sixday.csv", s1)
# S1a: S1 as specified before the results (Eid-ul-Fitr 2024 only), without the post hoc Eid-ul-Azha 2023 case
s1a = [dict(r, declared_dates="2024-04-10;2024-04-11;2024-04-12;2024-04-13")
       if (r["holiday"], r["year"], r["status"]) == ("Eid-ul-Fitr", "2024", "eligible") else dict(r) for r in rows]
write("notice_dates_S1a_prespecified.csv", s1a)

s2, n2 = [], 0
for r in rows:
    r = dict(r)
    if r["status"] == "unknown" and r["class"] in ("B", "B_open") and r["archive_original_url"] \
            and "conflict" not in r["note"].lower() and "six-day" not in r["note"].lower():
        r["status"] = "eligible"
        n2 += 1
    s2.append(r)
write("notice_dates_S2_unconfirmed_B.csv", s2)
print(f"S1: {n1} records changed; S2: {n2} records added")

# S3 (protocol v1, ground truth rule 2): repeat the primary analysis on holiday-years with eligible evidence the library
# did not cite, rebuilding each date set from that evidence only. Records cited by the library are dropped.
s3 = [dict(r) for r in rows if r["cited_by_library"] != "yes"]
write("notice_dates_S3_uncited_only.csv", s3)
print(f"S3: {len(s3)} uncited records kept of {len(rows)}")
