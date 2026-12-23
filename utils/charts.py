"""
Charting helper for ResumeIQ.
Creates Matplotlib figures for matched and missing skills in light or dark mode.
"""

from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator
import matplotlib.pyplot as plt


def get_chart_palette(dark_mode: bool = False) -> dict[str, str]:
    """Return high-contrast chart colors matching the selected UI theme."""
    if dark_mode:
        return {
            "matched": "#22D3EE",
            "missing": "#F472B6",
            "neutral": "#A855F7",
            "text": "#F8FAFC",
            "accent_text": "#A5B4FC",
            "grid": "#312E81",
            "bg": "#0D142B",
        }
    return {
        "matched": "#1D4ED8",
        "missing": "#BE185D",
        "neutral": "#DBEAFE",
        "text": "#2B2A4C",
        "accent_text": "#1D4ED8",
        "grid": "#F9A8D4",
        "bg": "#FFFFFF",
    }


def create_score_donut_chart(
    match_result: dict, dark_mode: bool = False
) -> Figure:
    """
    Create a donut chart showing overall Matched vs. Missing job skills,
    with the match percentage displayed in the center.
    """
    palette = get_chart_palette(dark_mode)
    matched = match_result["matched_count"]
    missing = match_result["missing_count"]
    score = match_result["score"] if match_result["score"] is not None else 0.0

    fig, ax = plt.subplots(figsize=(5.2, 4.2), facecolor=palette["bg"])
    ax.set_facecolor(palette["bg"])

    values = []
    colors = []
    labels = []

    if matched > 0:
        values.append(matched)
        colors.append(palette["matched"])
        labels.append(f"Matched ({matched})")
    if missing > 0:
        values.append(missing)
        colors.append(palette["missing"])
        labels.append(f"Missing ({missing})")

    if not values:
        values = [1]
        colors = [palette["neutral"]]
        labels = ["No job skills"]
        center_text = "N/A"
    else:
        center_text = f"{score:.1f}%\nMatch"

    wedges, _ = ax.pie(
        values,
        colors=colors,
        startangle=90,
        counterclock=False,
        wedgeprops={"width": 0.36, "edgecolor": palette["bg"], "linewidth": 2},
    )

    ax.text(
        0,
        0,
        center_text,
        ha="center",
        va="center",
        fontsize=15,
        fontweight="bold",
        color=palette["text"],
    )
    ax.set_title(
        "Overall Skill Match",
        fontsize=13,
        fontweight="bold",
        color=palette["text"],
        pad=12,
    )
    ax.legend(
        wedges,
        labels,
        loc="lower center",
        bbox_to_anchor=(0.5, -0.1),
        ncol=2,
        frameon=False,
        fontsize=10,
        labelcolor=palette["text"],
    )

    fig.tight_layout()
    return fig


def create_category_chart(
    match_result: dict, dark_mode: bool = False
) -> Figure:
    """
    Create a horizontal bar chart comparing Matched vs. Missing skills
    for each category found in the job description.
    """
    palette = get_chart_palette(dark_mode)
    matched_skills = match_result["matched_skills"]
    missing_skills = match_result["missing_skills"]

    categories = list(
        dict.fromkeys(list(matched_skills.keys()) + list(missing_skills.keys()))
    )

    if not categories:
        fig, ax = plt.subplots(figsize=(6.4, 3.6), facecolor=palette["bg"])
        ax.set_facecolor(palette["bg"])
        ax.text(
            0.5,
            0.5,
            "No category data available",
            ha="center",
            va="center",
            color=palette["text"],
            fontsize=11,
        )
        ax.axis("off")
        return fig

    matched_counts = [len(matched_skills.get(cat, [])) for cat in categories]
    missing_counts = [len(missing_skills.get(cat, [])) for cat in categories]

    fig_height = max(3.6, 0.85 * len(categories) + 1.2)
    fig, ax = plt.subplots(figsize=(6.6, fig_height), facecolor=palette["bg"])
    ax.set_facecolor(palette["bg"])

    positions = list(range(len(categories)))
    bar_height = 0.36

    matched_bars = ax.barh(
        [pos - bar_height / 2 for pos in positions],
        matched_counts,
        height=bar_height,
        color=palette["matched"],
        label="Matched",
    )
    missing_bars = ax.barh(
        [pos + bar_height / 2 for pos in positions],
        missing_counts,
        height=bar_height,
        color=palette["missing"],
        label="Missing",
    )

    ax.bar_label(matched_bars, padding=4, fontsize=9, color=palette["text"])
    ax.bar_label(missing_bars, padding=4, fontsize=9, color=palette["text"])

    ax.set_yticks(positions)
    ax.set_yticklabels(categories, fontsize=10, color=palette["text"])
    ax.invert_yaxis()

    max_count = max(matched_counts + missing_counts + [1])
    ax.set_xlim(0, max_count + 1)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.tick_params(axis="x", colors=palette["text"])

    ax.set_xlabel("Number of Skills", fontsize=10, color=palette["accent_text"])
    ax.set_title(
        "Matched vs. Missing Skills by Category",
        fontsize=13,
        fontweight="bold",
        color=palette["text"],
        pad=12,
    )

    ax.xaxis.grid(True, linestyle="--", alpha=0.5, color=palette["grid"])
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(palette["grid"])
    ax.spines["bottom"].set_color(palette["grid"])

    ax.legend(
        loc="lower right",
        frameon=True,
        facecolor=palette["bg"],
        edgecolor=palette["grid"],
        fontsize=9,
        labelcolor=palette["text"],
    )

    fig.tight_layout()
    return fig


def create_multi_job_chart(
    compared_jobs: list[dict], dark_mode: bool = False
) -> Figure:
    """
    Create a horizontal bar chart comparing match percentages across ranked jobs.
    """
    palette = get_chart_palette(dark_mode)
    valid_jobs = [job for job in compared_jobs if job["score"] is not None]

    if not valid_jobs:
        fig, ax = plt.subplots(figsize=(6.4, 3.0), facecolor=palette["bg"])
        ax.set_facecolor(palette["bg"])
        ax.text(
            0.5,
            0.5,
            "No scored jobs to chart",
            ha="center",
            va="center",
            color=palette["text"],
            fontsize=11,
        )
        ax.axis("off")
        return fig

    labels = [f"#{job['rank']} {job['title']}" for job in valid_jobs]
    scores = [job["score"] for job in valid_jobs]

    fig_height = max(2.8, 0.9 * len(valid_jobs) + 1.1)
    fig, ax = plt.subplots(figsize=(7.0, fig_height), facecolor=palette["bg"])
    ax.set_facecolor(palette["bg"])

    bars = ax.barh(labels, scores, height=0.45, color=palette["matched"])
    ax.bar_label(bars, fmt="%.1f%%", padding=5, fontsize=10, color=palette["text"])

    ax.invert_yaxis()
    ax.set_xlim(0, 115)
    ax.set_xlabel("Match Score (%)", fontsize=10, color=palette["accent_text"])
    ax.set_title(
        "Job Comparison by Match Score",
        fontsize=13,
        fontweight="bold",
        color=palette["text"],
        pad=12,
    )

    ax.tick_params(axis="x", colors=palette["text"])
    ax.tick_params(axis="y", colors=palette["text"])
    ax.xaxis.grid(True, linestyle="--", alpha=0.5, color=palette["grid"])
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(palette["grid"])
    ax.spines["bottom"].set_color(palette["grid"])

    fig.tight_layout()
    return fig
