"""
ResumeIQ - Smart Resume Analyzer and Job Matcher
Phase 7: Matplotlib Charts & Modern Professional UI
"""

import html
import json

import matplotlib.pyplot as plt
import streamlit as st
import streamlit.components.v1 as components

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
)
from utils.globe import build_skill_globe_html
from utils.pdf_reader import extract_text_from_pdf


def apply_custom_styling(dark_mode: bool, enable_animations: bool) -> None:
    """Apply fonts, Light/Dark glass cards, hover effects, alerts, and tags."""
    if dark_mode:
        theme = {
            "app_bg": "#050816",
            "sidebar_bg": "rgba(7, 11, 30, 0.92)",
            "card_bg": "rgba(13, 20, 43, 0.78)",
            "input_bg": "#090F24",
            "header_bg": "linear-gradient(135deg, rgba(13, 20, 43, 0.92) 0%, rgba(30, 20, 62, 0.92) 100%)",
            "border": "rgba(168, 85, 247, 0.38)",
            "hover_border": "rgba(34, 211, 238, 0.65)",
            "shadow": "0 4px 24px rgba(168, 85, 247, 0.14), 0 0 16px rgba(34, 211, 238, 0.08)",
            "hover_shadow": "0 10px 32px rgba(34, 211, 238, 0.22), 0 0 22px rgba(244, 114, 182, 0.16)",
            "text": "#F8FAFC",
            "muted": "#A5B4FC",
            "accent": "#22D3EE",
            "progress_fg": "linear-gradient(90deg, #A855F7 0%, #22D3EE 55%, #F472B6 100%)",
            "code_bg": "rgba(168, 85, 247, 0.22)",
            "code_fg": "#E9D5FF",
            "btn_bg": "rgba(15, 23, 42, 0.9)",
            "btn_hover": "rgba(46, 16, 101, 0.85)",
            "primary_bg": "linear-gradient(135deg, #7C3AED 0%, #06B6D4 100%)",
            "primary_hover": "linear-gradient(135deg, #9333EA 0%, #EC4899 100%)",
            "matched_bg": "rgba(8, 51, 68, 0.85)",
            "matched_fg": "#67E8F9",
            "matched_bd": "#22D3EE",
            "missing_bg": "rgba(80, 7, 36, 0.80)",
            "missing_fg": "#F9A8D4",
            "missing_bd": "#F472B6",
            "neutral_bg": "rgba(46, 16, 101, 0.80)",
            "neutral_fg": "#DDD6FE",
            "neutral_bd": "#A855F7",
            "info_bg": "#0C1E3E",
            "info_fg": "#E0F2FE",
            "info_bd": "#22D3EE",
            "success_bg": "#052E2B",
            "success_fg": "#CCFBF1",
            "success_bd": "#10B981",
            "warning_bg": "#3B1707",
            "warning_fg": "#FEF3C7",
            "warning_bd": "#F59E0B",
            "error_bg": "#3F0B19",
            "error_fg": "#FFE4E6",
            "error_bd": "#F472B6",
        }
    else:
        theme = {
            "app_bg": "#FFF5F9",
            "sidebar_bg": "rgba(255, 255, 255, 0.94)",
            "card_bg": "rgba(255, 255, 255, 0.90)",
            "input_bg": "#FFFFFF",
            "header_bg": "linear-gradient(135deg, #FBCFE8 0%, #BFDBFE 100%)",
            "border": "#F9A8D4",
            "hover_border": "#1D4ED8",
            "shadow": "0 4px 16px rgba(43, 42, 76, 0.06)",
            "hover_shadow": "0 8px 24px rgba(29, 78, 216, 0.12), 0 0 14px rgba(249, 168, 212, 0.25)",
            "text": "#2B2A4C",
            "muted": "#BE185D",
            "accent": "#1D4ED8",
            "progress_fg": "linear-gradient(90deg, #BE185D 0%, #1D4ED8 100%)",
            "code_bg": "#DBEAFE",
            "code_fg": "#1D4ED8",
            "btn_bg": "#FFFFFF",
            "btn_hover": "#DBEAFE",
            "primary_bg": "linear-gradient(135deg, #1D4ED8 0%, #BE185D 100%)",
            "primary_hover": "linear-gradient(135deg, #1E40AF 0%, #9D174D 100%)",
            "matched_bg": "#DBEAFE",
            "matched_fg": "#1D4ED8",
            "matched_bd": "#93C5FD",
            "missing_bg": "#FCE7F3",
            "missing_fg": "#BE185D",
            "missing_bd": "#F9A8D4",
            "neutral_bg": "#FFF5F9",
            "neutral_fg": "#2B2A4C",
            "neutral_bd": "#BFDBFE",
            "info_bg": "#DBEAFE",
            "info_fg": "#2B2A4C",
            "info_bd": "#1D4ED8",
            "success_bg": "#DCFCE7",
            "success_fg": "#2B2A4C",
            "success_bd": "#22C55E",
            "warning_bg": "#FCE7F3",
            "warning_fg": "#2B2A4C",
            "warning_bd": "#F9A8D4",
            "error_bg": "#FFE4E6",
            "error_fg": "#881337",
            "error_bd": "#BE185D",
        }

    hover_transform = "translateY(-2px)" if enable_animations else "none"
    transition_rule = (
        "transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;"
        if enable_animations
        else "transition: none;"
    )

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap');

        [data-testid="stAppViewContainer"] {{
            background-color: {theme["app_bg"]};
            color: {theme["text"]};
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        }}
        [data-testid="stMain"] {{
            background: transparent !important;
            position: relative;
            z-index: 1;
        }}
        [data-testid="stHeader"],
        [data-testid="stToolbar"] {{
            background: transparent !important;
            color: {theme["text"]};
            z-index: 2;
        }}
        [data-testid="stSidebar"] {{
            background-color: {theme["sidebar_bg"]} !important;
            backdrop-filter: blur(12px);
            border-right: 1px solid {theme["border"]};
            position: relative;
            z-index: 2;
        }}
        [data-testid="stAppViewContainer"] h1,
        [data-testid="stAppViewContainer"] h2,
        [data-testid="stAppViewContainer"] h3,
        [data-testid="stAppViewContainer"] h4,
        [data-testid="stAppViewContainer"] h5,
        [data-testid="stAppViewContainer"] h6,
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        .hero-banner h1 {{
            font-family: 'Space Grotesk', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
            color: {theme["text"]};
        }}
        [data-testid="stAppViewContainer"] p,
        [data-testid="stAppViewContainer"] label,
        [data-testid="stAppViewContainer"] li,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label,
        [data-testid="stCheckbox"] p,
        [data-testid="stRadio"] p,
        [data-testid="stToggle"] p,
        [data-testid="stMetricValue"],
        [data-testid="stMetricLabel"],
        textarea, input, button {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            color: {theme["text"]};
        }}
        [data-testid="stCaptionContainer"] p,
        [data-testid="stFileUploaderDropzoneInstructions"] small {{
            color: {theme["muted"]} !important;
        }}
        .block-container {{
            padding-top: 1.5rem;
            padding-bottom: 2.5rem;
        }}
        .hero-banner {{
            background: {theme["header_bg"]};
            border: 1px solid {theme["border"]};
            border-radius: 18px;
            padding: 1.6rem 2rem;
            margin-bottom: 1rem;
            text-align: center;
            box-shadow: {theme["shadow"]};
        }}
        .hero-banner h1 {{
            margin: 0 0 0.4rem 0;
            font-size: 2.15rem;
            color: {theme["text"]} !important;
        }}
        .hero-banner p {{
            margin: 0 auto;
            max-width: 680px;
            font-size: 1rem;
            color: {theme["text"]} !important;
        }}
        hr {{
            border-color: {theme["border"]};
        }}
        [data-testid="stVerticalBlockBorderWrapper"] {{
            background: {theme["card_bg"]};
            backdrop-filter: blur(12px);
            border-color: {theme["border"]};
            border-radius: 16px;
            box-shadow: {theme["shadow"]};
            {transition_rule}
        }}
        [data-testid="stVerticalBlockBorderWrapper"]:hover {{
            border-color: {theme["hover_border"]};
            box-shadow: {theme["hover_shadow"]};
            transform: {hover_transform};
        }}
        [data-testid="stExpander"],
        [data-testid="stExpander"] details,
        [data-testid="stExpander"] summary {{
            background: {theme["card_bg"]};
            backdrop-filter: blur(10px);
            border-color: {theme["border"]};
            color: {theme["text"]};
            border-radius: 12px;
        }}
        [data-testid="stExpander"] summary svg {{
            fill: {theme["text"]};
            color: {theme["text"]};
        }}
        [data-baseweb="textarea"],
        [data-baseweb="base-input"] {{
            background-color: {theme["input_bg"]} !important;
            border-color: {theme["border"]} !important;
            border-radius: 10px !important;
        }}
        textarea, input {{
            background-color: {theme["input_bg"]} !important;
            color: {theme["text"]} !important;
            caret-color: {theme["text"]} !important;
        }}
        textarea::placeholder,
        input::placeholder {{
            color: {theme["muted"]} !important;
            opacity: 0.8 !important;
        }}
        [data-testid="stFileUploader"] section,
        [data-testid="stFileUploaderDropzone"] {{
            background-color: {theme["input_bg"]} !important;
            border: 1.5px dashed {theme["border"]} !important;
            border-radius: 12px !important;
            color: {theme["text"]} !important;
        }}
        [data-testid="stFileUploader"] *:not(button):not(button *),
        [data-testid="stFileUploaderDropzone"] *:not(button):not(button *) {{
            color: {theme["text"]} !important;
        }}
        [data-testid="stFileUploaderDropzone"] small,
        [data-testid="stFileUploaderDropzoneInstructions"] span {{
            color: {theme["muted"]} !important;
        }}
        [data-testid="stFileUploader"] button,
        [data-testid="stFileUploaderDropzone"] button,
        button[kind="secondary"] {{
            background-color: {theme["btn_bg"]} !important;
            color: {theme["text"]} !important;
            border: 1px solid {theme["border"]} !important;
            border-radius: 8px !important;
            {transition_rule}
        }}
        [data-testid="stFileUploader"] button svg,
        [data-testid="stFileUploaderDropzone"] button svg {{
            fill: {theme["text"]} !important;
            color: {theme["text"]} !important;
        }}
        button[kind="secondary"]:hover,
        [data-testid="stFileUploader"] button:hover,
        [data-testid="stFileUploaderDropzone"] button:hover {{
            background-color: {theme["btn_hover"]} !important;
            border-color: {theme["hover_border"]} !important;
        }}
        button[kind="primary"] {{
            background: {theme["primary_bg"]} !important;
            border: 1px solid {theme["hover_border"]} !important;
            color: #FFFFFF !important;
            border-radius: 12px !important;
            {transition_rule}
        }}
        button[kind="primary"]:hover {{
            background: {theme["primary_hover"]} !important;
            transform: {hover_transform};
            box-shadow: {theme["hover_shadow"]};
        }}
        button[kind="primary"] p,
        button[kind="primary"] span {{
            color: #FFFFFF !important;
        }}
        button[data-baseweb="tab"] {{
            color: {theme["muted"]};
        }}
        button[data-baseweb="tab"][aria-selected="true"] {{
            color: {theme["accent"]};
            font-weight: 700;
        }}
        [data-baseweb="tab-highlight"] {{
            background-color: {theme["accent"]} !important;
        }}
        [data-testid="stProgress"] [role="progressbar"] > div > div {{
            background: {theme["progress_fg"]} !important;
        }}
        p code, li code {{
            background-color: {theme["code_bg"]};
            color: {theme["code_fg"]};
            padding: 0.1rem 0.35rem;
            border-radius: 0.35rem;
        }}
        [data-testid="stAlert"] {{
            background-color: transparent !important;
        }}
        [data-testid="stAlertContainer"] {{
            border-radius: 12px !important;
            border-width: 1px !important;
            border-style: solid !important;
        }}
        [data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) {{
            background-color: {theme["info_bg"]} !important;
            border-color: {theme["info_bd"]} !important;
        }}
        [data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) * {{
            color: {theme["info_fg"]} !important;
        }}
        [data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) {{
            background-color: {theme["success_bg"]} !important;
            border-color: {theme["success_bd"]} !important;
        }}
        [data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) * {{
            color: {theme["success_fg"]} !important;
        }}
        [data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) {{
            background-color: {theme["warning_bg"]} !important;
            border-color: {theme["warning_bd"]} !important;
        }}
        [data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) * {{
            color: {theme["warning_fg"]} !important;
        }}
        [data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) {{
            background-color: {theme["error_bg"]} !important;
            border-color: {theme["error_bd"]} !important;
        }}
        [data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) * {{
            color: {theme["error_fg"]} !important;
        }}
        [data-testid="stAlertContainer"] code {{
            background-color: rgba(15, 23, 42, 0.18) !important;
            color: inherit !important;
        }}
        .skill-tag-group {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.4rem;
            margin: 0.3rem 0 0.8rem 0;
        }}
        .skill-tag {{
            display: inline-block;
            padding: 0.24rem 0.65rem;
            border-radius: 999px;
            font-size: 0.85rem;
            font-weight: 600;
            border: 1px solid transparent;
            {transition_rule}
        }}
        .skill-tag:hover {{
            transform: {hover_transform};
        }}
        .skill-tag-matched {{
            background-color: {theme["matched_bg"]};
            color: {theme["matched_fg"]};
            border-color: {theme["matched_bd"]};
        }}
        .skill-tag-missing {{
            background-color: {theme["missing_bg"]};
            color: {theme["missing_fg"]};
            border-color: {theme["missing_bd"]};
        }}
        .skill-tag-neutral {{
            background-color: {theme["neutral_bg"]};
            color: {theme["neutral_fg"]};
            border-color: {theme["neutral_bd"]};
        }}
        @media (prefers-reduced-motion: reduce) {{
            [data-testid="stVerticalBlockBorderWrapper"],
            button[kind="primary"],
            button[kind="secondary"],
            .skill-tag {{
                transition: none !important;
                transform: none !important;
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar(
    skills_by_category: dict[str, list[str]] | None,
) -> tuple[bool, bool, bool]:
    """Render theme, globe, animation toggles, guidance, and stats in sidebar."""
    with st.sidebar:
        st.title("📄 ResumeIQ")
        st.caption("Smart Resume Analyzer & Job Matcher")

        theme_choice = st.radio(
            "Appearance",
            options=["Light", "Dark"],
            horizontal=True,
            key="theme_mode",
        )
        show_globe = st.toggle(
            "Show Skill Globe",
            value=True,
            key="show_globe",
            help="Show or hide the interactive 3D Skill Globe banner.",
        )
        enable_animations = st.toggle(
            "Enable Animations",
            value=True,
            key="enable_animations",
            help="Turn background and auto-rotation animations on or off.",
        )
        st.divider()

        st.markdown("### How It Works")
        st.markdown(
            "1. **Upload** your text-based PDF resume.\n"
            "2. **Paste** the target job description.\n"
            "3. **Click Analyze** to view your match score, charts, "
            "missing skills, and honest improvement tips."
        )
        st.divider()

        st.markdown("### Skills Database")
        if skills_by_category is not None:
            category_count = len(skills_by_category)
            skill_count = sum(len(s) for s in skills_by_category.values())
            col_a, col_b = st.columns(2)
            col_a.metric("Categories", category_count)
            col_b.metric("Skills", skill_count)
        else:
            st.warning("Could not load data/skills.json.")

        st.divider()
        st.info(
            "**Honest Matching:** ResumeIQ only checks skills from "
            "`data/skills.json` using rule-based Python logic and never "
            "suggests claiming skills you do not have."
        )

    return theme_choice == "Dark", show_globe, enable_animations


def render_skill_tags(skills: list[str], variant: str = "neutral") -> None:
    """Render a list of skills as colored, rounded pill tags."""
    tags_html = "".join(
        f'<span class="skill-tag skill-tag-{variant}">{html.escape(skill)}</span>'
        for skill in skills
    )
    st.markdown(
        f'<div class="skill-tag-group">{tags_html}</div>',
        unsafe_allow_html=True,
    )


def display_skills_column(
    column,
    heading: str,
    grouped_skills: dict[str, list[str]],
    empty_message: str,
    empty_is_positive: bool = False,
    tag_variant: str = "neutral",
) -> None:
    """Render detected skills grouped by category inside a rounded card."""
    total_found = sum(len(skills) for skills in grouped_skills.values())

    with column:
        with st.container(border=True):
            st.markdown(f"#### {heading} ({total_found})")
            if total_found == 0:
                if empty_is_positive:
                    st.success(empty_message)
                else:
                    st.info(empty_message)
                return

            for category, skills in grouped_skills.items():
                st.markdown(f"**{category}**")
                render_skill_tags(skills, variant=tag_variant)


def display_suggestions(suggestions: dict[str, list[dict[str, str]]]) -> None:
    """Render rule-based improvement suggestions in two bordered cards."""
    renderers = {
        "success": st.success,
        "info": st.info,
        "warning": st.warning,
    }

    guidance_col, checklist_col = st.columns(2)

    with guidance_col:
        with st.container(border=True):
            st.markdown("#### Skill-Gap Guidance")
            for item in suggestions["skill_guidance"]:
                renderers[item["status"]](item["message"])

    with checklist_col:
        with st.container(border=True):
            st.markdown("#### General Resume Checklist")
            for item in suggestions["resume_checklist"]:
                renderers[item["status"]](item["message"])


def display_skill_proof(proof_items: list[dict[str, str]]) -> None:
    """Render Skill Proof Check cards showing section, exact line, and label."""
    with st.container(border=True):
        st.markdown("#### Skill Proof Check")
        st.caption(
            "Skills found under Experience, Projects, or Certifications are "
            "labeled 'Backed by evidence'; skills found elsewhere are labeled "
            "'Only mentioned'."
        )
        if not proof_items:
            st.info("No matched skills to verify yet.")
            return

        backed_count = sum(
            1 for item in proof_items if item["label"] == "Backed by evidence"
        )
        mentioned_count = len(proof_items) - backed_count

        c1, c2 = st.columns(2)
        c1.metric("Backed by evidence", backed_count)
        c2.metric("Only mentioned", mentioned_count)

        for item in proof_items:
            variant = (
                "matched"
                if item["label"] == "Backed by evidence"
                else "missing"
            )
            skill_html = html.escape(item["skill"])
            label_html = html.escape(item["label"])
            section_html = html.escape(item["section"])
            line_html = html.escape(item["line"])
            st.markdown(
                f"""
                <div style="padding: 0.6rem 0; border-top: 1px solid rgba(148, 163, 184, 0.25);">
                    <strong>{skill_html}</strong> &nbsp;
                    <span class="skill-tag skill-tag-{variant}">{label_html}</span>
                    &nbsp; <span>Section: <strong>{section_html}</strong></span><br/>
                    <span style="opacity: 0.88; font-size: 0.92rem;">Line: &ldquo;{line_html}&rdquo;</span>
                </div>
                """,
                unsafe_allow_html=True,
            )


def display_what_if_simulator(match_result: dict, analysis_id: int) -> None:
    """
    Let users tick missing skills they plan to learn and preview a hypothetical
    match score while keeping the real score unchanged.
    """
    with st.container(border=True):
        st.markdown("#### What-If Score Simulator (Hypothetical Preview)")
        st.info(
            "**Hypothetical Preview Only:** Tick missing skills you plan to "
            "learn and practice. Your **real match score stays unchanged**."
        )

        missing_pairs = [
            (category, skill)
            for category, skills in match_result["missing_skills"].items()
            for skill in skills
        ]
        if not missing_pairs:
            st.success(
                "You already match 100% of the detected job skills—there are "
                "no missing skills to simulate."
            )
            return

        st.markdown("**Select missing skills you plan to learn:**")
        cols = st.columns(3)
        selected_skills: list[str] = []
        for idx, (category, skill) in enumerate(missing_pairs):
            with cols[idx % 3]:
                checked = st.checkbox(
                    f"{skill} ({category})",
                    key=f"sim_{analysis_id}_{skill}",
                )
                if checked:
                    selected_skills.append(skill)

        sim = simulate_what_if_score(match_result, selected_skills)

        st.divider()
        real_col, sim_col, count_col = st.columns(3)
        real_col.metric("Real Score (Unchanged)", f"{sim['real_score']:.1f}%")
        delta_text = f"+{sim['delta']:.1f}%" if sim["delta"] > 0 else None
        sim_col.metric(
            "Hypothetical Score",
            f"{sim['simulated_score']:.1f}%",
            delta=delta_text,
        )
        count_col.metric(
            "Hypothetical Matched",
            f"{sim['simulated_matched_count']} / {sim['total_job_skills']}",
        )
        st.progress(sim["simulated_score"] / 100)
        st.caption(
            f"Hypothetical preview with {sim['added_count']} planned skill(s) "
            f"added. Real resume score remains {sim['real_score']:.1f}%."
        )


def display_extracted_text_expander(resume_text: str) -> None:
    """Show the extracted resume text inside a collapsible panel."""
    with st.expander("View Extracted Resume Text", expanded=False):
        st.text_area(
            label="Extracted Resume Text",
            value=resume_text,
            height=300,
            label_visibility="collapsed",
        )


def _extract_valid_resume(
    uploaded_file,
    skills_by_category: dict[str, list[str]] | None,
    skills_error: str | None,
) -> dict | None:
    """Validate PDF upload and extract readable text, showing friendly errors."""
    if uploaded_file is None:
        st.warning("Please upload a PDF resume before analyzing.")
        return None
    if skills_by_category is None:
        st.error(f"Could not load skills database: {skills_error}")
        return None

    with st.spinner("Extracting text from your PDF resume..."):
        resume_text, page_count, error_message = extract_text_from_pdf(
            uploaded_file
        )

    if error_message is not None:
        st.error(error_message)
        return None
    if not resume_text.strip():
        st.warning(
            f"Opened '{uploaded_file.name}' ({page_count} page(s)), but no "
            "selectable text was found. This usually happens with scanned or "
            "image-only PDFs."
        )
        return None

    return {
        "text": resume_text,
        "page_count": page_count,
        "words": len(resume_text.split()),
        "file_name": uploaded_file.name,
    }


def display_multi_job_results(compared_jobs: list[dict], dark_mode: bool) -> None:
    """Render ranked comparison cards and chart for up to 3 job postings."""
    with st.container(border=True):
        st.markdown("### Ranked Job Comparison")
        fig_compare = create_multi_job_chart(compared_jobs, dark_mode=dark_mode)
        st.pyplot(fig_compare, width="stretch")
        plt.close(fig_compare)

    for item in compared_jobs:
        mr = item["match_result"]
        with st.container(border=True):
            header_col, score_col = st.columns([3, 1])
            with header_col:
                st.markdown(f"#### #{item['rank']} — {item['title']}")
            with score_col:
                if item["score"] is None:
                    st.metric("Match Score", "N/A")
                else:
                    st.metric(
                        "Match Score",
                        f"{item['score']:.1f}%",
                        f"{mr['matched_count']}/{mr['total_job_skills']} skills",
                    )

            if item["score"] is None:
                st.info(
                    "No known skills from data/skills.json were detected in "
                    "this job description."
                )
                continue

            st.progress(item["score"] / 100)

            st.markdown("**Missing Skills**")
            if item["missing_skills_flat"]:
                render_skill_tags(item["missing_skills_flat"], variant="missing")
            else:
                st.success("No missing skills—you match all detected job skills!")

            if item["matched_skills_flat"]:
                with st.expander("View Matched Skills", expanded=False):
                    render_skill_tags(
                        item["matched_skills_flat"], variant="matched"
                    )


# Configure the browser tab title and page layout (must be first Streamlit call)
st.set_page_config(
    page_title="ResumeIQ - Smart Resume Analyzer",
    page_icon="📄",
    layout="wide",
)

# Load skills once up front so both the sidebar and analyzer can use them
skills_error: str | None = None
try:
    skills_by_category = load_skills()
except (FileNotFoundError, json.JSONDecodeError, ValueError) as exc:
    skills_by_category = None
    skills_error = str(exc)

dark_mode, show_globe, enable_animations = render_sidebar(skills_by_category)
apply_custom_styling(dark_mode, enable_animations)
st.html(
    build_animated_background_html(
        dark_mode=dark_mode, enable_animations=enable_animations
    ),
    unsafe_allow_javascript=True,
)

# Top banner: large centered Skill Globe (when enabled) or static gradient header
if show_globe:
    components.html(
        build_skill_globe_html(
            skills_by_category,
            dark_mode=dark_mode,
            enable_animations=enable_animations,
        ),
        height=495,
        scrolling=False,
    )
else:
    st.markdown(
        """
        <div class="hero-banner">
            <h1>📄 ResumeIQ</h1>
            <p>
                Smart Resume Analyzer &amp; Job Matcher — compare your resume
                against any job posting with clear charts and honest, rule-based feedback.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

mode = st.radio(
    "Analysis Mode",
    options=["Single Job Analysis", "Multi-Job Compare (Up to 3)"],
    horizontal=True,
    key="app_mode",
)

if mode == "Single Job Analysis":
    # Side-by-side input cards
    left_col, right_col = st.columns(2)

    with left_col:
        with st.container(border=True):
            st.markdown("### 1. Upload Your Resume")
            uploaded_file = st.file_uploader(
                label="Choose a PDF file",
                type=["pdf"],
                help="Only text-based .pdf files are supported.",
                key="single_pdf_uploader",
            )

            if uploaded_file is not None:
                file_size_kb = uploaded_file.size / 1024
                st.info(
                    f"Uploaded: **{uploaded_file.name}** ({file_size_kb:.1f} KB)"
                )

    with right_col:
        with st.container(border=True):
            st.markdown("### 2. Paste Job Description")
            job_description = st.text_area(
                label="Job Description",
                height=220,
                placeholder="Paste the full job posting here (responsibilities, required skills, qualifications)...",
                key="single_job_desc",
            )

            if job_description.strip():
                word_count = len(job_description.split())
                st.caption(f"Word count: {word_count} words")

    analyze_clicked = st.button(
        "Analyze Resume", type="primary", width="stretch"
    )

    st.divider()

    # Save results in session_state so interactive widgets keep the dashboard visible
    if analyze_clicked:
        if not job_description.strip() and uploaded_file is not None:
            st.session_state.pop("analysis_result", None)
            st.warning("Please paste a job description before analyzing.")
        else:
            extracted = _extract_valid_resume(
                uploaded_file, skills_by_category, skills_error
            )
            if extracted is None:
                st.session_state.pop("analysis_result", None)
            elif not job_description.strip():
                st.session_state.pop("analysis_result", None)
                st.warning("Please paste a job description before analyzing.")
            else:
                resume_text = extracted["text"]
                resume_skills = extract_skills(resume_text, skills_by_category)
                job_skills = extract_skills(job_description, skills_by_category)
                match_result = calculate_match(resume_skills, job_skills)
                suggestions = generate_suggestions(resume_text, match_result)
                proof_items = check_skill_proof(
                    resume_text, match_result["matched_skills"]
                )

                next_id = st.session_state.get("analysis_counter", 0) + 1
                st.session_state["analysis_counter"] = next_id
                st.session_state["analysis_result"] = {
                    "analysis_id": next_id,
                    "file_name": extracted["file_name"],
                    "page_count": extracted["page_count"],
                    "resume_words": extracted["words"],
                    "resume_text": resume_text,
                    "resume_skills": resume_skills,
                    "job_skills": job_skills,
                    "match_result": match_result,
                    "suggestions": suggestions,
                    "proof_items": proof_items,
                }

    if "analysis_result" in st.session_state:
        saved = st.session_state["analysis_result"]
        resume_text = saved["resume_text"]
        resume_skills = saved["resume_skills"]
        job_skills = saved["job_skills"]
        match_result = saved["match_result"]
        suggestions = saved["suggestions"]
        proof_items = saved["proof_items"]

        st.success(
            f"Extracted {saved['resume_words']} words across {saved['page_count']} "
            f"page(s) from '{saved['file_name']}'."
        )

        if match_result["total_job_skills"] == 0:
            st.warning(
                "No known skills from data/skills.json were found in this "
                "job description, so a match score and charts cannot be "
                "generated yet. Try pasting a more detailed job description "
                "or adding relevant skills to data/skills.json."
            )

            tab_skills, tab_tips = st.tabs(
                ["🧩 Resume Skills", "💡 Improvement Suggestions"]
            )
            with tab_skills:
                resume_col, _ = st.columns(2)
                display_skills_column(
                    resume_col,
                    "Resume Skills",
                    resume_skills,
                    "No known skills from skills.json were detected in this resume.",
                )
            with tab_tips:
                display_suggestions(suggestions)
                display_extracted_text_expander(resume_text)
        else:
            # Top KPI Summary Card
            with st.container(border=True):
                st.markdown("### Match Summary")
                score_col, matched_metric_col, missing_metric_col = st.columns(3)
                score_col.metric("Match Score", f"{match_result['score']:.1f}%")
                matched_metric_col.metric(
                    "Matched Skills",
                    f"{match_result['matched_count']} / {match_result['total_job_skills']}",
                )
                missing_metric_col.metric(
                    "Missing Skills",
                    str(match_result["missing_count"]),
                )
                st.progress(match_result["score"] / 100)

            # Tabbed Dashboard
            tab_overview, tab_skills, tab_sim, tab_tips = st.tabs(
                [
                    "📊 Overview & Charts",
                    "🧩 Skills Breakdown",
                    "🧪 What-If Simulator",
                    "💡 Improvement Suggestions",
                ]
            )

            with tab_overview:
                chart_col_1, chart_col_2 = st.columns([1, 1.35])

                with chart_col_1:
                    with st.container(border=True):
                        fig_donut = create_score_donut_chart(
                            match_result, dark_mode=dark_mode
                        )
                        st.pyplot(fig_donut, width="stretch")
                        plt.close(fig_donut)

                with chart_col_2:
                    with st.container(border=True):
                        fig_cat = create_category_chart(
                            match_result, dark_mode=dark_mode
                        )
                        st.pyplot(fig_cat, width="stretch")
                        plt.close(fig_cat)

            with tab_skills:
                matched_col, missing_col = st.columns(2)
                display_skills_column(
                    matched_col,
                    "Matched Skills",
                    match_result["matched_skills"],
                    "None of the detected job skills were found in your resume.",
                    tag_variant="matched",
                )
                display_skills_column(
                    missing_col,
                    "Missing Skills",
                    match_result["missing_skills"],
                    "Great job! You have all the detected job skills.",
                    empty_is_positive=True,
                    tag_variant="missing",
                )

                display_skill_proof(proof_items)

                with st.expander("View All Detected Skills", expanded=False):
                    resume_col, job_col = st.columns(2)
                    display_skills_column(
                        resume_col,
                        "Resume Skills",
                        resume_skills,
                        "No known skills from skills.json were detected in this resume.",
                    )
                    display_skills_column(
                        job_col,
                        "Job Description Skills",
                        job_skills,
                        "No known skills from skills.json were detected in this job description.",
                    )

            with tab_sim:
                display_what_if_simulator(match_result, saved["analysis_id"])

            with tab_tips:
                display_suggestions(suggestions)
                display_extracted_text_expander(resume_text)
else:
    with st.container(border=True):
        st.markdown("### 1. Upload Your Resume")
        multi_pdf = st.file_uploader(
            label="Choose a PDF file",
            type=["pdf"],
            help="Only text-based .pdf files are supported.",
            key="multi_pdf_uploader",
        )
        if multi_pdf is not None:
            file_size_kb = multi_pdf.size / 1024
            st.info(f"Uploaded: **{multi_pdf.name}** ({file_size_kb:.1f} KB)")

    st.markdown("### 2. Paste Up to 3 Job Descriptions")
    job_cols = st.columns(3)
    job_entries: list[dict[str, str]] = []
    for idx, col in enumerate(job_cols, start=1):
        with col:
            with st.container(border=True):
                title = st.text_input(
                    f"Job {idx} Title",
                    value=f"Job {idx}",
                    key=f"multi_title_{idx}",
                )
                desc = st.text_area(
                    f"Job {idx} Description",
                    height=200,
                    placeholder=f"Paste job description #{idx} here (optional for #2/#3)...",
                    key=f"multi_desc_{idx}",
                )
                job_entries.append({"title": title, "description": desc})

    compare_clicked = st.button(
        "Compare Jobs", type="primary", width="stretch"
    )
    st.divider()

    if compare_clicked:
        has_any_job = any(item["description"].strip() for item in job_entries)
        extracted = _extract_valid_resume(
            multi_pdf, skills_by_category, skills_error
        )
        if extracted is None:
            st.session_state.pop("compare_result", None)
        elif not has_any_job:
            st.session_state.pop("compare_result", None)
            st.warning("Please paste at least one job description to compare.")
        else:
            resume_skills = extract_skills(
                extracted["text"], skills_by_category
            )
            compared = compare_jobs(
                resume_skills, job_entries, skills_by_category
            )
            st.session_state["compare_result"] = {
                "file_name": extracted["file_name"],
                "page_count": extracted["page_count"],
                "resume_words": extracted["words"],
                "compared_jobs": compared,
            }

    if "compare_result" in st.session_state:
        saved_cmp = st.session_state["compare_result"]
        st.success(
            f"Extracted {saved_cmp['resume_words']} words across "
            f"{saved_cmp['page_count']} page(s) from '{saved_cmp['file_name']}' "
            f"and ranked {len(saved_cmp['compared_jobs'])} job(s)."
        )
        display_multi_job_results(saved_cmp["compared_jobs"], dark_mode)
