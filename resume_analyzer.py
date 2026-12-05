"""
resume_analyzer.py – PDF/DOCX/TXT resume processing, skill extraction and job matching.
"""
import io
import re
import logging
import tempfile
import os
from pathlib import Path

import pandas as pd
import numpy as np

from src.skill_extraction import (
    extract_skills_from_text, TECHNICAL_SKILLS, SOFT_SKILLS,
    normalize_skill, get_skill_category
)

logger = logging.getLogger(__name__)


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text from PDF bytes.

    Tries in order:
    1. PyMuPDF (fitz) – fast, C-extension based.
    2. pypdf – pure-Python fallback, no native DLLs required.
    """
    # --- Attempt 1: PyMuPDF ---
    try:
        import fitz  # PyMuPDF
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        if text.strip():
            return text
    except Exception as e:
        logger.warning("PyMuPDF unavailable (%s), falling back to pypdf", e)

    # --- Attempt 2: pypdf (pure-Python) ---
    try:
        import pypdf
        reader = pypdf.PdfReader(io.BytesIO(file_bytes))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)
    except ImportError:
        logger.error("pypdf not installed. Install it with: pip install pypdf")
        return ""
    except Exception as e:
        logger.error("PDF extraction error (pypdf): %s", e)
        return ""


def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extract text from DOCX bytes.

    Tries in order:
    1. python-docx – full-featured, requires lxml (C-extension).
    2. stdlib zipfile + xml.etree – pure-Python fallback, no native DLLs.
    """
    # --- Attempt 1: python-docx ---
    try:
        from docx import Document
        with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as tmp:
            tmp.write(file_bytes)
            tmp_path = tmp.name
        doc = Document(tmp_path)
        os.unlink(tmp_path)
        text = "\n".join(para.text for para in doc.paragraphs)
        if text.strip():
            return text
    except Exception as e:
        logger.warning("python-docx unavailable (%s), falling back to stdlib parser", e)

    # --- Attempt 2: stdlib zipfile + xml.etree (no DLLs) ---
    try:
        import zipfile
        import xml.etree.ElementTree as ET

        _W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"

        with zipfile.ZipFile(io.BytesIO(file_bytes)) as zf:
            with zf.open("word/document.xml") as xml_file:
                tree = ET.parse(xml_file)

        paragraphs = []
        for para in tree.iter(f"{{{_W}}}p"):
            runs = "".join(
                node.text or ""
                for node in para.iter(f"{{{_W}}}t")
            )
            paragraphs.append(runs)

        return "\n".join(paragraphs)
    except Exception as e:
        logger.error("DOCX extraction error (stdlib fallback): %s", e)
        return ""


def extract_text_from_txt(file_bytes: bytes) -> str:
    """Decode text file bytes."""
    for enc in ["utf-8", "latin-1", "cp1252"]:
        try:
            return file_bytes.decode(enc)
        except UnicodeDecodeError:
            continue
    return ""


def extract_resume_text(file_bytes: bytes, filename: str) -> str:
    """Route to the right extractor based on file extension."""
    ext = Path(filename).suffix.lower()
    if ext == ".pdf":
        return extract_text_from_pdf(file_bytes)
    elif ext in (".docx", ".doc"):
        return extract_text_from_docx(file_bytes)
    elif ext == ".txt":
        return extract_text_from_txt(file_bytes)
    else:
        return ""


def analyze_resume(file_bytes: bytes, filename: str, resume_text: str = None) -> dict:
    """
    Full resume analysis pipeline.
    Returns extracted skills, suggestions, etc.
    Does NOT persist the file.
    """
    if resume_text is None:
        resume_text = extract_resume_text(file_bytes, filename)

    if not resume_text.strip():
        return {"success": False, "error": "Could not extract text from resume."}

    tech_skills = [s for s in extract_skills_from_text(resume_text) if s in TECHNICAL_SKILLS]
    soft_skills = [s for s in extract_skills_from_text(resume_text) if s in SOFT_SKILLS]

    # Experience detection
    exp_patterns = [
        r"(\d+)\+?\s*years?\s+(?:of\s+)?experience",
        r"experience\s*[:\-]?\s*(\d+)\+?\s*years?"
    ]
    experience_years = None
    for pat in exp_patterns:
        m = re.search(pat, resume_text, re.IGNORECASE)
        if m:
            experience_years = int(m.group(1))
            break

    # Education detection
    education_keywords = [
        "B.Tech", "B.E.", "Bachelor", "M.Tech", "M.E.", "Master", "MBA",
        "PhD", "MCA", "BCA", "B.Sc", "M.Sc", "Diploma"
    ]
    detected_education = [e for e in education_keywords if e.lower() in resume_text.lower()]

    return {
        "success": True,
        "resume_text_length": len(resume_text),
        "technical_skills": sorted(tech_skills),
        "soft_skills": sorted(soft_skills),
        "all_skills": sorted(set(tech_skills + soft_skills)),
        "experience_years": experience_years,
        "detected_education": detected_education,
        "word_count": len(resume_text.split())
    }


