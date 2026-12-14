"""Rebuild every table and figure of paper 001 with one command.

Usage: python reproduce.py [--from-scratch | --crosslib]

Default: runs the frozen comparison on the stored inputs in results/ and writes results/comparison/.
--from-scratch: also re-extracts all 94 library releases (needs uv and network; about an hour), then compares.
--crosslib: reruns the cross-library analyses (RQ3-RQ4) on the saved extracts in results/crosslib/ and rebuilds
paper/numbers.tex (see crosslib() below; extraction with Node and Java is documented there, not run).

The comparison refuses to run until the owner has approved the source table and the label mapping, as protocol v1
requires: results/APPROVED must contain the SHA-256 of results/notice_dates.csv and of results/label_map.csv.
"""
import hashlib
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).parent
R = HERE / "results"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run(*args):
    print("+", " ".join(map(str, args)), flush=True)
    subprocess.run([sys.executable, *map(str, args)], check=True, cwd=HERE)


def crosslib():
    """RQ3-RQ4 (amendment 2026-12-14): rerun the cross-library analyses on the saved extracts, then the paper numbers.

    Inputs: results/crosslib/library_{pyholidays,dateholidays,jollyday}.csv (extracted 2026-12-14), the label maps
    results/label_map_crosslib.csv and results/crosslib/label_map_southasia*.csv. The extraction itself is not rerun
    here because it needs Node and a JDK; see scripts/crosslib/ (dateholidays/extract.js with Node, date-holidays
    4.0.1 and temporal-polyfill 1.0.9 pinned in package-lock.json; jollyday/ Maven project pinning Jollyday 2.25.0 on
    JDK 17; extract_pyholidays.py run in the v0.110 release environment). sensitivity.py also needs the Node
    dependencies installed under scripts/crosslib/dateholidays/ (npm ci) and the archived holidays v0.105 environment in
    data/envs/v0.105/ (python reproduce.py --from-scratch creates it).
    """
    run("scripts/crosslib/pk_accuracy.py")
    run("scripts/crosslib/agreement.py")
    run("scripts/crosslib/scope_vs_date.py")
    py105 = HERE / "data" / "envs" / "v0.105"
    if (HERE / "scripts" / "crosslib" / "dateholidays" / "node_modules").is_dir() and py105.is_dir():
        run("-B", "-S", "scripts/crosslib/sensitivity.py")
    else:
        print("Skipped scripts/crosslib/sensitivity.py: needs npm ci in scripts/crosslib/dateholidays/ and "
              "data/envs/v0.105/ (reproduce.py --from-scratch); using the saved results/crosslib/sensitivity/sensitivity.csv",
              flush=True)
    run("scripts/make_numbers.py")


def main():
    if "--crosslib" in sys.argv:
        crosslib()
        return
    if "--from-scratch" in sys.argv:
        run("scripts/extract_releases.py", "data/envs", "results/library")
    approved = (R / "APPROVED").read_text().split() if (R / "APPROVED").exists() else []
    for f in ("notice_dates.csv", "label_map.csv"):
        if not (R / f).exists() or sha(R / f) not in approved:
            sys.exit(f"Stopped: results/{f} is missing or not approved (protocol v1). Nothing was compared.")
    run("scripts/compare.py", "results/notice_dates.csv", "results/library/library_holidays.csv",
        "results/library/releases.csv", "results/label_map.csv", "results/comparison")
    run("scripts/figures.py", "results/comparison", "paper/figures")
    run("scripts/make_sensitivity.py", "results/notice_dates.csv", "results/sensitivity")
    for name in ("S1_fitr2024_sixday", "S1a_prespecified", "S2_unconfirmed_B", "S3_uncited_only"):
        run("scripts/compare.py", f"results/sensitivity/notice_dates_{name}.csv",
            "results/library/library_holidays.csv", "results/library/releases.csv", "results/label_map.csv",
            f"results/sensitivity/{name}")
    run("scripts/extra_tables.py")
    run("scripts/make_numbers.py")


if __name__ == "__main__":
    main()
