"""Rebuild every table and figure of paper 001 with one command.

Usage: python reproduce.py [--from-scratch]

Default: runs the frozen comparison on the stored inputs in results/ and writes results/comparison/.
--from-scratch: also re-extracts all 94 library releases (needs uv and network; about an hour), then compares.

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


def main():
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