def match_resume_to_jobs(resume_skills: list, df: pd.DataFrame,
                         target_role: str = None, top_n: int = 10) -> pd.DataFrame:
    """
    Match resume skills to jobs using TF-IDF cosine similarity.
    Returns top N matching jobs with match score and explanation.
    """
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity

    if df.empty or not resume_skills:
        return pd.DataFrame()

    # Filter by target role if specified
    work_df = df.copy()
    if target_role and target_role != "All":
        filtered = work_df[work_df["job_title"].str.lower().str.contains(target_role.lower(), na=False)]
        if not filtered.empty:
            work_df = filtered

    # Build corpus
    work_df = work_df.head(1000)  # limit for performance
    job_texts = work_df["required_skills"].fillna("") + " " + work_df["job_description"].fillna("")
    resume_text_combined = " ".join(resume_skills)

    all_texts = [resume_text_combined] + job_texts.tolist()
    try:
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=500)
        tfidf = vectorizer.fit_transform(all_texts)
        sim_scores = cosine_similarity(tfidf[0:1], tfidf[1:]).flatten()
    except Exception as e:
        logger.error("TF-IDF error: %s", e)
        return pd.DataFrame()

    work_df = work_df.copy()
    work_df["tfidf_score"] = sim_scores

    # Skill match score
    resume_set = {s.lower() for s in resume_skills}
    scores = []
    matched_skills_list = []
    for _, row in work_df.iterrows():
        required_str = str(row.get("required_skills", "") or "")
        required = set(s.strip().lower() for s in required_str.replace(";", ",").split(",") if s.strip())
        matched = resume_set & required
        score = len(matched) / max(len(required), 1) * 100
        scores.append(round(score, 1))
        matched_skills_list.append(", ".join(sorted(s.title() for s in matched)))

    work_df["skill_match_pct"] = scores
    work_df["matched_skills"] = matched_skills_list
    work_df["combined_score"] = (work_df["tfidf_score"] * 50 + work_df["skill_match_pct"] * 0.5).round(2)

    result = work_df.sort_values("combined_score", ascending=False).head(top_n)
    return result[["job_title", "company_name", "location", "salary_avg",
                   "required_skills", "work_mode", "experience_level",
                   "application_url", "skill_match_pct", "combined_score", "matched_skills"]]


def compare_resume_to_role(resume_skills: list, df: pd.DataFrame, target_role: str) -> dict:
    """
    Detailed comparison of resume skills vs. requirements for a specific role.
    """
    role_df = df[df["job_title"].str.lower().str.contains(target_role.lower(), na=False)]
    if role_df.empty:
        return {"success": False, "error": f"No jobs found for role: {target_role}"}

    from collections import Counter
    all_required = []
    for _, row in role_df.iterrows():
        required_str = str(row.get("required_skills", "") or "")
        all_required.extend(s.strip() for s in required_str.replace(";", ",").split(",") if s.strip())

    skill_freq = Counter(all_required)
    total_jobs = len(role_df)

    resume_set = {s.lower() for s in resume_skills}
    matched = []
    missing = []
    for skill, freq in skill_freq.most_common(30):
        pct = round(freq / total_jobs * 100, 1)
        if skill.lower() in resume_set:
            matched.append({"skill": skill, "demand_pct": pct})
        else:
            missing.append({"skill": skill, "demand_pct": pct, "priority": "high" if pct >= 50 else "medium" if pct >= 25 else "low"})

    coverage = round(len(matched) / max(len(matched) + len(missing), 1) * 100, 1)

    return {
        "success": True,
        "target_role": target_role,
        "total_role_postings": total_jobs,
        "resume_skills": resume_skills,
        "matched_skills": matched,
        "missing_skills": missing,
        "coverage_pct": coverage,
        "sample_size": total_jobs,
        "disclaimer": "Match score represents skill coverage based on job postings in this dataset, not hiring probability."
    }


