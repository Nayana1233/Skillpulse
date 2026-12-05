"""
recommendation.py – Job recommendation engine using TF-IDF, cosine similarity and skill matching.
"""
import pandas as pd
import numpy as np
import logging
from collections import Counter

logger = logging.getLogger(__name__)


def recommend_jobs(
    user_skills: list,
    df: pd.DataFrame,
    target_role: str = None,
    experience: str = None,
    location: str = None,
    industry: str = None,
    work_mode: str = None,
    top_n: int = 10
) -> pd.DataFrame:
    """
    Recommend jobs based on user profile using combined TF-IDF + skill matching.
    Returns DataFrame with job details and recommendation scores.
    """
    if df.empty or not user_skills:
        return pd.DataFrame()

    work_df = df.copy()

    # Pre-filter by user preferences
    if target_role and target_role != "All":
        filtered = work_df[work_df["job_title"].str.lower().str.contains(target_role.lower(), na=False)]
        if not filtered.empty:
            work_df = filtered

    if experience and experience != "All":
        filtered = work_df[work_df["experience_level"].str.lower() == experience.lower()]
        if not filtered.empty:
            work_df = filtered

    if location and location != "All":
        loc_col = "location_norm" if "location_norm" in work_df.columns else "location"
        filtered = work_df[work_df[loc_col].str.lower() == location.lower()]
        if not filtered.empty:
            work_df = filtered

    if industry and industry != "All":
        filtered = work_df[work_df["industry"].str.lower() == industry.lower()]
        if not filtered.empty:
            work_df = filtered

    if work_mode and work_mode != "All":
        filtered = work_df[work_df["work_mode"].str.lower() == work_mode.lower()]
        if not filtered.empty:
            work_df = filtered

    work_df = work_df.head(2000)  # limit for performance

    # TF-IDF similarity
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity

    job_texts = (
        work_df["required_skills"].fillna("") + " " +
        work_df["job_description"].fillna("") + " " +
        work_df["job_title"].fillna("")
    )
    resume_text = " ".join(user_skills)
    all_texts = [resume_text] + job_texts.tolist()

    try:
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=1000)
        tfidf = vectorizer.fit_transform(all_texts)
        tfidf_scores = cosine_similarity(tfidf[0:1], tfidf[1:]).flatten()
    except Exception:
        tfidf_scores = np.zeros(len(work_df))

    # Skill match
    user_set = {s.lower() for s in user_skills}
    skill_scores = []
    matched_skills_col = []
    missing_skills_col = []
    reasons_col = []

    for _, row in work_df.iterrows():
        required_str = str(row.get("required_skills", "") or "")
        required = [s.strip() for s in required_str.replace(";", ",").split(",") if s.strip()]
        required_set = {s.lower() for s in required}

        matched = user_set & required_set
        missing = required_set - user_set

        score = len(matched) / max(len(required_set), 1) * 100
        skill_scores.append(round(score, 1))
        matched_skills_col.append(", ".join(sorted(s.title() for s in matched)))
        missing_skills_col.append(", ".join(sorted(s.title() for s in list(missing)[:5])))

        # Build reason
        reason_parts = []
        if matched:
            reason_parts.append(f"You have {len(matched)} of {len(required)} required skills")
        if target_role and target_role.lower() in str(row.get("job_title", "")).lower():
            reason_parts.append("matches your target role")
        reasons_col.append("; ".join(reason_parts) if reason_parts else "Based on skill similarity")

    work_df = work_df.copy()
    work_df["tfidf_score"] = tfidf_scores
    work_df["skill_match_pct"] = skill_scores
    work_df["matched_skills"] = matched_skills_col
    work_df["missing_skills"] = missing_skills_col
    work_df["reason"] = reasons_col
    work_df["recommendation_score"] = (
        work_df["tfidf_score"] * 40 + work_df["skill_match_pct"] * 0.6
    ).round(2)

    result = work_df.sort_values("recommendation_score", ascending=False).head(top_n)

    display_cols = [
        "job_title", "company_name", "location", "industry", "salary_avg",
        "experience_level", "work_mode", "employment_type",
        "required_skills", "application_url",
        "skill_match_pct", "recommendation_score",
        "matched_skills", "missing_skills", "reason"
    ]
    display_cols = [c for c in display_cols if c in result.columns]
    return result[display_cols].reset_index(drop=True)
