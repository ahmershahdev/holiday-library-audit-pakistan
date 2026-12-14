"""Collect or merge registry rankings and count a saved screening CSV."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime, timezone
from functools import lru_cache
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.error import URLError
from urllib.parse import quote, urlencode, urljoin
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET


HERE = Path(__file__).resolve().parent
LIMIT = 20
MAVEN = "Maven Central"
MAVEN_TIMEOUT = 60
QUERIES = ("holiday", "holidays", "public holidays")
ENDPOINTS = {
    "PyPI": ("https://pypi.org/search/", "q"),
    "npm": ("https://registry.npmjs.org/-/v1/search", "text"),
    "Maven Central": ("https://search.maven.org/solrsearch/select", "q"),
    "Packagist": ("https://packagist.org/search.json", "q"),
    "RubyGems": ("https://rubygems.org/api/v1/search.json", "query"),
    "crates.io": ("https://crates.io/api/v1/crates", "q"),
    "NuGet": ("https://azuresearch-usnc.nuget.org/query", "q"),
    "Go": ("https://pkg.go.dev/v1/search", "q"),
}
PARAMS = {
    "npm": {"size": LIMIT},
    "Maven Central": {"rows": LIMIT, "wt": "json"},
    "Packagist": {"per_page": LIMIT},
    "crates.io": {"per_page": LIMIT, "sort": "relevance"},
    "NuGet": {"take": LIMIT, "prerelease": "false", "semVerLevel": "2.0.0"},
    "Go": {"limit": LIMIT},
}
FIELDS = ("registry", "query", "rank", "name", "version", "licence", "downloads",
          "url", "screen", "reason", "covers_PK", "pk_movable", "south_asia_codes", "evidence")
REVIEW_FIELDS = ("screen", "reason", "covers_PK", "pk_movable", "south_asia_codes")
FETCH_ERRORS = (OSError, URLError, ValueError, KeyError, ET.ParseError)


@lru_cache(maxsize=1024)
def fetch(url, timeout=12):
    request = Request(url, headers={"User-Agent": "holiday-library-research/1.0"})
    with urlopen(request, timeout=timeout) as response:
        return response.read().decode("utf-8-sig")


def json_at(url, timeout=12):
    return json.loads(fetch(url, timeout))


class PyPISearchLinks(HTMLParser):
    """Read Warehouse snippets in display order."""

    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attributes):
        if tag != "a":
            return
        attrs = dict(attributes)
        href = attrs.get("href", "")
        if "package-snippet" in attrs.get("class", "").split():
            match = re.fullmatch(r"/project/([^/]+)/(?:(.+?)/)?", href)
            if match:
                self.links.append((*match.groups(), href))


def pypi_results(url):
    page = fetch(url)
    parsed = PyPISearchLinks()
    parsed.feed(page)
    if not parsed.links and not re.search(r"No (?:search )?results found|\b0 projects? found", page, re.I):
        raise ValueError("No ranked results or explicit empty-results marker in scripted HTML; PyPI has no public search API")
    return [entry(name, urljoin(url, href), version) for name, version, href in parsed.links]


def entry(name, url, version=None, licence=None, downloads=None):
    if isinstance(licence, list):
        licence = " | ".join(licence)
    return dict(name=name, url=url, version=version, licence=licence, downloads=downloads)


def maven_results(data):
    if data["responseHeader"]["status"] != 0:
        raise ValueError("Maven Central returned a nonzero Solr status")
    return [entry(item["id"], f'https://central.sonatype.com/artifact/{item["g"]}/{item["a"]}',
                  item.get("latestVersion")) for item in data["response"]["docs"]]


def search(registry, url):
    if registry == "PyPI":
        return pypi_results(url), [url]
    if registry == MAVEN:
        return maven_results(json_at(url, MAVEN_TIMEOUT)), [url]
    data = json_at(url)
    if registry == "npm":
        rows = []
        for result in data["objects"]:
            item = result["package"]
            link = item.get("links", {}).get("npm") or "https://www.npmjs.com/package/" + item["name"]
            downloads = result.get("downloads") or {}
            rows.append(entry(item["name"], link, item["version"], item.get("license"), downloads.get("weekly")))
    elif registry == "Packagist":
        rows = [entry(item["name"], item["url"], downloads=item.get("downloads")) for item in data["results"]]
    elif registry == "RubyGems":
        rows = [entry(item["name"], item["project_uri"], item["version"], item.get("licenses"),
                      item.get("downloads")) for item in data]
    elif registry == "crates.io":
        rows = [entry(item["id"], "https://crates.io/crates/" + item["id"],
                      item.get("max_stable_version") or item.get("newest_version") or item.get("max_version"),
                      downloads=item.get("downloads")) for item in data["crates"]]
    elif registry == "NuGet":
        rows = [entry(item["id"], "https://www.nuget.org/packages/" + item["id"], item["version"],
                      downloads=item.get("totalDownloads")) for item in data["data"]]
    else:
        rows = [dict(entry(item["packagePath"], "https://pkg.go.dev/" + item["packagePath"], item["version"]),
                     module=item["modulePath"]) for item in data["items"]]
    return rows, [url]


def maven_licence(group, artifact, version, sources):
    for _ in range(5):
        url = f'https://repo.maven.apache.org/maven2/{group.replace(".", "/")}/{artifact}/{version}/{artifact}-{version}.pom'
        sources.append(url)
        pom = ET.fromstring(fetch(url))
        licences = [node.text for node in pom.findall("./{*}licenses/{*}license/{*}name") if node.text]
        if licences:
            return " | ".join(licences)
        parent = pom.find("{*}parent")
        if parent is None:
            break
        group, artifact, version = [parent.findtext("{*}" + node) for node in ("groupId", "artifactId", "version")]
    return None


def metadata(registry, row):
    """Fetch release metadata for fields absent from the search response."""
    row = dict(row)
    module = row.pop("module", None)
    name, version = row["name"], row["version"]
    sources = []

    def read(url, decoder=json_at):
        sources.append(url)
        return decoder(url)

    try:
        if registry == "PyPI":
            release = f"/{quote(version, safe='')}" if version else ""
            item = read(f"https://pypi.org/pypi/{quote(name, safe='')}{release}/json")["info"]
            classifiers = [value for value in item.get("classifiers", ()) if value.startswith("License :: ")]
            row.update(version=item["version"], licence=item.get("license_expression")
                       or " | ".join(classifiers) or item.get("license"))
        elif registry == "npm" and not row["licence"]:
            item = read(f"https://registry.npmjs.org/{quote(name, safe='')}/{quote(version, safe='')}")
            row["licence"] = item.get("license")
        elif registry == "Maven Central" and version:
            group, artifact = name.split(":", 1)
            row["licence"] = maven_licence(group, artifact, version, sources)
        elif registry == "Packagist":
            item = read(row["url"] + ".json")["package"]
            versions = list(item["versions"].values())
            stable = [release for release in versions if re.fullmatch(r"\d+(?:\.\d+){0,3}", release["version_normalized"])]
            if stable or versions:
                release = max(stable or versions, key=lambda value: value.get("time") or "")
                row.update(version=release["version"], licence=" | ".join(release.get("license") or []))
        elif registry == "crates.io" and version:
            item = read(f"https://crates.io/api/v1/crates/{quote(name, safe='')}/{quote(version, safe='')}")
            row["licence"] = item["version"].get("license")
        elif registry == "NuGet" and version:
            package, rel = quote(name.lower(), safe=""), quote(version.lower(), safe="")
            manifest = ET.fromstring(read(f"https://api.nuget.org/v3-flatcontainer/{package}/{rel}/{package}.nuspec", fetch))
            row["licence"] = manifest.findtext("./{*}metadata/{*}license") or manifest.findtext("./{*}metadata/{*}licenseUrl")
        elif registry == "Go":
            query = urlencode(dict(module=module, version=version, licenses="true"))
            item = read(f"https://pkg.go.dev/v1/package/{quote(name, safe='/')}?{query}")
            licences = dict.fromkeys(value for licence in item.get("licenses", []) for value in licence.get("types", []))
            row["licence"] = " | ".join(licences)
    except FETCH_ERRORS as error:
        return row, sources, str(error)
    if isinstance(row["licence"], dict):
        row["licence"] = row["licence"].get("type") or row["licence"].get("url")
    return row, sources, ""


def write_csv(path, fields, rows):
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def search_url(registry, query):
    base, parameter = ENDPOINTS[registry]
    return base + "?" + urlencode({parameter: query, **PARAMS.get(registry, {})})


def ranked_row(row, registry, query, rank, evidence):
    return dict(row, registry=registry, query=query, rank=rank, screen="pending",
                reason="Manual screening required", covers_PK="", pk_movable="",
                south_asia_codes="", evidence=evidence)


def run_query(job):
    registry, query, stamp = job
    url = search_url(registry, query)
    attempt = dict(registry=registry, query=query, access_date=stamp, url=url,
                   status="unavailable", returned="", detail="")
    try:
        rows, urls = search(registry, url)
    except FETCH_ERRORS as error:
        attempt["detail"] = str(error)
        return attempt, []
    rows = rows[:LIMIT]
    attempt.update(url=" | ".join(urls), status="retrieved", returned=len(rows))
    return attempt, rows


def collect(directory, stamp):
    jobs = [(registry, query, stamp) for registry in ENDPOINTS for query in QUERIES]
    rows, attempts = [], []
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(run_query, jobs))
        work = {}
        for attempt, hits in results:
            for hit in hits:
                key = (attempt["registry"], hit["name"], hit["version"], hit.get("module"))
                if key not in work:
                    work[key] = pool.submit(metadata, key[0], hit)
        for attempt, hits in results:
            attempts.append(attempt)
            registry, query = attempt["registry"], attempt["query"]
            for rank, hit in enumerate(hits, 1):
                row, sources, error = work[(registry, hit["name"], hit["version"], hit.get("module"))].result()
                row["downloads"] = hit["downloads"]
                row = ranked_row(row, registry, query, rank, f"{stamp} " + " | ".join([attempt["url"], *sources]))
                if error:
                    row["evidence"] += f" | Metadata retrieval error: {error}"
                rows.append(row)
    write_csv(directory / f"queries-{stamp}.csv", tuple(attempts[0]), attempts)
    write_csv(directory / f"ranked-{stamp}.csv", FIELDS, rows)
    print(f"Registry queries retrieved: {sum(a['status'] == 'retrieved' for a in attempts)}/{len(attempts)}")
    print(f"Ranked hits retrieved: {len(rows)}")


def merge(directory, stamp):
    """Replace Maven rankings for the saved queries without a network request."""
    ranked_path = directory / f"ranked-{stamp}.csv"
    query_path = directory / f"queries-{stamp}.csv"
    rows = read_csv(ranked_path)
    attempts = read_csv(query_path)
    snapshots = {}
    for path in sorted((directory / "raw").glob(f"maven_*_{stamp}.json")):
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        query = data["responseHeader"]["params"]["q"]
        if query not in QUERIES or query in snapshots:
            raise ValueError(f"Unexpected or duplicate Maven query {query!r} in {path.name}")
        snapshots[query] = (path, maven_results(data)[:LIMIT])
    if not snapshots:
        raise ValueError(f"No Maven snapshots for {stamp}")

    rows = [row for row in rows if row["registry"] != MAVEN or row["query"] not in snapshots]
    for query, (path, hits) in snapshots.items():
        url = search_url(MAVEN, query)
        source = path.relative_to(directory).as_posix()
        attempt = next(row for row in attempts if (row["registry"], row["query"]) == (MAVEN, query))
        previous = attempt["detail"] if attempt["status"] == "unavailable" else ""
        if attempt["status"] != "retrieved (saved JSON)":
            detail = f"Retrieved separately with curl; merged from {source}"
            if previous:
                detail += f". Original collector error: {previous}"
            attempt.update(url=url, status="retrieved (saved JSON)", returned=len(hits), detail=detail)
        rows.extend(ranked_row(hit, MAVEN, query, rank, f"{stamp} {url} | {source}")
                    for rank, hit in enumerate(hits, 1))
    order = {registry: index for index, registry in enumerate(ENDPOINTS)}
    rows.sort(key=lambda row: (order[row["registry"]], QUERIES.index(row["query"]), int(row["rank"])))
    write_csv(ranked_path, FIELDS, rows)
    write_csv(query_path, tuple(attempts[0]), attempts)
    print(f"Merged {sum(len(hits) for _, hits in snapshots.values())} Maven Central hits; {len(rows)} ranked hits total")


def identity(row):
    name = row["name"]
    if row["registry"] == "PyPI":
        name = re.sub(r"[-_.]+", "-", name.lower())
    elif row["registry"] in {"NuGet", "npm", "Packagist"}:
        name = name.lower()
    return row["registry"], name


def counts(path):
    decisions = {}
    summary = {registry: Counter() for registry in ENDPOINTS}
    for row in read_csv(path):
        key = identity(row)
        tallies = summary[row["registry"]]
        tallies["hits"] += bool(row["rank"])
        decision = tuple(row[field] for field in REVIEW_FIELDS)
        if row["screen"] not in {"include", "exclude"}:
            raise ValueError(f"Missing final screening decision for {key}")
        if key in decisions:
            if decision != decisions[key]:
                raise ValueError(f"Conflicting screening decisions for {key}")
            continue
        decisions[key] = decision
        tallies["distinct"] += 1
        included = row["screen"] == "include"
        covers_pk = included and row["covers_PK"] == "yes"
        tallies["screened in"] += included
        tallies["covering PK"] += covers_pk
        tallies["movable"] += covers_pk and row["pk_movable"] in {"computed", "dated"}

    headings = ("Registry", "Ranked hits", "Distinct", "Screened in", "Covering PK",
                "Independent PK movable (2007-2026)")
    fields = ("hits", "distinct", "screened in", "covering PK", "movable")
    print("| " + " | ".join(headings) + " |")
    print("|---|---:|---:|---:|---:|---:|")
    total = Counter()
    for registry, tallies in summary.items():
        print("| " + " | ".join([registry, *(str(tallies[field]) for field in fields)]) + " |")
        total.update(tallies)
    print("| **Total** | " + " | ".join(f"**{total[field]}**" for field in fields) + " |")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("collect", help="collect current native search rankings in this directory")
    merger = commands.add_parser("merge", help="merge saved Maven Solr rankings into a dated snapshot")
    merger.add_argument("date", type=lambda value: datetime.strptime(value, "%Y-%m-%d").date().isoformat())
    count = commands.add_parser("count", help="count unique package IDs in a screened CSV")
    count.add_argument("file", nargs="?", type=Path, default=HERE / "screened.csv")
    args = parser.parse_args()
    if args.command == "collect":
        collect(HERE, datetime.now(timezone.utc).date().isoformat())
    elif args.command == "merge":
        merge(HERE, args.date)
    else:
        counts(args.file)


if __name__ == "__main__":
    main()
