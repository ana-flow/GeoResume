import json
import unittest
from datetime import date
from types import MappingProxyType

from core.json_resume import export_json_resume, import_json_resume, serialize_json_resume
from core.profile_io import import_profile_json


class JsonResumeAdapterTests(unittest.TestCase):
    def test_imports_supported_json_resume_sections(self):
        document = {
            "basics": {
                "name": "Alex Example",
                "label": "Engineer",
                "email": "alex@example.com",
                "phone": "+1 555 0100",
                "location": {"city": "New York", "region": "NY"},
                "profiles": [{"network": "GitHub", "url": "https://github.com/alex"}],
            },
            "work": [{
                "name": "Example Inc.",
                "position": "Developer",
                "startDate": "2022-01",
                "endDate": "Present",
                "summary": "Built services",
            }],
            "education": [{
                "institution": "Example University",
                "studyType": "BSc",
                "area": "Computer Science",
                "score": "3.8 / 4.0",
                "startDate": "2018-09",
                "endDate": "2022-05",
            }],
            "skills": [{"name": "Programming", "keywords": ["Python", "SQL"]}],
            "certificates": [{"name": "Cloud Certificate", "issuer": "Example", "date": "2024-05"}],
            "volunteer": [{
                "organization": "Community",
                "position": "Volunteer",
                "startDate": "2023-01",
                "endDate": "2023-06",
                "summary": "Helped locally",
            }],
            "interests": [{"name": "Chess"}],
        }

        state = import_json_resume(document)

        self.assertEqual(state["full_name_en"], "Alex Example")
        self.assertEqual(state["location"], "New York, NY")
        self.assertEqual(state["experience_list"][0]["period"], "2022-01 - Present")
        self.assertEqual(state["education_list"][0]["major"], "BSc, Computer Science")
        self.assertEqual(state["core_skills"], "Programming, Python, SQL")
        self.assertEqual(state["certifications_list"][0]["issuer"], "Example")
        self.assertEqual(state["activities_list"][0]["description"], "Helped locally")
        self.assertEqual(state["interests"], "Chess")

    def test_round_trip_preserves_unmapped_json_resume_fields(self):
        document = {
            "$schema": "https://jsonresume.org/schema",
            "basics": {
                "name": "Alex Example",
                "url": "https://alex.example",
                "image": "https://alex.example/photo.png",
            },
            "projects": [{"name": "Open source", "keywords": ["Python"]}],
            "languages": [{"language": "English", "fluency": "Native"}],
            "awards": [{"title": "Community Award", "awarder": "Example Org"}],
            "publications": [{"name": "A Paper", "publisher": "Example Press"}],
            "references": [{"name": "A Colleague", "reference": "Great teammate."}],
            "meta": {"version": "1.0.0"},
            "future_section": {"kept": True},
        }

        state = import_json_resume(document)
        state["full_name_en"] = "Alex Updated"
        exported = serialize_json_resume(state)
        round_tripped = serialize_json_resume(import_json_resume(exported))

        for field in (
            "$schema",
            "projects",
            "languages",
            "awards",
            "publications",
            "references",
            "meta",
            "future_section",
        ):
            self.assertEqual(round_tripped[field], document[field])
        self.assertEqual(round_tripped["basics"]["name"], "Alex Updated")
        self.assertEqual(round_tripped["basics"]["url"], document["basics"]["url"])
        self.assertEqual(round_tripped["basics"]["image"], document["basics"]["image"])

    def test_round_trip_preserves_georesume_extension_and_omits_photo(self):
        state = {
            "full_name_en": "Alex Example",
            "full_name_local": "알렉스",
            "birth_date": date(1990, 4, 12),
            "email": "alex@example.com",
            "phone": "555-0100",
            "location": "Seoul, South Korea",
            "target_position": "Engineer",
            "expected_salary": "Negotiable",
            "employment_types": ["Full-time", "Remote"],
            "about_me": "Experienced engineer",
            "core_skills": "Python; SQL\nLeadership",
            "interests": "Chess, Hiking",
            "jasoseo_background": "Background text",
            "jasoseo_personality": "Personality text",
            "jasoseo_motivation": "Motivation text",
            "jasoseo_aspiration": "Career goals",
            "jasoseo_special_notes": "Additional notes",
            "extra_contacts": [{"id": "contact-id", "label": "GitHub", "value": "github.com/alex"}],
            "experience_list": [{
                "id": "work-id",
                "period": "Jan 2022 - Present",
                "company": "Example Inc.",
                "role": "Developer",
                "description": "Built tools",
            }],
            "education_list": [{
                "id": "education-id",
                "period": "Sep 2018 - Jun 2022",
                "institution": "Example University",
                "major": "Computer Science",
                "gpa": "3.8 / 4.0",
            }],
            "certifications_list": [{"id": "cert-id", "name": "Cloud Cert", "issuer": "Example", "date": "May 2024"}],
            "activities_list": [{
                "id": "activity-id",
                "period": "Mar 2023 - Aug 2023",
                "organization": "Community",
                "role": "Volunteer",
                "description": "Supported students",
            }],
            "photo_base64": "must-not-be-exported",
        }

        exported = serialize_json_resume(state)
        imported = import_json_resume(export_json_resume(MappingProxyType(state)))
        extension = exported["custom"]["georesume"]

        self.assertEqual(exported["basics"]["name"], "Alex Example")
        self.assertEqual(exported["work"][0]["startDate"], "2022-01")
        self.assertEqual(extension["full_name_local"], "알렉스")
        self.assertEqual(extension["birth_date"], "1990-04-12")
        self.assertEqual(extension["jasoseo"]["motivation"], "Motivation text")
        self.assertNotIn("image", exported["basics"])
        self.assertNotIn("photo_base64", json.dumps(exported))
        self.assertEqual(imported["full_name_local"], state["full_name_local"])
        self.assertEqual(imported["birth_date"], state["birth_date"])
        self.assertEqual(imported["expected_salary"], state["expected_salary"])
        self.assertEqual(imported["employment_types"], state["employment_types"])
        self.assertEqual(imported["core_skills"], state["core_skills"])
        self.assertEqual(imported["interests"], state["interests"])
        self.assertEqual(imported["experience_list"][0]["period"], state["experience_list"][0]["period"])
        self.assertEqual(imported["education_list"][0]["period"], state["education_list"][0]["period"])
        self.assertEqual(imported["activities_list"][0]["period"], state["activities_list"][0]["period"])

    def test_imports_legacy_profile_version_1(self):
        state = import_profile_json({
            "version": "1.0",
            "full_name_en": "Legacy Profile",
            "experience": [{"company": "Old Company", "role": "Engineer"}],
        })

        self.assertEqual(state["full_name_en"], "Legacy Profile")
        self.assertEqual(state["full_name_local"], "")
        self.assertIsNone(state["birth_date"])
        self.assertEqual(state["experience_list"][0]["company"], "Old Company")

    def test_rejects_invalid_json_resume_types(self):
        with self.assertRaisesRegex(ValueError, "work"):
            import_json_resume({"work": {"name": "not a list"}})
        with self.assertRaisesRegex(ValueError, "basics"):
            import_json_resume({"basics": []})
        with self.assertRaisesRegex(ValueError, "custom.georesume.birth_date"):
            import_json_resume({"custom": {"georesume": {"birth_date": "not-a-date"}}})

    def test_rejects_malformed_legacy_profile_items(self):
        with self.assertRaisesRegex(ValueError, "experience"):
            import_profile_json({"version": "1.0", "experience": ["wrong type"]})


if __name__ == "__main__":
    unittest.main()