def get_resume_suggestions(analysis: dict, comparison: dict = None) -> list:
    """Generate actionable resume improvement suggestions."""
    suggestions = []
    tech = analysis.get("technical_skills", [])
    soft = analysis.get("soft_skills", [])

    if len(tech) < 5:
        suggestions.append("Add more technical skills to your resume to increase visibility.")
    if len(soft) < 2:
        suggestions.append("Include soft skills like Communication, Teamwork, or Problem Solving.")
    if analysis.get("experience_years") is None:
        suggestions.append("Mention your years of experience explicitly (e.g., '3 years of experience in...').")
    if not analysis.get("detected_education"):
        suggestions.append("Add your educational qualifications (degree, institution, year).")
    if analysis.get("word_count", 0) < 200:
        suggestions.append("Your resume seems short. Consider expanding with project details and achievements.")

    if comparison and comparison.get("success"):
        for item in comparison.get("missing_skills", [])[:5]:
            if item["priority"] in ("high", "medium"):
                suggestions.append(
                    f"Consider learning '{item['skill']}' – required by {item['demand_pct']}% of {comparison['target_role']} postings."
                )

    return suggestions


def get_improvement_issues(analysis: dict, comparison: dict = None) -> list:
    """
    Return a list of structured issue dicts for the Resume Improvement chart.

    Each dict:
      {
        "section":  str,   # Resume section / area name
        "issue":    str,   # Short description shown in tooltip
        "status":   str,   # "missing" | "needs_work" | "ok"
        "severity": int,   # 3=high, 2=medium, 1=low, 0=ok
      }

    Only real checks derived from `analysis` are included – nothing invented.
    """
    issues = []
    tech  = analysis.get("technical_skills", [])
    soft  = analysis.get("soft_skills", [])
    words = analysis.get("word_count", 0)
    exp   = analysis.get("experience_years")
    edu   = analysis.get("detected_education", [])

    # --- Technical Skills section ---
    if len(tech) == 0:
        issues.append({"section": "Technical Skills", "issue": "No technical skills detected",
                        "status": "missing", "severity": 3})
    elif len(tech) < 5:
        issues.append({"section": "Technical Skills",
                        "issue": f"Only {len(tech)} technical skill(s) found (aim for ≥5)",
                        "status": "needs_work", "severity": 2})
    else:
        issues.append({"section": "Technical Skills",
                        "issue": f"{len(tech)} technical skills detected",
                        "status": "ok", "severity": 0})

    # --- Soft Skills section ---
    if len(soft) == 0:
        issues.append({"section": "Soft Skills", "issue": "No soft skills detected",
                        "status": "missing", "severity": 3})
    elif len(soft) < 2:
        issues.append({"section": "Soft Skills",
                        "issue": f"Only {len(soft)} soft skill(s) found (aim for ≥2)",
                        "status": "needs_work", "severity": 2})
    else:
        issues.append({"section": "Soft Skills",
                        "issue": f"{len(soft)} soft skills detected",
                        "status": "ok", "severity": 0})

    # --- Experience section ---
    if exp is None:
        issues.append({"section": "Experience", "issue": "Years of experience not stated explicitly",
                        "status": "missing", "severity": 3})
    else:
        issues.append({"section": "Experience",
                        "issue": f"{exp} year(s) of experience detected",
                        "status": "ok", "severity": 0})

    # --- Education section ---
    if not edu:
        issues.append({"section": "Education", "issue": "No educational qualification detected",
                        "status": "missing", "severity": 2})
    else:
        issues.append({"section": "Education",
                        "issue": f"Detected: {', '.join(edu[:3])}",
                        "status": "ok", "severity": 0})

    # --- Resume length ---
    if words < 200:
        issues.append({"section": "Resume Length",
                        "issue": f"Only {words} words – too short (aim for ≥200)",
                        "status": "missing", "severity": 2})
    elif words < 400:
        issues.append({"section": "Resume Length",
                        "issue": f"{words} words – could be more detailed",
                        "status": "needs_work", "severity": 1})
    else:
        issues.append({"section": "Resume Length",
                        "issue": f"{words} words",
                        "status": "ok", "severity": 0})

    # --- Role-specific skill gaps (only when comparison is available) ---
    if comparison and comparison.get("success"):
        high_missing = [i for i in comparison.get("missing_skills", []) if i["priority"] == "high"]
        med_missing  = [i for i in comparison.get("missing_skills", []) if i["priority"] == "medium"]
        if high_missing:
            issues.append({"section": "Role Skill Coverage",
                            "issue": f"{len(high_missing)} high-priority skill(s) missing for target role",
                            "status": "missing", "severity": 3})
        elif med_missing:
            issues.append({"section": "Role Skill Coverage",
                            "issue": f"{len(med_missing)} medium-priority skill(s) missing for target role",
                            "status": "needs_work", "severity": 2})
        else:
            issues.append({"section": "Role Skill Coverage",
                            "issue": "No critical skill gaps for target role",
                            "status": "ok", "severity": 0})

    return issues
