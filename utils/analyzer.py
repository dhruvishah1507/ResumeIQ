"""
Skill analysis helper for ResumeIQ.
Loads the skills database from JSON and detects matching skills in text.
"""

import json
import re
from pathlib import Path

# Locate data/skills.json relative to this file's project folder
DEFAULT_SKILLS_PATH = Path(__file__).resolve().parent.parent / "data" / "skills.json"


def load_skills(skills_path: Path = DEFAULT_SKILLS_PATH) -> dict[str, list[str]]:
    """
    Load categorized skills from a JSON file.

    Returns a dictionary like {"Programming & Tech": ["Python", "C++", ...]}.
    """
    with open(skills_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("skills.json must contain a JSON object of categories.")
    return data


def normalize_text(text: str) -> str:
    """
    Collapse newlines, tabs, and repeated spaces into single spaces.
    Helps multi-word skills match even when a PDF wraps them across lines.
    """
    return " ".join(text.split())


def skill_in_text(skill: str, normalized_text: str) -> bool:
    """
    Check if a single skill appears as a whole word/phrase (case-insensitive).

    Uses (?<![\\w+#]) and (?![\\w+#]) instead of \\b so:
    - "Java" does not match inside "JavaScript"
    - "C" does not match inside "C++" or "C#"
    - "C++" and "C#" still match cleanly next to spaces or punctuation
    """
    escaped_skill = re.escape(skill)
    pattern = rf"(?<![\w+#]){escaped_skill}(?![\w+#])"
    return bool(re.search(pattern, normalized_text, flags=re.IGNORECASE))


def extract_skills(
    text: str, skills_by_category: dict[str, list[str]]
) -> dict[str, list[str]]:
    """
    Find all matching skills in `text`, grouped by category.

    Only categories with at least one matched skill are included.
    """
    if not text or not text.strip():
        return {}

    cleaned_text = normalize_text(text)
    matched_by_category: dict[str, list[str]] = {}

    for category, skills in skills_by_category.items():
        found_skills = [
            skill for skill in skills if skill_in_text(skill, cleaned_text)
        ]
        if found_skills:
            matched_by_category[category] = found_skills

    return matched_by_category


def calculate_match(
    resume_skills: dict[str, list[str]],
    job_skills: dict[str, list[str]],
) -> dict:
    """
    Compare resume skills against job description skills.

    Returns a summary dictionary with:
    - score: match percentage (0.0 to 100.0), or None if no job skills exist
    - matched_skills / missing_skills: dictionaries grouped by category
    - matched_count / missing_count / total_job_skills: integer counts
    """
    # Put all resume skills into a set for fast "is it in here?" lookups
    resume_skill_set = {
        skill for skills in resume_skills.values() for skill in skills
    }

    matched_by_category: dict[str, list[str]] = {}
    missing_by_category: dict[str, list[str]] = {}
    matched_count = 0
    missing_count = 0

    for category, skills in job_skills.items():
        matched = [skill for skill in skills if skill in resume_skill_set]
        missing = [skill for skill in skills if skill not in resume_skill_set]

        if matched:
            matched_by_category[category] = matched
            matched_count += len(matched)
        if missing:
            missing_by_category[category] = missing
            missing_count += len(missing)

    total_job_skills = matched_count + missing_count

    # Avoid dividing by zero when the job description has no detected skills
    if total_job_skills == 0:
        score = None
    else:
        score = round((matched_count / total_job_skills) * 100, 1)

    return {
        "score": score,
        "matched_skills": matched_by_category,
        "missing_skills": missing_by_category,
        "matched_count": matched_count,
        "missing_count": missing_count,
        "total_job_skills": total_job_skills,
    }


ACTION_VERBS = (
    "built",
    "developed",
    "created",
    "designed",
    "analyzed",
    "managed",
    "led",
    "improved",
    "implemented",
    "automated",
    "launched",
    "coordinated",
)

STANDARD_SECTIONS = {
    "Experience": ("experience", "work experience", "employment"),
    "Education": ("education",),
    "Skills": ("skills", "technical skills"),
    "Projects": ("projects",),
}

METRICS_PATTERN = re.compile(
    r"(\d+(?:\.\d+)?\s*%|\$\s*\d[\d,]*|\b\d+\+|\b\d+\s+"
    r"(?:users|clients|customers|projects|students|members|hours|days|weeks)\b)",
    flags=re.IGNORECASE,
)
EMAIL_PATTERN = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")


def _contains_any_term(normalized_text: str, terms: tuple[str, ...]) -> bool:
    """Return True if any whole word or phrase in `terms` appears in text."""
    return any(
        re.search(rf"\b{re.escape(term)}\b", normalized_text, flags=re.IGNORECASE)
        for term in terms
    )


def _has_section_heading(resume_text: str, terms: tuple[str, ...]) -> bool:
    """
    Return True only if one of `terms` appears as a standalone heading line.

    Allows optional bullets/markdown prefixes (#, -, *) and trailing punctuation
    (:), while ignoring the same words when used inside normal sentences.
    """
    terms_pattern = "|".join(re.escape(term) for term in terms)
    heading_pattern = re.compile(
        rf"^[\s#*\-•–—]*({terms_pattern})[\s:|\-–—]*$",
        flags=re.IGNORECASE,
    )
    return any(
        heading_pattern.match(line.strip())
        for line in resume_text.splitlines()
        if line.strip()
    )


def _check_skill_guidance(match_result: dict) -> list[dict[str, str]]:
    """Build honest, rule-based advice from the skill match results."""
    total_job_skills = match_result["total_job_skills"]
    if total_job_skills == 0:
        return [
            {
                "status": "info",
                "message": (
                    "Skill-gap advice is paused because no known skills were "
                    "detected in the job description."
                ),
            }
        ]

    guidance: list[dict[str, str]] = []
    score = match_result["score"]

    if score >= 75:
        guidance.append(
            {
                "status": "success",
                "message": (
                    f"Strong skill alignment ({score:.1f}%). Focus on tailoring "
                    "your existing bullet points to match the role's main priorities."
                ),
            }
        )
    elif score >= 40:
        guidance.append(
            {
                "status": "info",
                "message": (
                    f"Moderate skill alignment ({score:.1f}%). Highlight relevant "
                    "projects, coursework, or transferable experience you already have."
                ),
            }
        )
    else:
        guidance.append(
            {
                "status": "warning",
                "message": (
                    f"Low skill alignment ({score:.1f}%). Review whether this role "
                    "fits your current background, or build projects in the core "
                    "skills first."
                ),
            }
        )

    if match_result["missing_count"] > 0:
        missing_flat = [
            skill
            for skills in match_result["missing_skills"].values()
            for skill in skills
        ]
        missing_text = ", ".join(missing_flat)
        guidance.append(
            {
                "status": "warning",
                "message": (
                    f"Missing job skills ({len(missing_flat)}): {missing_text}. "
                    "If you genuinely have experience with any of these (from work, "
                    "school, or projects), make sure they are written using standard "
                    "names instead of abbreviations. Never claim skills you do not "
                    "have—treat unfamiliar ones as future learning goals."
                ),
            }
        )

    return guidance


def _check_resume_basics(resume_text: str) -> list[dict[str, str]]:
    """Run simple rule-based quality checks on the extracted resume text."""
    cleaned_text = normalize_text(resume_text)
    word_count = len(cleaned_text.split())
    checklist: list[dict[str, str]] = []

    # 1. Word count check
    if word_count < 150:
        checklist.append(
            {
                "status": "warning",
                "message": (
                    f"Resume looks brief ({word_count} words). Consider adding more "
                    "detail about your projects, coursework, or past responsibilities."
                ),
            }
        )
    elif word_count > 1000:
        checklist.append(
            {
                "status": "warning",
                "message": (
                    f"Resume is fairly long ({word_count} words). Most resumes read "
                    "best at 1–2 concise pages (around 300–800 words)."
                ),
            }
        )
    else:
        checklist.append(
            {
                "status": "success",
                "message": f"Resume length looks balanced ({word_count} words).",
            }
        )

    # 2. Standard sections check (headings only, using raw line breaks)
    missing_sections = [
        section
        for section, terms in STANDARD_SECTIONS.items()
        if not _has_section_heading(resume_text, terms)
    ]
    if missing_sections:
        checklist.append(
            {
                "status": "warning",
                "message": (
                    f"Section heading(s) not detected: {', '.join(missing_sections)}. "
                    "Clear headings help recruiters scan quickly (students without "
                    "work history can highlight hands-on work under Projects)."
                ),
            }
        )
    else:
        checklist.append(
            {
                "status": "success",
                "message": (
                    "Standard sections (Experience, Education, Skills, Projects) "
                    "were all detected."
                ),
            }
        )

    # 3. Measurable numbers / metrics check
    if METRICS_PATTERN.search(cleaned_text):
        checklist.append(
            {
                "status": "success",
                "message": (
                    "Includes measurable numbers or metrics to back up your work."
                ),
            }
        )
    else:
        checklist.append(
            {
                "status": "info",
                "message": (
                    "No measurable metrics detected (such as 20%, $500, or 10+ users). "
                    "Adding real numbers to results you already achieved makes your "
                    "bullet points stronger."
                ),
            }
        )

    # 4. Action verbs check
    found_verbs = [
        verb for verb in ACTION_VERBS if _contains_any_term(cleaned_text, (verb,))
    ]
    if len(found_verbs) >= 3:
        sample_verbs = ", ".join(found_verbs[:5])
        checklist.append(
            {
                "status": "success",
                "message": f"Good use of action verbs (found: {sample_verbs}).",
            }
        )
    else:
        checklist.append(
            {
                "status": "info",
                "message": (
                    f"Only {len(found_verbs)} common action verb(s) detected. Try "
                    "starting bullet points with verbs like built, developed, "
                    "analyzed, or managed."
                ),
            }
        )

    # 5. Contact info check (email)
    if EMAIL_PATTERN.search(cleaned_text):
        checklist.append(
            {
                "status": "success",
                "message": "Email address detected in selectable text.",
            }
        )
    else:
        checklist.append(
            {
                "status": "warning",
                "message": (
                    "No email address found in extracted text. Make sure your "
                    "contact info is plain text rather than inside an image."
                ),
            }
        )

    return checklist


def generate_suggestions(
    resume_text: str, match_result: dict
) -> dict[str, list[dict[str, str]]]:
    """
    Generate honest, rule-based resume improvement suggestions (no AI/APIs).

    Returns a dictionary with 'skill_guidance' and 'resume_checklist' lists.
    """
    return {
        "skill_guidance": _check_skill_guidance(match_result),
        "resume_checklist": _check_resume_basics(resume_text),
    }


PROOF_SECTION_HEADINGS = {
    "Experience": (
        "experience",
        "work experience",
        "employment",
        "professional experience",
        "internship",
        "internships",
    ),
    "Projects": (
        "projects",
        "academic projects",
        "personal projects",
        "key projects",
    ),
    "Certifications": (
        "certifications",
        "certification",
        "certificates",
        "licenses",
        "licenses & certifications",
    ),
    "Education": ("education", "academic background"),
    "Skills": ("skills", "technical skills", "core skills", "competencies"),
    "Summary": ("summary", "professional summary", "objective", "profile"),
}
EVIDENCE_SECTIONS = {"Experience", "Projects", "Certifications"}


def _detect_proof_section(line: str) -> str | None:
    """Return the standardized section name if `line` is a standalone heading."""
    for section_name, terms in PROOF_SECTION_HEADINGS.items():
        terms_pattern = "|".join(re.escape(term) for term in terms)
        pattern = re.compile(
            rf"^[\s#*\-•–—]*({terms_pattern})[\s:|\-–—]*$",
            flags=re.IGNORECASE,
        )
        if pattern.match(line.strip()):
            return section_name
    return None


def _index_resume_lines(resume_text: str) -> list[tuple[str, str]]:
    """
    Pair each non-empty line in `resume_text` with its current section heading.
    """
    indexed: list[tuple[str, str]] = []
    current_section = "No section heading"

    for raw_line in resume_text.splitlines():
        clean_line = normalize_text(raw_line)
        if not clean_line:
            continue

        detected_section = _detect_proof_section(clean_line)
        if detected_section is not None:
            current_section = detected_section
            continue

        indexed.append((current_section, clean_line))

    return indexed


def check_skill_proof(
    resume_text: str, matched_skills: dict[str, list[str]]
) -> list[dict[str, str]]:
    """
    Find the exact resume line and section for each matched skill.

    Labels skills found under Projects, Experience, or Certifications as
    'Backed by evidence', and all others as 'Only mentioned'.
    Never invents lines or evidence.
    """
    indexed_lines = _index_resume_lines(resume_text)
    proof_items: list[dict[str, str]] = []

    for category, skills in matched_skills.items():
        for skill in skills:
            evidence_match: tuple[str, str] | None = None
            mention_match: tuple[str, str] | None = None

            # 1. Check single lines first
            for section, line in indexed_lines:
                if skill_in_text(skill, line):
                    if section in EVIDENCE_SECTIONS and evidence_match is None:
                        evidence_match = (section, line)
                        break
                    if mention_match is None:
                        mention_match = (section, line)

            # 2. Fallback for multi-word skills wrapped across two adjacent lines
            if evidence_match is None and mention_match is None:
                for i in range(len(indexed_lines) - 1):
                    sec_a, line_a = indexed_lines[i]
                    _, line_b = indexed_lines[i + 1]
                    combined = f"{line_a} {line_b}"
                    if skill_in_text(skill, combined):
                        if sec_a in EVIDENCE_SECTIONS:
                            evidence_match = (sec_a, combined)
                            break
                        if mention_match is None:
                            mention_match = (sec_a, combined)

            if evidence_match is not None:
                chosen_section, chosen_line = evidence_match
                label = "Backed by evidence"
            elif mention_match is not None:
                chosen_section, chosen_line = mention_match
                label = "Only mentioned"
            else:
                chosen_section = "No section heading"
                chosen_line = "No single line snippet available."
                label = "Only mentioned"

            proof_items.append(
                {
                    "skill": skill,
                    "category": category,
                    "section": chosen_section,
                    "line": chosen_line,
                    "label": label,
                }
            )

    return proof_items


def simulate_what_if_score(
    match_result: dict, planned_skills: list[str]
) -> dict:
    """
    Preview a hypothetical match score if selected missing skills were learned.

    Does not modify `match_result` or the real score.
    """
    total_job_skills = match_result["total_job_skills"]
    real_score = match_result["score"]

    if total_job_skills == 0 or real_score is None:
        return {
            "real_score": None,
            "simulated_score": None,
            "delta": 0.0,
            "added_count": 0,
            "simulated_matched_count": 0,
            "total_job_skills": 0,
        }

    missing_set = {
        skill
        for skills in match_result["missing_skills"].values()
        for skill in skills
    }
    valid_planned = {skill for skill in planned_skills if skill in missing_set}

    added_count = len(valid_planned)
    simulated_matched_count = match_result["matched_count"] + added_count
    simulated_score = round((simulated_matched_count / total_job_skills) * 100, 1)
    delta = round(simulated_score - real_score, 1)

    return {
        "real_score": real_score,
        "simulated_score": simulated_score,
        "delta": delta,
        "added_count": added_count,
        "simulated_matched_count": simulated_matched_count,
        "total_job_skills": total_job_skills,
    }


def compare_jobs(
    resume_skills: dict[str, list[str]],
    jobs: list[dict[str, str]],
    skills_by_category: dict[str, list[str]],
) -> list[dict]:
    """
    Compare the resume against up to 3 job descriptions and rank by match score.

    Skips blank job descriptions. Jobs with no detected skills stay at the bottom.
    """
    results: list[dict] = []

    for idx, job in enumerate(jobs[:3], start=1):
        description = job.get("description", "")
        if not description.strip():
            continue

        title = job.get("title", "").strip() or f"Job {idx}"
        job_skills = extract_skills(description, skills_by_category)
        match_result = calculate_match(resume_skills, job_skills)

        matched_flat = [
            skill
            for skills in match_result["matched_skills"].values()
            for skill in skills
        ]
        missing_flat = [
            skill
            for skills in match_result["missing_skills"].values()
            for skill in skills
        ]

        results.append(
            {
                "title": title,
                "score": match_result["score"],
                "match_result": match_result,
                "matched_skills_flat": matched_flat,
                "missing_skills_flat": missing_flat,
            }
        )

    # Sort highest score first; place jobs with score=None at the end
    results.sort(
        key=lambda item: (
            item["score"] is not None,
            item["score"] if item["score"] is not None else -1.0,
            item["match_result"]["matched_count"],
        ),
        reverse=True,
    )

    for rank, item in enumerate(results, start=1):
        item["rank"] = rank

    return results
