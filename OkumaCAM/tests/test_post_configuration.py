"""Regression tests for post-processor configuration and unit conversion."""

from __future__ import annotations

import unittest
from unittest import mock

import OkumaOSP_post


class TestPostConfiguration(unittest.TestCase):
    """Verify argument parsing is deterministic and isolated between exports."""

    def setUp(self):
        OkumaOSP_post.reset_defaults()
        self.preferences_patch = mock.patch.object(
            OkumaOSP_post, "load_user_preferences"
        )
        self.mock_load_preferences = self.preferences_patch.start()

    def tearDown(self):
        self.preferences_patch.stop()
        OkumaOSP_post.reset_defaults()

    def test_boolean_arguments_and_last_option_precedence(self):
        """Verify boolean flags set their intended state and later flags win."""
        cases = (
            ("--no-header", "OUTPUT_HEADER", False),
            ("--no-comments", "OUTPUT_COMMENTS", False),
            ("--line-numbers", "OUTPUT_LINE_NUMBERS", True),
            ("--no-modal", "ENABLE_MODAL", False),
            ("--toolcheck", "ENABLE_TOOLCHECK", True),
            ("--no-native-cycles", "ENABLE_NATIVE_CYCLES", False),
            ("--subprograms", "ENABLE_SUBPROGRAMS", True),
            ("--no-auto-slices", "ENABLE_AUTO_SLICES", False),
            ("--no-compress", "ENABLE_COMPRESSION", False),
            ("--speeder", "ENABLE_SPEEDER", True),
            ("--no-speeder-dual-m00", "SPEEDER_DUAL_M00", False),
            ("--no-speeder-verify", "SPEEDER_VERIFY", False),
            ("--separate-rough-finish", "SEPARATE_ROUGH_FINISH", True),
        )
        for argument, attribute, expected in cases:
            with self.subTest(argument=argument):
                OkumaOSP_post.processArguments(argument)
                self.assertEqual(getattr(OkumaOSP_post, attribute), expected)

        OkumaOSP_post.processArguments("--toolcheck --no-toolcheck --inches --metric")
        self.assertFalse(OkumaOSP_post.ENABLE_TOOLCHECK)
        self.assertEqual(OkumaOSP_post.UNITS, "G21")

    def test_value_arguments(self):
        """Verify all value-bearing options update their associated settings."""
        OkumaOSP_post.processArguments(
            "--draft-mode=offset --min-slices=5 --var-scope=common "
            "--precision=3 --feed-precision=2 --speeder-scope=rough "
            "--speeder-retract=275.5 --rough-suffix=_R --finish-suffix=_F"
        )
        self.assertEqual(OkumaOSP_post.DRAFT_MODE, "offset")
        self.assertEqual(OkumaOSP_post.MIN_SLICES, 5)
        self.assertEqual(OkumaOSP_post.VAR_SCOPE, "common")
        self.assertEqual(OkumaOSP_post.COORDINATE_PRECISION, 3)
        self.assertEqual(OkumaOSP_post.FEED_PRECISION, 2)
        self.assertEqual(OkumaOSP_post.SPEEDER_SCOPE, "rough")
        self.assertEqual(OkumaOSP_post.SPEEDER_RETRACT_Z, 275.5)
        self.assertEqual(OkumaOSP_post.ROUGH_SUFFIX, "_R")
        self.assertEqual(OkumaOSP_post.FINISH_SUFFIX, "_F")

    def test_each_parse_resets_previous_export_state(self):
        """Verify options from one export cannot leak into the next export."""
        OkumaOSP_post.processArguments(
            "--speeder --speeder-scope=all --inches --precision=2 --subprograms"
        )
        OkumaOSP_post.processArguments("")
        self.assertFalse(OkumaOSP_post.ENABLE_SPEEDER)
        self.assertEqual(OkumaOSP_post.SPEEDER_SCOPE, "finish")
        self.assertEqual(OkumaOSP_post.UNITS, "G21")
        self.assertEqual(OkumaOSP_post.COORDINATE_PRECISION, 4)
        self.assertFalse(OkumaOSP_post.ENABLE_SUBPROGRAMS)

    def test_explicit_arguments_override_saved_preferences(self):
        """Verify command-line options take precedence over persisted settings."""
        def save_preferences():
            OkumaOSP_post.ENABLE_TOOLCHECK = True
            OkumaOSP_post.COORDINATE_PRECISION = 6

        self.mock_load_preferences.side_effect = save_preferences
        OkumaOSP_post.processArguments("--no-toolcheck --precision=2")
        self.assertFalse(OkumaOSP_post.ENABLE_TOOLCHECK)
        self.assertEqual(OkumaOSP_post.COORDINATE_PRECISION, 2)

    def test_feedrate_conversion_fallback(self):
        """Verify conversion remains correct if the FreeCAD Units API fails."""
        with mock.patch.object(
            OkumaOSP_post.Units, "Quantity", side_effect=ValueError("unavailable")
        ):
            OkumaOSP_post.UNIT_SPEED_FORMAT = "mm/min"
            self.assertAlmostEqual(OkumaOSP_post.convert_feedrate(20.0), 1200.0)
            OkumaOSP_post.UNIT_SPEED_FORMAT = "in/min"
            self.assertAlmostEqual(
                OkumaOSP_post.convert_feedrate(10.0), 600.0 / 25.4
            )


if __name__ == "__main__":
    unittest.main()
