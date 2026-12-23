"""
Automated unit and edge-case tests for ResumeIQ.
Uses only synthetic sample inputs (no personal resume data).
"""

import io
import unittest

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from utils.analyzer import (
    calculate_match,
    check_skill_proof,
    compare_jobs,
    extract_skills,
    generate_suggestions,
    load_skills,
    simulate_what_if_score,
)
from utils.background import build_animated_background_html
from utils.charts import (
    create_category_chart,
    create_multi_job_chart,
    create_score_donut_chart,
    get_chart_palette,
)
from utils.globe import build_skill_globe_html, pick_globe_skills
from utils.pdf_reader import extract_text_from_pdf


def _make_pdf_with_text(text: str) -> io.BytesIO:
    """Create an in-memory 1-page PDF containing selectable text."""
    writer = PdfWriter()
    page = writer.add_blank_page(612, 792)

    stream = DecodedStreamObject()
    safe_text = text.replace("(", "\\(").replace(")", "\\)")
    stream.set_data(f"BT /F1 12 Tf 72 720 Td ({safe_text}) Tj ET".encode("latin-1"))

    font = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        }
    )
    page[NameObject("/Resources")] = DictionaryObject(
        {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})}
    )
    page[NameObject("/Contents")] = writer._add_object(stream)

    buffer = io.BytesIO()
    writer.write(buffer)
    buffer.seek(0)
    return buffer


class TestPdfReaderEdgeCases(unittest.TestCase):
    def test_valid_text_pdf(self):
        pdf_file = _make_pdf_with_text("Sample Candidate Python SQL")
        text, pages, error = extract_text_from_pdf(pdf_file)
        self.assertIsNone(error)
        self.assertEqual(pages, 1)
        self.assertIn("Sample Candidate Python SQL", text)

    def test_scanned_or_blank_pdf_returns_empty_text(self):
        writer = PdfWriter()
        writer.add_blank_page(612, 792)
        buffer = io.BytesIO()
        writer.write(buffer)

        text, pages, error = extract_text_from_pdf(buffer)
        self.assertIsNone(error)
        self.assertEqual(pages, 1)
        self.assertEqual(text, "")

    def test_empty_zero_byte_file_returns_error(self):
        text, pages, error = extract_text_from_pdf(io.BytesIO(b""))
        self.assertEqual(text, "")
        self.assertEqual(pages, 0)
        self.assertIsNotNone(error)

    def test_damaged_or_invalid_pdf_returns_error(self):
        text, pages, error = extract_text_from_pdf(io.BytesIO(b"not a real pdf"))
        self.assertEqual(text, "")
        self.assertEqual(pages, 0)
        self.assertIsNotNone(error)

    def test_encrypted_pdf_returns_error(self):
        writer = PdfWriter()
        writer.add_blank_page(612, 792)
        writer.encrypt("sample-password")
        buffer = io.BytesIO()
        writer.write(buffer)

        text, pages, error = extract_text_from_pdf(buffer)
        self.assertEqual(text, "")
        self.assertEqual(pages, 0)
        self.assertIsNotNone(error)


