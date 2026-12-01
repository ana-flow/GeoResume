import unittest

from core.resume_renderer import build_resume_context, render_resume_html


class KoreanJasoseoRenderingTests(unittest.TestCase):
    def render_jasoseo(self, **values):
        context = build_resume_context({})
        context["jasoseo"].update(values)
        return render_resume_html("KR", context)[1]

    def test_us_contact_line_uses_a_rendered_bullet_separator(self):
        context = build_resume_context({"location": "Seoul", "phone": "+82 10-1234-5678"})

        rendered = render_resume_html("US", context)[1]

        self.assertIn("Seoul • +82 10-1234-5678", rendered)
        self.assertNotIn("Seoul &amp;bull; +82 10-1234-5678", rendered)

    def test_whitespace_only_fields_do_not_render_autobiography(self):
        rendered = self.render_jasoseo(
            background=" \t\n",
            personality=" ",
            motivation="\t",
            aspiration="\n ",
            special_notes="  ",
        )

        self.assertNotIn("자 기 소 개 서", rendered)

    def test_whitespace_only_field_does_not_render_empty_subsection(self):
        rendered = self.render_jasoseo(background="  ", personality="Team player")

        self.assertNotIn("Background &amp; Upbringing", rendered)
        self.assertIn("Personality &amp; Strengths", rendered)
        self.assertIn("Team player", rendered)


if __name__ == "__main__":
    unittest.main()