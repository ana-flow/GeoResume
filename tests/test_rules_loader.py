import unittest

from core.rules_loader import (
    get_layout_rules,
    get_template_filename,
    load_country_catalog,
    load_country_rules,
)


class CountryRulesTests(unittest.TestCase):
    def test_catalog_loads_country_configs_and_form_settings(self):
        catalog = load_country_catalog()
        countries = {country["country_code"]: country for country in catalog}

        self.assertEqual(set(countries), {"US", "KR"})
        self.assertEqual(countries["US"]["template"], "us_template.html")
        self.assertEqual(countries["KR"]["template"], "kr_template.html")
        self.assertFalse(get_layout_rules(countries["US"])["local_name_allowed"])
        self.assertTrue(get_layout_rules(countries["KR"])["local_name_allowed"])
        self.assertEqual(countries["KR"]["form_text"]["education_section_title"], "학력사항 (Education)")

    def test_country_lookup_and_template_selection_use_catalog_rules(self):
        rules = load_country_rules("kr")

        self.assertEqual(rules["country_code"], "KR")
        self.assertEqual(get_template_filename("KR", rules), "kr_template.html")
        self.assertIsNone(load_country_rules("XX"))


if __name__ == "__main__":
    unittest.main()