class TestSkillMatchingAndScoring(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skills_db = load_skills()

    def test_whole_word_case_insensitive_and_special_symbols(self):
        sample = (
            "Looking for python, streamlit, c++, C#, node.js, "
            "JavaScript, and project\nmanagement."
        )
        found = extract_skills(sample, self.skills_db)
        tech = found["Programming & Tech"]
        self.assertEqual(
            tech,
            ["Python", "C++", "C#", "JavaScript", "Node.js", "Streamlit"],
        )
        self.assertNotIn("Java", tech)
        self.assertNotIn("C", tech)
        self.assertEqual(found["Business & Management"], ["Project Management"])

    def test_c_and_cpp_both_match_when_written_together(self):
        found = extract_skills("Embedded C/C++ engineer", self.skills_db)
        self.assertEqual(found["Programming & Tech"], ["C", "C++"])

    def test_no_known_skills_in_job_description(self):
        resume_skills = extract_skills("Python SQL", self.skills_db)
        job_skills = extract_skills(
            "Looking for a friendly teammate to join our office.",
            self.skills_db,
        )
        result = calculate_match(resume_skills, job_skills)
        self.assertEqual(result["total_job_skills"], 0)
        self.assertIsNone(result["score"])
        self.assertEqual(result["matched_skills"], {})
        self.assertEqual(result["missing_skills"], {})

    def test_partial_and_full_match_scores(self):
        resume_skills = extract_skills("Python SQL", self.skills_db)
        job_skills = extract_skills("Python SQL Docker", self.skills_db)

        partial = calculate_match(resume_skills, job_skills)
        self.assertEqual(partial["score"], 66.7)
        self.assertEqual(partial["matched_count"], 2)
        self.assertEqual(partial["missing_count"], 1)
        self.assertEqual(
            partial["missing_skills"], {"Programming & Tech": ["Docker"]}
        )

        full = calculate_match(job_skills, job_skills)
        self.assertEqual(full["score"], 100.0)
        self.assertEqual(full["missing_count"], 0)


class TestHeadingsOnlyAndSuggestions(unittest.TestCase):
    def test_section_words_in_sentences_do_not_count_as_headings(self):
        prose_only_resume = (
            "candidate@example.com\n"
            "I gained experience in education while working on projects "
            "using Python skills and built analyzed developed tools by 20%."
        )
        match_none = {
            "score": None,
            "matched_skills": {},
            "missing_skills": {},
            "matched_count": 0,
            "missing_count": 0,
            "total_job_skills": 0,
        }
        suggestions = generate_suggestions(prose_only_resume, match_none)
        section_item = suggestions["resume_checklist"][1]
        self.assertEqual(section_item["status"], "warning")
        for heading in ("Experience", "Education", "Skills", "Projects"):
            self.assertIn(heading, section_item["message"])

    def test_standalone_headings_are_detected(self):
        heading_resume = (
            "candidate@example.com\n"
            "EXPERIENCE\n"
            + " ".join(["built developed analyzed improved automated"] * 35)
            + " improved speed by 20%.\n"
            "Education\n"
            "B.S. Computer Science\n"
            "Technical Skills:\n"
            "Python, SQL\n"
            "## Projects\n"
            "Resume analyzer tool"
        )
        match_full = {
            "score": 100.0,
            "matched_skills": {"Programming & Tech": ["Python"]},
            "missing_skills": {},
            "matched_count": 1,
            "missing_count": 0,
            "total_job_skills": 1,
        }
        suggestions = generate_suggestions(heading_resume, match_full)
        self.assertTrue(
            all(item["status"] == "success" for item in suggestions["skill_guidance"])
        )
        self.assertTrue(
            all(item["status"] == "success" for item in suggestions["resume_checklist"])
        )

    def test_missing_skills_guidance_never_tells_user_to_claim_unowned_skills(self):
        match_low = {
            "score": 33.3,
            "matched_skills": {"Programming & Tech": ["Python"]},
            "missing_skills": {"Programming & Tech": ["SQL", "Docker"]},
            "matched_count": 1,
            "missing_count": 2,
            "total_job_skills": 3,
        }
        suggestions = generate_suggestions("Sample Candidate Python", match_low)
        missing_msg = suggestions["skill_guidance"][1]["message"]
        self.assertIn("Never claim skills you do not have", missing_msg)


class TestSkillProofCheck(unittest.TestCase):
    def test_evidence_sections_vs_only_mentioned(self):
        sample_resume = (
            "Summary\n"
            "Motivated developer familiar with Docker and Python.\n"
            "Skills\n"
            "Python, SQL, Docker, Tableau\n"
            "Projects\n"
            "Built a web dashboard using Python and SQL.\n"
            "Certifications\n"
            "AWS Certified Cloud Practitioner"
        )
        matched = {
            "Programming & Tech": ["Python", "SQL", "Docker", "AWS"],
            "Data & Analytics": ["Tableau"],
        }
        proof = {item["skill"]: item for item in check_skill_proof(sample_resume, matched)}

        self.assertEqual(proof["Python"]["label"], "Backed by evidence")
        self.assertEqual(proof["Python"]["section"], "Projects")
        self.assertIn("Built a web dashboard using Python", proof["Python"]["line"])

        self.assertEqual(proof["AWS"]["label"], "Backed by evidence")
        self.assertEqual(proof["AWS"]["section"], "Certifications")

        self.assertEqual(proof["Docker"]["label"], "Only mentioned")
        self.assertEqual(proof["Docker"]["section"], "Summary")

        self.assertEqual(proof["Tableau"]["label"], "Only mentioned")
        self.assertEqual(proof["Tableau"]["section"], "Skills")
        self.assertEqual(proof["Tableau"]["line"], "Python, SQL, Docker, Tableau")

    def test_experience_section_counts_as_evidence_and_wrapped_skill_matches(self):
        sample_resume = (
            "Work Experience\n"
            "Led cross-functional project\n"
            "management for launch.\n"
        )
        matched = {"Business & Management": ["Project Management"]}
        proof = check_skill_proof(sample_resume, matched)
        self.assertEqual(len(proof), 1)
        self.assertEqual(proof[0]["label"], "Backed by evidence")
        self.assertEqual(proof[0]["section"], "Experience")
        self.assertIn("project management", proof[0]["line"].lower())


class TestWhatIfSimulator(unittest.TestCase):
    def test_hypothetical_score_updates_without_changing_real_score(self):
        match_result = {
            "score": 50.0,
            "matched_skills": {"Programming & Tech": ["Python", "SQL"]},
            "missing_skills": {"Programming & Tech": ["Docker", "AWS"]},
            "matched_count": 2,
            "missing_count": 2,
            "total_job_skills": 4,
        }
        sim = simulate_what_if_score(match_result, ["Docker"])
        self.assertEqual(sim["real_score"], 50.0)
        self.assertEqual(sim["simulated_score"], 75.0)
        self.assertEqual(sim["delta"], 25.0)
        self.assertEqual(sim["simulated_matched_count"], 3)
        # Ensure original match_result dict was not modified
        self.assertEqual(match_result["score"], 50.0)
        self.assertEqual(match_result["matched_count"], 2)

    def test_simulator_ignores_unknown_or_empty_skills(self):
        match_result = {
            "score": None,
            "matched_skills": {},
            "missing_skills": {},
            "matched_count": 0,
            "missing_count": 0,
            "total_job_skills": 0,
        }
        sim = simulate_what_if_score(match_result, ["Docker"])
        self.assertIsNone(sim["real_score"])
        self.assertIsNone(sim["simulated_score"])
        self.assertEqual(sim["added_count"], 0)


class TestMultiJobCompare(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skills_db = load_skills()

    def test_ranks_up_to_three_jobs_and_lists_missing_skills(self):
        resume_skills = extract_skills("Python SQL Git", self.skills_db)
        jobs = [
            {"title": "Low Match Role", "description": "Python Docker AWS Kubernetes"},
            {"title": "Best Match Role", "description": "Python SQL"},
            {"title": "Medium Match Role", "description": "Python SQL Docker"},
            {"title": "Fourth Ignored", "description": "Python"},
        ]
        ranked = compare_jobs(resume_skills, jobs, self.skills_db)

        self.assertEqual(len(ranked), 3)
        self.assertEqual([item["title"] for item in ranked], [
            "Best Match Role",
            "Medium Match Role",
            "Low Match Role",
        ])
        self.assertEqual([item["rank"] for item in ranked], [1, 2, 3])
        self.assertEqual(ranked[0]["score"], 100.0)
        self.assertEqual(ranked[0]["missing_skills_flat"], [])
        self.assertEqual(ranked[1]["score"], 66.7)
        self.assertEqual(ranked[1]["missing_skills_flat"], ["Docker"])
        self.assertEqual(ranked[2]["score"], 25.0)
        self.assertEqual(
            ranked[2]["missing_skills_flat"], ["Docker", "Kubernetes", "AWS"]
        )

    def test_skips_blank_descriptions_and_places_unscored_last(self):
        resume_skills = extract_skills("Python", self.skills_db)
        jobs = [
            {"title": "No Known Skills", "description": "Looking for great attitude"},
            {"title": "Empty", "description": "   "},
            {"title": "Python Role", "description": "Python SQL"},
        ]
        ranked = compare_jobs(resume_skills, jobs, self.skills_db)
        self.assertEqual(len(ranked), 2)
        self.assertEqual(ranked[0]["title"], "Python Role")
        self.assertEqual(ranked[0]["score"], 50.0)
        self.assertEqual(ranked[1]["title"], "No Known Skills")
        self.assertIsNone(ranked[1]["score"])

        for dark_mode in (False, True):
            fig = create_multi_job_chart(ranked, dark_mode=dark_mode)
            buf = io.BytesIO()
            fig.savefig(buf, format="png")
            plt.close(fig)
            self.assertGreater(buf.tell(), 0)


class TestCharts(unittest.TestCase):
    def test_charts_render_to_png_for_all_match_states(self):
        cases = [
            {
                "score": 66.7,
                "matched_skills": {"Programming & Tech": ["Python", "SQL"]},
                "missing_skills": {"Data & Analytics": ["Tableau"]},
                "matched_count": 2,
                "missing_count": 1,
                "total_job_skills": 3,
            },
            {
                "score": 100.0,
                "matched_skills": {"Programming & Tech": ["Python"]},
                "missing_skills": {},
                "matched_count": 1,
                "missing_count": 0,
                "total_job_skills": 1,
            },
            {
                "score": 0.0,
                "matched_skills": {},
                "missing_skills": {"Soft Skills": ["Leadership"]},
                "matched_count": 0,
                "missing_count": 1,
                "total_job_skills": 1,
            },
            {
                "score": None,
                "matched_skills": {},
                "missing_skills": {},
                "matched_count": 0,
                "missing_count": 0,
                "total_job_skills": 0,
            },
        ]
        for dark_mode in (False, True):
            for case in cases:
                for fig in (
                    create_score_donut_chart(case, dark_mode=dark_mode),
                    create_category_chart(case, dark_mode=dark_mode),
                ):
                    buf = io.BytesIO()
                    fig.savefig(buf, format="png")
                    plt.close(fig)
                    self.assertGreater(buf.tell(), 0)

    def test_light_and_dark_palettes_have_distinct_backgrounds(self):
        light = get_chart_palette(dark_mode=False)
        dark = get_chart_palette(dark_mode=True)
        self.assertNotEqual(light["bg"], dark["bg"])
        self.assertNotEqual(light["text"], dark["text"])
        self.assertEqual(light["text"], "#2B2A4C")
        self.assertEqual(light["matched"], "#1D4ED8")
        self.assertEqual(light["missing"], "#BE185D")
        self.assertEqual(dark["matched"], "#22D3EE")
        self.assertEqual(dark["missing"], "#F472B6")
        self.assertEqual(dark["neutral"], "#A855F7")


class TestSkillGlobeBanner(unittest.TestCase):
    def test_globe_html_matches_themes_and_reduced_motion(self):
        skills_db = load_skills()
        picked = pick_globe_skills(skills_db, limit=14)
        self.assertEqual(len(picked), 14)

        light_html = build_skill_globe_html(
            skills_db, dark_mode=False, enable_animations=True
        )
        self.assertIn("<canvas", light_html)
        self.assertIn("prefers-reduced-motion: reduce", light_html)
        self.assertIn("Space Grotesk", light_html)
        self.assertIn("Inter", light_html)
        self.assertIn("#FBCFE8", light_html)
        self.assertIn("#BFDBFE", light_html)
        self.assertIn("#2B2A4C", light_html)
        self.assertIn("#1D4ED8", light_html)
        self.assertIn("#BE185D", light_html)

        dark_html = build_skill_globe_html(
            skills_db, dark_mode=True, enable_animations=False
        )
        self.assertIn("#22D3EE", dark_html)
        self.assertIn("#F472B6", dark_html)
        self.assertIn("#A855F7", dark_html)
        self.assertIn("const animationsEnabled = false;", dark_html)


class TestAnimatedBackground(unittest.TestCase):
    def test_background_non_blocking_and_respects_reduced_motion_and_toggle(self):
        dark_bg = build_animated_background_html(
            dark_mode=True, enable_animations=True
        )
        self.assertIn("pointer-events: none;", dark_bg)
        self.assertIn("z-index: 0;", dark_bg)
        self.assertIn("prefers-reduced-motion: reduce", dark_bg)
        self.assertIn('const themeMode = "dark";', dark_bg)
        self.assertIn("const animationsEnabled = true;", dark_bg)

        light_bg = build_animated_background_html(
            dark_mode=False, enable_animations=False
        )
        self.assertIn('const themeMode = "light";', light_bg)
        self.assertIn("const animationsEnabled = false;", light_bg)


if __name__ == "__main__":
    unittest.main()
