<!-- Public copy of protocol v1. Two administrative lines are redacted; the frozen original has SHA-256 197b35bc8e5e40bc4eb522f0f6523d0a5a3fc9f6e9f030f0548686bb6b53f4d9. -->
# Comparison rules (v1, frozen 2026-12-12)

**Owner decisions, 2026-12-11.** Pakistan only, Python `holidays` only, and national public holidays only. The time-to-fix clock starts when the official notice becomes public.

**Freeze record.** The owner requested the freeze on 2026-12-12. Codex audited the confirmation files and finalized these rules before inspecting library holiday output or comparing it with notices. The earlier feasibility work used source links cited by the library. The independent source search and date checks are still pending. The paper README records the SHA-256 of v1. Record later rule amendments with the date, reason and whether results had been seen.

## Questions

1. How often do past releases of `holidays` disagree with Pakistan's official notices, and for which holidays?
2. How long do disagreements persist in released versions after the official notice becomes public?

## Ground truth

- Use notices from the issuing federal authority, including the Cabinet Division, Ministry of Interior and Election Commission, plus State Bank circulars under the rules below. Require a readable public archive capture and a checksum-verified local copy. Keep live-only notices pending until a public capture is verified.
- Search each year's full State Bank circular list and the federal authorities' notice pages independently of the library citations. Flag notices cited by the library, including the same document reached via a different URL. Repeat the primary analysis on holiday-years with eligible evidence the library did not cite, rebuilding the date set from that evidence.
- Record issuer, notice number, issue and public dates, holiday, each declared date, scope, source URL, archive URL and SHA-256. Record search gaps by year and source.
- A later final notice replaces tentative dates or an explicitly superseded declaration. Add dates when a later notice explicitly extends an existing final declaration. Keep both documents and record the change. The phrase “in continuation of” alone does not establish an extension.
- One person enters dates, and a second person independently re-enters a seeded random 20% of notice records, rounded up. Report exact date-set agreement before adjudication. Record the seed and the evidence used to resolve differences.
- A holiday-year without eligible evidence is unknown. Exclude it from agreement and error denominators.

### When a State Bank circular counts

| Class | Wording | Use |
|---|---|---|
| A | Says the Government of Pakistan or Election Commission declared the named holiday nationwide, or encloses that notification | Counts alone |
| B | Calls it a public holiday without naming the declaring authority | Counts when a final federal notice confirms the same holiday and dates for the national scope |
| C | Calls it a bank holiday or announces a bank-only closure | Exclude and record |

The owner accepted the class rule on 2026-12-11. Examples read that day include [BPRD Circular Letter No. 25 of 2025](https://www.sbp.org.pk/circulars/bprd-circular-letter-no-25-of-2025) (class A) and [BPRD Circular Letter No. 25 of 2024](https://archive.sbp.org.pk/bprd/2024/CL25.htm) (class C).

- A tentative or annual calendar cannot confirm class B. Record conflicts when the dates differ. An independently found eligible federal notice can establish the dates on its own.
- Unconfirmed class B evidence is unknown in the primary analysis. In a sensitivity analysis, add otherwise eligible unconfirmed class B circulars where no date or scope conflict is known. Apply the archive and scope rules in both analyses.
- Use news reports and stock exchange calendars as leads to official notices.

## Scope

- Cover national public holidays in Pakistan, 2007-2026. Exclude optional, provincial, local, bank-only, exchange-only, other sector-specific, and single-workweek declarations. Federal public holidays covering both five- and six-day workweeks qualify.
- Keep explicitly declared weekend dates. Ashura 2017 (30 September and 1 October) was declared for six-day workplaces only and is excluded. Eid-ul-Fitr 2026 (20-21 March) covers both workweek schedules and is eligible once its archive is verified.

## Releases

- Use stable PyPI releases from v0.19 to v0.110 inclusive. v0.110 was the latest stable release at the freeze. Record version, first upload time in UTC, artifact hash, Python and dependency versions, and extraction failures. [PyPI release history](https://pypi.org/project/holidays/0.110/#history)
- Use v0.19 through v0.105 in the primary analysis. Report subsequent releases as descriptive follow-up because they can incorporate the author's contributions.
- Extract the default national calendar for each target year with no subdivision and each release's default observed behavior. Preserve original labels and dates. Use an isolated environment per release.

## Measures

- Compare by release, holiday identity and Gregorian year. Normalize case, punctuation and spelling variants of the same holiday. Approve and record the label mapping from names before joining dates. Keep different holidays on the same day distinct and deduplicate identical holiday-date pairs. Report unresolved labels.
- For each eligible holiday-year, intersect the official and library sets for correct days. Official-only days are missing and library-only days are extra. A wrong-date case has both missing and extra days for that holiday-year. Report exact date-set agreement over eligible holiday-years and day agreement over the union of the two date sets. Show counts with every percentage. Classify occasions as fixed-date, lunar or one-off from the notices.
- For accuracy, use the final date set and report historical, same-year and future-year dates relative to the release year. Within those groups, distinguish releases before the final notice from releases on or after its public date. A disagreement before the final notice is a forecast miss.
- For time to fix, use the official dates in force at each point, on Pakistan local dates. Start the clock on the public date if the latest available release disagrees, or on the first disagreeing release date thereafter. Stop at the first release with exact agreement. A later regression starts a new episode. Censor open episodes at the last included release in each analysis.
- Use the date printed on the notice unless the issuing site documents a later publication date. For class B use the confirming federal notice. Treat equal publication and release dates as same-day by convention and flag those observations. When a final notice changes the dates, end any open episode as superseded and reassess against the new dates. Report open and superseded cases separately.

## Before running the comparison

- Complete the independent search and source validation. Record remaining unknowns, approve the source table and record its SHA-256 before joining it to library outputs.
- Complete the independent re-entry check. [Administrative note on choosing the checker redacted.]
- [Administrative note on conflict-of-interest wording for anonymous review redacted.]
