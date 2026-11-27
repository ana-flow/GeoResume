import copy
import unittest
from datetime import date
from types import MappingProxyType

from core.profile_warnings import evaluate_profile_warnings
from core.rules_loader import load_country_rules


class ProfileWarningTests(unittest.TestCase):
    def test_us_birth_date_warning_only_appears_when_field_is_present(self):
        rules = load_country_rules("US")

        self.assertEqual(len(evaluate_profile_warnings({"birth_date": date(1990, 1, 1)}, rules)), 1)
        self.assertEqual(evaluate_profile_warnings({"birth_date": None}, rules), [])
        self.assertEqual(evaluate_profile_warnings({"birth_date": "   "}, rules), [])

    def test_korea_interests_warning_only_appears_when_field_is_present(self):
        rules = load_country_rules("KR")

        self.assertEqual(len(evaluate_profile_warnings({"interests": "Chess"}, rules)), 1)
        self.assertEqual(evaluate_profile_warnings({"interests": "  "}, rules), [])

    def test_unknown_condition_is_ignored_without_evaluation(self):
        rules = copy.deepcopy(load_country_rules("US"))
        rules["warnings"] = [{
            "condition": "unknown_condition",
            "message": "This must not be evaluated.",
        }, {
            "condition": [],
            "message": "Malformed identifiers are ignored.",
        }]

        self.assertEqual(evaluate_profile_warnings({"birth_date": date(1990, 1, 1)}, rules), [])

    def test_invalid_inputs_are_reported(self):
        with self.assertRaisesRegex(ValueError, "Profile state"):
            evaluate_profile_warnings([], load_country_rules("US"))
        with self.assertRaisesRegex(ValueError, "Country rules"):
            evaluate_profile_warnings({}, [])

    def test_accepts_mapping_state_objects(self):
        profile = MappingProxyType({"birth_date": date(1990, 1, 1)})

        self.assertEqual(len(evaluate_profile_warnings(profile, load_country_rules("US"))), 1)


if __name__ == "__main__":
    unittest.main()