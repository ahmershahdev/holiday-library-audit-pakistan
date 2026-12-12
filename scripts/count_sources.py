"""Count official-source links cited in the holidays library, per country and year.

Usage: python count_sources.py PATH_TO_HOLIDAYS_REPO
Counts distinct links, not verified notices. The year comes from the URL, so it is a lower bound.
"""
import collections
import pathlib
import re
import sys

OFFICIAL = {
    "pakistan": r"sbp\.org\.pk|cabinet\.gov\.pk|psx\.com\.pk",
    "saudi_arabia": r"spa\.gov\.sa|hrsd\.gov\.sa",
    "united_arab_emirates": r"mohre\.gov\.ae|wam\.ae|//u\.ae",
    "qatar": r"hukoomi\.gov\.qa",
    "kuwait": r"kuna\.net\.kw",
    "bahrain": r"pmo\.gov\.bh|crownprince\.bh|cbb\.gov\.bh",
    "oman": r"decree\.om|omaninfo\.om",
}
repo = pathlib.Path(sys.argv[1])
print("country,year,official_links")
for country, pattern in OFFICIAL.items():
    text = (repo / "holidays" / "countries" / f"{country}.py").read_text(encoding="utf8")
    urls = {u.rstrip(")>.,") for u in re.findall(r"https?://[^\s\"]+", text)}
    years = collections.Counter()
    for url in urls:
        if re.search(pattern, url):
            original = re.sub(r"^https?://web\.archive\.org/web/\d+/", "", url)
            match = re.search(r"20[0-2]\d", original)
            years[match.group(0) if match else "unknown"] += 1
    for year, n in sorted(years.items()):
        print(f"{country},{year},{n}")
