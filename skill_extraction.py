"""
skill_extraction.py – NLP-based and dictionary-based skill extraction from job descriptions.
"""
import re
import json
import logging
from pathlib import Path
from collections import Counter

import pandas as pd

logger = logging.getLogger(__name__)

CONFIG_PATH = Path(__file__).parent.parent / "config" / "skills.json"

# Load skill catalog at import time
with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    _SKILL_CONFIG = json.load(f)

TECHNICAL_SKILLS: list = _SKILL_CONFIG["technical_skills"]
SOFT_SKILLS: list = _SKILL_CONFIG["soft_skills"]
ALL_SKILLS: list = TECHNICAL_SKILLS + SOFT_SKILLS
SKILL_ALIASES: dict = {k.lower(): v for k, v in _SKILL_CONFIG["skill_aliases"].items()}

# Build a sorted list (longest first) for greedy matching
_SORTED_SKILLS = sorted(ALL_SKILLS, key=len, reverse=True)


def normalize_skill(skill: str) -> str:
    """Normalize a skill name via alias lookup, then title-case fallback."""
    skill_stripped = skill.strip()
    lower = skill_stripped.lower()
    if lower in SKILL_ALIASES:
        return SKILL_ALIASES[lower]
    # Check if any alias key is contained in the lower skill
    for alias, canonical in SKILL_ALIASES.items():
        if alias == lower:
            return canonical
    # Return as-is if it's already in ALL_SKILLS
    for s in ALL_SKILLS:
        if s.lower() == lower:
            return s
    return skill_stripped.title()


def extract_skills_from_text(text: str) -> list:
    """
    Extract known skills from free-form text.
    Returns deduplicated, normalized skill list.
    """
    if not text or pd.isna(text):
        return []
    text_lower = text.lower()
    found = set()
    for skill in _SORTED_SKILLS:
        pattern = r"\b" + re.escape(skill.lower()) + r"\b"
        if re.search(pattern, text_lower):
            found.add(normalize_skill(skill))
    return sorted(found)


def extract_skills_from_csv_field(skills_str: str) -> list:
    """
    Parse skills from a semicolon/comma-separated field.
    E.g. 'Python; SQL; Machine Learning'
    """
    if not skills_str or pd.isna(skills_str):
        return []
    # Split on ; or ,
    parts = re.split(r"[;,]", str(skills_str))
    result = []
    seen = set()
    for part in parts:
        part = part.strip()
        if not part:
            continue
        norm = normalize_skill(part)
        if norm.lower() not in seen:
            seen.add(norm.lower())
            result.append(norm)
    return result


def extract_skills_from_job(row: dict) -> list:
    """
    Combine skills from required_skills field + job_description.
    Returns a unique, normalized list.
    """
    # Prefer the structured field
    csv_skills = extract_skills_from_csv_field(row.get("required_skills", ""))
    desc_skills = extract_skills_from_text(row.get("job_description", ""))
    merged = {s.lower(): s for s in csv_skills}
    for s in desc_skills:
        if s.lower() not in merged:
            merged[s.lower()] = s
    return list(merged.values())


def get_skill_category(skill: str) -> str:
    """Return 'technical' or 'soft' for a skill."""
    norm = normalize_skill(skill)
    if norm in SOFT_SKILLS:
        return "soft"
    return "technical"


def compute_skill_demand(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute skill demand across all jobs in a DataFrame.
    Returns DataFrame with columns: skill, count, pct_jobs, category
    """
    total_jobs = len(df)
    if total_jobs == 0:
        return pd.DataFrame(columns=["skill", "count", "pct_jobs", "category"])

    skill_counts = Counter()
    for _, row in df.iterrows():
        job_skills = extract_skills_from_job(row.to_dict())
        # Count each skill once per job
        for s in set(job_skills):
            skill_counts[s] += 1

    records = []
    for skill, cnt in skill_counts.items():
        records.append({
            "skill": skill,
            "count": cnt,
            "pct_jobs": round(cnt / total_jobs * 100, 2),
            "category": get_skill_category(skill)
        })

    result = pd.DataFrame(records)
    if not result.empty:
        result = result.sort_values("count", ascending=False).reset_index(drop=True)
    return result


def compute_monthly_skill_trends(df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    """
    Compute monthly skill demand for top N skills.
    Returns DataFrame pivoted: index=month, columns=skill, values=count
    """
    if df.empty or "posted_date" not in df.columns:
        return pd.DataFrame()

    df = df.copy()
    df["posted_date"] = pd.to_datetime(df["posted_date"], errors="coerce")
    df = df.dropna(subset=["posted_date"])
    df["month"] = df["posted_date"].dt.to_period("M").astype(str)

    # Get top N skills overall
    demand = compute_skill_demand(df)
    if demand.empty:
        return pd.DataFrame()
    top_skills = demand.head(top_n)["skill"].tolist()

    rows = []
    for _, row in df.iterrows():
        month = row["month"]
        job_skills = extract_skills_from_job(row.to_dict())
        for s in set(job_skills):
            if s in top_skills:
                rows.append({"month": month, "skill": s})

    if not rows:
        return pd.DataFrame()

    trend_df = pd.DataFrame(rows)
    pivot = trend_df.groupby(["month", "skill"]).size().unstack(fill_value=0)
    pivot = pivot.sort_index()
    return pivot


def compute_skill_cooccurrence(df: pd.DataFrame, top_n: int = 20) -> pd.DataFrame:
    """
    Build a co-occurrence matrix for top N skills.
    """
    demand = compute_skill_demand(df)
    if demand.empty:
        return pd.DataFrame()
    top_skills = demand.head(top_n)["skill"].tolist()

    matrix = {s: {t: 0 for t in top_skills} for s in top_skills}
    for _, row in df.iterrows():
        job_skills = [s for s in set(extract_skills_from_job(row.to_dict())) if s in top_skills]
        for i, s in enumerate(job_skills):
            for t in job_skills:
                if s != t:
                    matrix[s][t] += 1

    return pd.DataFrame(matrix).fillna(0)


def identify_emerging_skills(df: pd.DataFrame, min_months: int = 3) -> pd.DataFrame:
    """
    Identify skills with growing demand over time.
    Returns DataFrame with skill, slope (demand growth per month), category.
    """
    import numpy as np
    pivot = compute_monthly_skill_trends(df, top_n=30)
    if pivot.empty or len(pivot) < min_months:
        return pd.DataFrame(columns=["skill", "growth_rate", "category"])

    months = list(range(len(pivot)))
    records = []
    for skill in pivot.columns:
        values = pivot[skill].values
        if values.sum() == 0:
            continue
        # Simple linear regression slope
        x = np.array(months, dtype=float)
        y = values.astype(float)
        slope = np.polyfit(x, y, 1)[0]
        records.append({
            "skill": skill,
            "growth_rate": round(slope, 4),
            "category": get_skill_category(skill)
        })

    result = pd.DataFrame(records)
    if not result.empty:
        result = result.sort_values("growth_rate", ascending=False).reset_index(drop=True)
    return result
