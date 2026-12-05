"""
skill_gap.py – Personalized skill gap analysis based on user input vs. job market data.
"""
import pandas as pd
import logging
from collections import Counter

logger = logging.getLogger(__name__)


def analyze_skill_gap(
    user_skills: list,
    target_role: str,
    df: pd.DataFrame,
    experience_level: str = None,
    industry: str = None,
    location: str = None
) -> dict:
    """
    Compare user skills against job market requirements for a target role.
    Returns coverage, missing, existing, and prioritized recommendations.
    """
    if df.empty or "job_title" not in df.columns:
        return {
            "success": False,
            "message": "No job data available.",
            "total_postings": 0
        }

    # Filter dataset
    filtered = df.copy()

    if target_role and target_role != "All":
        filtered = filtered[filtered["job_title"].str.lower().str.contains(target_role.lower(), na=False)]

    if experience_level and experience_level != "All":
        filtered = filtered[filtered["experience_level"].str.lower() == experience_level.lower()]

    if industry and industry != "All":
        filtered = filtered[filtered["industry"].str.lower() == industry.lower()]

    if location and location != "All":
        loc_col = "location_norm" if "location_norm" in filtered.columns else "location"
        filtered = filtered[filtered[loc_col].str.lower() == location.lower()]

    total_postings = len(filtered)

    if filtered.empty:
        return {
            "success": False,
            "message": f"No job postings found for '{target_role}' with selected filters.",
            "total_postings": 0
        }

    # Aggregate required skills
    all_required = []
    for _, row in filtered.iterrows():
        skills_str = str(row.get("required_skills", "") or "")
        all_required.extend(s.strip() for s in skills_str.replace(";", ",").split(",") if s.strip())

    skill_freq = Counter(all_required)
    user_set = {s.lower().strip() for s in user_skills if s.strip()}

    matched = []
    missing = []

    for skill, freq in skill_freq.most_common(40):
        demand_pct = round(freq / total_postings * 100, 1)
        if skill.lower() in user_set:
            matched.append({
                "skill": skill,
                "demand_pct": demand_pct,
                "freq": freq
            })
        else:
            # Priority based on demand
            if demand_pct >= 50:
                priority = "high"
            elif demand_pct >= 25:
                priority = "medium"
            else:
                priority = "low"
            missing.append({
                "skill": skill,
                "demand_pct": demand_pct,
                "freq": freq,
                "priority": priority
            })

    total_skills_considered = len(matched) + len(missing)
    coverage_score = round(len(matched) / max(total_skills_considered, 1) * 100, 1)

    # Next recommended skills (top priority missing)
    high_priority = [s for s in missing if s["priority"] == "high"][:5]
    medium_priority = [s for s in missing if s["priority"] == "medium"][:5]
    recommended_next = (high_priority + medium_priority)[:6]

    # Relevant job postings
    relevant_jobs = []
    for _, row in filtered.head(5).iterrows():
        relevant_jobs.append({
            "job_title": row.get("job_title", ""),
            "company": row.get("company_name", ""),
            "location": row.get("location", ""),
            "experience": row.get("experience_level", ""),
            "skills": str(row.get("required_skills", ""))
        })

    return {
        "success": True,
        "target_role": target_role,
        "total_postings": total_postings,
        "user_skills": sorted(user_skills),
        "coverage_score": coverage_score,
        "matched_skills": matched,
        "missing_skills": missing,
        "high_priority_missing": high_priority,
        "medium_priority_missing": medium_priority,
        "recommended_next": recommended_next,
        "relevant_jobs": relevant_jobs,
        "filters_applied": {
            "experience": experience_level,
            "industry": industry,
            "location": location
        }
    }


def get_role_requirements(role: str, df: pd.DataFrame) -> dict:
    """Get aggregated skill requirements for a role from dataset."""
    role_df = df[df["job_title"].str.lower().str.contains(role.lower(), na=False)]
    if role_df.empty:
        return {"skills": [], "total": 0}

    all_skills = []
    for _, row in role_df.iterrows():
        skills_str = str(row.get("required_skills", "") or "")
        all_skills.extend(s.strip() for s in skills_str.replace(";", ",").split(",") if s.strip())

    freq = Counter(all_skills)
    total = len(role_df)
    skills = [
        {"skill": s, "freq": c, "pct": round(c/total*100, 1)}
        for s, c in freq.most_common(20)
    ]
    return {"skills": skills, "total": total}
