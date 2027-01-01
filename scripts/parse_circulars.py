"""Propose class, holiday and declared dates for each independently found SBP circular. A person checks every row.

Usage: python parse_circulars.py INDEPENDENT_NOTICES_CSV RAW_DIR OUT_CSV

The output is a proposal for data entry, not ground truth. Each row carries the declaring text so the reviewer can check
it against the proposed fields; rows the parser cannot settle are marked `needs_review`.
"""
import csv
import datetime as dt
import html
import re
import sys

from audit_paths import child, csv_path, raw_dir

MONTHS = {m: i for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july", "august",
                                       "september", "october", "november", "december"], 1)}
HOLIDAYS = [
    (r"kashmir", "Kashmir Solidarity Day", "fixed"),
    (r"pakistan day", "Pakistan Day", "fixed"),
    (r"labou?r day", "Labour Day", "fixed"),
    (r"independence day", "Independence Day", "fixed"),
    (r"iqbal", "Iqbal Day", "fixed"),
    (r"quaid|christmas", "Quaid-e-Azam Day", "fixed"),
    (r"takbeer", "Youm-e-Takbeer", "fixed"),
    (r"eid.?ul.?fitr|eid-ul-fitr", "Eid-ul-Fitr", "lunar"),
    (r"eid.?ul.?(azha|adha)", "Eid-ul-Azha", "lunar"),
    (r"milad|12th rabi", "Eid Milad-un-Nabi", "lunar"),
    (r"ashura|moharram|muharram", "Ashura", "lunar"),
    (r"election", "General Election", "one-off"),
]


def text_of(path):
    t = path.read_bytes().decode("utf8", "replace")
    t = re.sub(r"(?is)<(script|style).*?</\1>", "", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    t = re.sub(r"\s+", " ", t)
    i = t.find("Dear")
    body = t[i:] if i >= 0 else t
    return re.split(r"Yours|Sincerely|Sd/|Useful Links|\(\s*[A-Z][A-Za-z. ]+\)\s*(Senior )?(Joint )?Director", body)[0]


def dates_in(body, year):
    """Every day named in the declaring sentence: '7th & 8th January 2009', 'from 10th to 13th September, 2010',
    'February 27, 2010', 'from 29th July, 2014 to 1st August, 2014', 'July 16TH and 17TH, 2024'."""
    s = " ".join(body.split())
    s = re.sub(r"(?<=\d) ?(?:st|nd|rd|th|TH|ST|ND|RD)\b", "", s)
    s = s.replace("&", " and ").replace(",", " ")
    s = re.sub(r"\s+", " ", s)
    out = set()
    mon = "|".join(MONTHS)
    # Range across months: from D Month [YYYY] to D Month YYYY
    for m in re.finditer(rf"from (\d{{1,2}}) ({mon})(?: (\d{{4}}))? to (\d{{1,2}}) ({mon}) (\d{{4}})", s, re.I):
        a = dt.date(int(m.group(3) or m.group(6)), MONTHS[m.group(2).lower()], int(m.group(1)))
        b = dt.date(int(m.group(6)), MONTHS[m.group(5).lower()], int(m.group(4)))
        out |= {a + dt.timedelta(k) for k in range((b - a).days + 1)}
    if out:
        return out
    # Range within a month: from D [Month] to D Month YYYY
    for m in re.finditer(rf"from (\d{{1,2}})(?: ({mon}))? to (\d{{1,2}}) ({mon}) (\d{{4}})", s, re.I):
        mo, y = MONTHS[m.group(4).lower()], int(m.group(5))
        out |= {dt.date(y, mo, d) for d in range(int(m.group(1)), int(m.group(3)) + 1)}
    if out:
        return out
    # Lists: 'D and D Month YYYY', 'D D and D Month YYYY'
    for m in re.finditer(rf"((?:\d{{1,2}} (?:and )?)+)({mon}) (\d{{4}})", s, re.I):
        for d in re.findall(r"\d{1,2}", m.group(1)):
            out.add(dt.date(int(m.group(3)), MONTHS[m.group(2).lower()], int(d)))
    # Month first: 'Month D [and D] YYYY'
    for m in re.finditer(rf"({mon}) ((?:\d{{1,2}} (?:and )?)+)(\d{{4}})", s, re.I):
        for d in re.findall(r"\d{1,2}", m.group(2)):
            out.add(dt.date(int(m.group(3)), MONTHS[m.group(1).lower()], int(d)))
    return out


def main():
    src, raw, out = csv_path(sys.argv[1]), raw_dir(sys.argv[2]), csv_path(sys.argv[3])
    rows = []
    for r in csv.DictReader(open(src, encoding="utf8")):
        if not r["live_sha256"]:
            rows.append([r["year"], r["number"], r["date"], "", "", "", "", "needs_review: not fetched", r["live_url"],
                         r["archive_url"], "", ""])
            continue
        body = text_of(child(raw, r["live_sha256"][:12] + ".html"))
        low = body.lower()
        decl = re.search(r"(will )?remain closed.{0,320}", body, re.I)
        sentence = decl.group(0) if decl else body[:320]
        if re.search(r"bank holiday|public deal", low) and not re.search(r"public holiday", low):
            klass = "C"
        elif re.search(r"(declared|notified|announced) by (the )?(government of pakistan|election commission)"
                       r"|as notified by the election commission|government of pakistan has announced", low):
            klass = "A"
        elif "holiday" in low or "closed" in low:
            klass = "B"
        else:
            klass = "not_a_holiday_notice"
        hol = [(h, t) for p, h, t in HOLIDAYS if re.search(p, sentence, re.I)]
        dates = sorted(dates_in(sentence, r["year"])) if klass in "AB" else []
        flags = []
        if klass in "AB" and len({h for h, _ in hol}) != 1:
            flags.append("holiday count %d" % len({h for h, _ in hol}))
        if klass in "AB" and not dates:
            flags.append("no dates parsed")
        if re.search(r"half.day|also on|in continuation|modification|instead of|working day", low):
            flags.append("special wording")
        name = "; ".join(dict.fromkeys(h for h, _ in hol))
        typ = "; ".join(dict.fromkeys(t for _, t in hol))
        rows.append([r["year"], r["number"], r["date"], klass, name, typ, ";".join(map(str, dates)),
                     ("needs_review: " + ", ".join(flags)) if flags else "parsed", r["live_url"], r["archive_url"],
                     r["live_sha256"], sentence[:330]])
    with open(out, "w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["year", "number", "issue_date", "class", "holiday", "occasion_type", "declared_dates", "parse",
                    "live_url", "archive_url", "live_sha256", "declaring_text"])
        w.writerows(rows)
    print(len(rows), "rows;", sum(1 for x in rows if x[7] != "parsed"), "need review")


if __name__ == "__main__":
    main()
