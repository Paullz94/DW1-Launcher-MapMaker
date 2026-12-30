"""Validate the Windows runner without launching a game or reading private files."""
from copy import deepcopy
import unittest

from tools.launcher.map_maker_bundle.verify_interactions import MIB, SCENARIOS, verify_report


def fixture(case):
    scope, count = SCENARIOS[case]
    return dict(status="passed", scope=scope, frozen=True, closed_after_task_drain=True,
                checks=[str(index) for index in range(count)])


class ReportChecks(unittest.TestCase):
    def setUp(self):
        self.report = dict(fixture("navigation-stress"), private_game_inputs_used=True,
                           game_source_files_checked=818, game_source_inputs_unchanged=True,
                           temporary_authoring_only=True, editor_opens=50, gallery_selections=100,
                           roundtrips={"vanilla": 25, "expansion": 25},
                           samples=[dict(open=n, surviving_pages=0, private_bytes=0,
                                         rss_bytes=(300 + n) * MIB) for n in range(1, 51)])

    def test_synthetic_needs_no_disc(self):
        self.assertEqual(verify_report("events", fixture("events")), "")

    def test_incomplete_or_unrelated_report(self):
        valid = fixture("events")
        for bad in (None, [], {}, fixture("event-fields"), dict(valid, frozen=False),
                    dict(valid, status="failed"), dict(valid, closed_after_task_drain=False),
                    dict(valid, checks=valid["checks"][:-1]), dict(valid, checks=["one"] * 11),
                    dict(valid, checks=[{}] * 11), dict(valid, checks=["  "] * 11)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                verify_report("events", bad)

    def test_no_assumed_source_safety(self):
        for key in ("private_game_inputs_used", "game_source_files_checked",
                    "game_source_inputs_unchanged", "temporary_authoring_only"):
            for missing in (True, False):
                report = self.report.copy()
                report[key] = False
                if missing:
                    del report[key]
                with self.subTest(key=key, missing=missing), self.assertRaises(ValueError):
                    verify_report("navigation-stress", report)

    def test_zero_private_counter_uses_resident_memory(self):
        self.assertIn("RSS", verify_report("navigation-stress", self.report))
        self.report["samples"][9]["rss_bytes"] = 100 * MIB
        with self.assertRaisesRegex(ValueError, "64 MiB"):
            verify_report("navigation-stress", self.report)

    def test_private_counter_preferred_and_limit_inclusive(self):
        for row in self.report["samples"]:
            row.update(rss_bytes=row["open"] * 10 * MIB, private_bytes=100 * MIB)
        self.report["samples"][8]["private_bytes"] = 400 * MIB
        self.report["samples"][9]["private_bytes"] = 164 * MIB
        self.assertIn("private range 64.00", verify_report("navigation-stress", self.report))
        self.report["samples"][9]["private_bytes"] += 1
        with self.assertRaisesRegex(ValueError, "64 MiB"):
            verify_report("navigation-stress", self.report)

    def test_bad_samples(self):
        for key, value in (("open", 2), ("private_bytes", 1), ("private_bytes", -1),
                           ("rss_bytes", None), ("rss_bytes", 0), ("rss_bytes", True),
                           ("surviving_pages", 1)):
            report = deepcopy(self.report)
            report["samples"][25][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                verify_report("navigation-stress", report)

    def test_incomplete_session(self):
        for key, value in (("editor_opens", 49), ("gallery_selections", 99),
                           ("roundtrips", {}), ("samples", self.report["samples"][:-1])):
            with self.subTest(key=key), self.assertRaises(ValueError):
                verify_report("navigation-stress", dict(self.report, **{key: value}))

    def test_disc_requires_a_real_comparison(self):
        report = dict(self.report, scope=SCENARIOS["vanilla-disc"][0], disc_files_matched=818,
                      raw_files_matched=4, original_cue_bin_unchanged=True, disc_export_performed=False,
                      checks=["legacy_disc_writer_hidden", "original_cue_bin_hashes_unchanged",
                              "import_matches_all_disc_extents", "original", "extension"])
        self.assertIn("818 files matched", verify_report("vanilla-disc", report))
        for key, value in (("disc_files_matched", 814), ("original_cue_bin_unchanged", None),
                           ("raw_files_matched", -1), ("disc_export_performed", True),
                           ("checks", ["a", "b", "c", "d", "e"]),
                           ("scope", "private_qt_bounded_dialogue_disc_export")):
            with self.subTest(key=key), self.assertRaises(ValueError):
                verify_report("vanilla-disc", dict(report, **{key: value}))
