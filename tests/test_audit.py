import csv
from datetime import date
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import audit_paths as paths
import extract_releases
import make_recheck
from parse_circulars import dates_in


class PathTests(unittest.TestCase):
    def test_saved_tables_and_forms(self):
        for name in ("results/notice_dates.csv", "results/crosslib/pk/date-holidays/inputs/library.csv",
                     "human_check_package/form.csv", "data/packages/check/form.csv"):
            target = paths.ROOT / name
            self.assertEqual(paths.csv_path(target), target)

    def test_outside_or_non_csv_files(self):
        for name in ("results/../../outside.csv", "results-backup/other.csv", ".git/config",
                     "scripts/job.csv", "results/APPROVED", "results/file:stream.csv"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                paths.csv_path(paths.ROOT / name)

    def test_notice_name_is_a_single_filename(self):
        for name in ("", "..", "parent/file", r"parent\file", "file:stream", "/outside"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                paths.child(paths.RAW, name)

    def test_links_cannot_redirect_output(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            link = root / "out.csv"
            try:
                link.symlink_to(root.parent / "outside.csv")
            except OSError as exc:
                self.skipTest(f"Symlink creation unavailable: {exc}")
            with self.assertRaises(ValueError):
                paths.within(link, root)
            with self.assertRaises(ValueError):
                paths.child(root, link.name)

    def test_release_directory_checked_before_network_or_commands(self):
        with patch.object(extract_releases, "releases") as releases, patch.object(sys, "argv", [
                "extract_releases.py", str(paths.ROOT / "data/envs/other"), "results/library"]):
            with self.assertRaises(ValueError):
                extract_releases.main()
            releases.assert_not_called()

    def test_existing_recheck_package_survives(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            source = root / "input.csv"
            source.write_text("record,status\nN001,eligible\n", encoding="utf8")
            form = root / "form.csv"
            form.write_text("saved", encoding="utf8")
            with patch.object(paths, "RESULTS", root), patch.object(make_recheck, "PACKAGES", (root,)), \
                    patch.object(sys, "argv", ["make_recheck.py", str(source), str(root)]):
                with self.assertRaises(FileExistsError):
                    make_recheck.main()
            self.assertEqual(form.read_text(encoding="utf8"), "saved")


class EvidenceTests(unittest.TestCase):
    def test_ordinal_dates(self):
        self.assertEqual(dates_in("from 29th July, 2014 to 1st August, 2014", 2014),
                         {date(2014, 7, d) for d in (29, 30, 31)} | {date(2014, 8, 1)})
        self.assertEqual(dates_in("July 16TH and 17 th, 2024", 2024),
                         {date(2024, 7, 16), date(2024, 7, 17)})

    def test_ordinal_suffix_after_irregular_spacing(self):
        self.assertEqual(dates_in("17\t    th July 2024", 2024), {date(2024, 7, 17)})

    def test_2014_archive_matches_the_frozen_record(self):
        with (paths.RESULTS / "independent_notices.csv").open(encoding="utf8") as source:
            captures = {row["live_url"]: row["archive_url"] for row in csv.DictReader(source)}
        with (paths.RESULTS / "notice_dates.csv").open(encoding="utf8") as source:
            notice = next(row for row in csv.DictReader(source) if row["record"] == "N104")
        self.assertTrue(notice["archive_original_url"])
        self.assertEqual(captures[notice["source_url"]], notice["archive_original_url"])

    def test_ci_pins_match_direct_dependencies(self):
        requirements = (paths.ROOT / "requirements.txt").read_text().splitlines()
        lock = (paths.ROOT / "requirements-ci.txt").read_text().splitlines()
        self.assertLessEqual(set(requirements), {line.split()[0] for line in lock if line})
