# ResumeIQ — Smart Resume Analyzer & Job Matcher

ResumeIQ is a beginner-friendly Python web app built with **Streamlit**, **PyPDF**, **JSON**, and **Matplotlib**. It helps you compare a PDF resume against a job description, see matched and missing skills, view visual charts, and get honest, rule-based resume improvement tips—all running locally without AI APIs.

---

## Features

1. **PDF Resume Upload & Text Extraction (`PyPDF`)**
   * Extracts text across all pages of text-based PDFs.
   * Safely handles empty, corrupted, password-protected, or scanned (image-only) PDFs with clear messages.
2. **Job Description Input & Validation**
   * Side-by-side input cards with live word counts and checks for missing inputs.
3. **Whole-Word Skill Detection (`JSON`)**
   * Matches skills across multiple domains (Programming & Tech, Data & Analytics, Business & Management, Marketing & Content, Finance & Accounting, and Soft Skills).
   * Ignores uppercase/lowercase differences, handles line breaks in multi-word skills, and detects special symbols like `C++`, `C#`, and `Node.js` accurately.
4. **Match Score & Gap Analysis**
   * Calculates your score as `matched job skills ÷ total job skills`.
   * Separates detected job skills into **Matched Skills** and **Missing Skills**, and safely handles job descriptions with zero known skills.
5. **Visual Charts (`Matplotlib`)**
   * **Overall Skill Match** donut chart with your percentage score.
   * **Matched vs. Missing Skills by Category** horizontal bar chart.
6. **Honest, Rule-Based Resume Suggestions**
   * **Skill-Gap Guidance**: Highlights missing job skills and reminds you to only clarify skills you genuinely have—never claiming skills you do not possess.
   * **General Resume Checklist**: Checks word count, standalone section headings (`Experience`, `Education`, `Skills`, `Projects`), measurable metrics (like `%` or `$`), action verbs, and selectable email contact info.

---

## Project Structure

```text
ResumeIQ/
├── app.py                  # Main Streamlit web interface & dashboard layout
├── requirements.txt        # Python libraries required by the project
├── README.md               # Project documentation
├── data/
│   └── skills.json         # Categorized skills list (easy to edit and expand)
├── utils/
│   ├── __init__.py         # Marks utils as a Python package
│   ├── pdf_reader.py       # Reads text from uploaded PDFs with pypdf
│   ├── analyzer.py         # Skill matching, match scoring, and rule-based tips
│   └── charts.py           # Matplotlib donut and category bar charts
└── tests/
    └── test_resumeiq.py    # Automated unit & edge-case tests (synthetic data)
```

---

## How to Set Up and Run (Windows PowerShell)

1. **Open a terminal inside the `ResumeIQ` folder.**

2. **Create and activate a virtual environment** (if you haven't already):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. **Install the required packages**:
   ```powershell
   pip install -r requirements.txt
   ```

4. **Start the app**:
   ```powershell
   streamlit run app.py
   ```
   *(Or without activating the environment: `.\.venv\Scripts\python.exe -m streamlit run app.py`)*

5. **Open the local URL** shown in your terminal (usually `http://localhost:8501`) in your browser.

---

## Customizing `data/skills.json`

You can add new skills or categories directly in `data/skills.json` without editing any Python code:

```json
{
  "Programming & Tech": [
    "Python",
    "Streamlit"
  ]
}
```

Just keep valid JSON formatting (double quotes `"..."`, commas between items, and no trailing comma after the last item in a list).

---

## Running Automated Tests

Run the built-in test suite from the `ResumeIQ` folder:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

---

## Limitations

* **Text-Based PDFs Only**: `PyPDF` reads selectable text. Scanned or image-only PDFs require OCR and will trigger a friendly warning.
* **Dictionary-Based Matching**: ResumeIQ only detects skills listed in `data/skills.json`.
* **Headings-Only Section Check**: Section checks look for standalone heading lines (such as `Experience`, `Education`, `Skills`, or `Projects`) rather than words inside normal sentences.
