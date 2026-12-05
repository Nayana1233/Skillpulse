"""
career_roadmap.py – AI career roadmap generator based on skill gaps and target roles.
"""
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

RESOURCES_PATH = Path(__file__).parent.parent / "config" / "learning_resources.json"

with open(RESOURCES_PATH, "r", encoding="utf-8") as f:
    _RESOURCES = json.load(f)

CAREER_PATHS = _RESOURCES.get("career_paths", {})


def generate_roadmap(
    target_role: str,
    missing_skills: list,
    experience_level: str = "Entry",
    current_skills: list = None
) -> dict:
    """
    Generate a personalized learning roadmap for a target role.
    """
    current_skills = current_skills or []

    # Match target role to available paths (case-insensitive partial match)
    matched_path = None
    for path_name in CAREER_PATHS:
        if target_role.lower() in path_name.lower() or path_name.lower() in target_role.lower():
            matched_path = path_name
            break

    if not matched_path:
        # Find closest match
        for path_name in CAREER_PATHS:
            words = target_role.lower().split()
            if any(w in path_name.lower() for w in words if len(w) > 3):
                matched_path = path_name
                break

    if not matched_path:
        return _generate_generic_roadmap(target_role, missing_skills, experience_level, current_skills)

    path_data = CAREER_PATHS[matched_path]
    return _build_roadmap(matched_path, path_data, missing_skills, experience_level, current_skills)


def _build_roadmap(role_name: str, path_data: dict, missing_skills: list,
                   experience_level: str, current_skills: list) -> dict:
    """Build a detailed roadmap from path data."""
    current_set = {s.lower() for s in current_skills}

    # Filter topics: skip ones user already knows
    def filter_topics(topics):
        result = []
        for topic in topics:
            topic_lower = topic["topic"].lower()
            already_known = any(skill.lower() in topic_lower for skill in current_skills)
            result.append({**topic, "already_known": already_known})
        return result

    beginner = filter_topics(path_data.get("beginner", []))
    intermediate = filter_topics(path_data.get("intermediate", []))
    advanced = filter_topics(path_data.get("advanced", []))

    # Prioritize missing skills in roadmap
    missing_set = {s.lower() for s in missing_skills}
    for topic_list in [beginner, intermediate, advanced]:
        for topic in topic_list:
            topic["priority"] = "high" if any(
                m in topic["topic"].lower() for m in missing_set
            ) else "normal"

    # Total estimated weeks
    total_weeks = sum(
        t["duration_weeks"] for t in beginner + intermediate + advanced
        if not t.get("already_known")
    )

    # Weekly schedule (simplified 12-week plan)
    weekly_schedule = _generate_weekly_schedule(beginner, intermediate, advanced, experience_level)

    return {
        "success": True,
        "role": role_name,
        "description": path_data.get("description", ""),
        "experience_level": experience_level,
        "beginner_topics": beginner,
        "intermediate_topics": intermediate,
        "advanced_topics": advanced,
        "projects": path_data.get("projects", []),
        "certifications": path_data.get("certifications", []),
        "resources": path_data.get("resources", []),
        "interview_topics": path_data.get("interview_topics", []),
        "estimated_weeks": total_weeks,
        "weekly_schedule": weekly_schedule,
        "missing_skills_addressed": [
            s for s in missing_skills
            if any(s.lower() in t["topic"].lower()
                   for t in beginner + intermediate + advanced)
        ],
        "disclaimer": "Resource names are curated. Verify URLs and pricing on respective platforms before enrollment."
    }


def _generate_weekly_schedule(beginner, intermediate, advanced, experience_level):
    """Generate a 12-week learning schedule."""
    schedule = []
    all_topics = []

    # Adjust start level based on experience
    if experience_level.lower() in ("mid", "senior"):
        # Skip some beginner topics
        all_topics = [t for t in beginner if t["priority"] == "high"] + intermediate + advanced
    else:
        all_topics = beginner + intermediate[:3]

    week = 1
    for topic in all_topics[:12]:
        schedule.append({
            "week": week,
            "focus": topic["topic"],
            "hours_per_day": 1.5 if topic.get("already_known") else 2,
            "activity": _get_activity(week, topic["topic"])
        })
        week += 1
        if week > 12:
            break

    return schedule


def _get_activity(week: int, topic: str) -> str:
    activities = [
        f"Study core concepts of {topic}",
        f"Complete exercises and mini-projects on {topic}",
        f"Build a small project using {topic}",
        "Review, debug, and document your project",
        f"Deep dive into advanced {topic} features",
        "Practice interview questions on this topic"
    ]
    return activities[(week - 1) % len(activities)]


def _generate_generic_roadmap(target_role: str, missing_skills: list,
                               experience_level: str, current_skills: list) -> dict:
    """Fallback roadmap for roles not in catalog."""
    topics = []
    for i, skill in enumerate(missing_skills[:15]):
        level = "beginner" if i < 5 else "intermediate" if i < 10 else "advanced"
        topics.append({
            "skill": skill,
            "level": level,
            "duration_weeks": 2,
            "already_known": False,
            "priority": "high" if i < 5 else "normal"
        })

    return {
        "success": True,
        "role": target_role,
        "description": f"Career path for {target_role}",
        "experience_level": experience_level,
        "beginner_topics": [{"topic": t["skill"], "duration_weeks": 2, "already_known": False, "priority": t["priority"]} for t in topics if t["level"] == "beginner"],
        "intermediate_topics": [{"topic": t["skill"], "duration_weeks": 2, "already_known": False, "priority": "normal"} for t in topics if t["level"] == "intermediate"],
        "advanced_topics": [{"topic": t["skill"], "duration_weeks": 3, "already_known": False, "priority": "normal"} for t in topics if t["level"] == "advanced"],
        "projects": [f"Build a project using {s}" for s in missing_skills[:3]],
        "certifications": ["Search for relevant certifications on Coursera, edX, or Udemy"],
        "resources": [{"name": "Coursera – Search for relevant courses", "type": "paid"},
                      {"name": "YouTube – Free tutorials", "type": "free"}],
        "interview_topics": missing_skills[:5],
        "estimated_weeks": len(missing_skills) * 2,
        "weekly_schedule": [],
        "missing_skills_addressed": missing_skills,
        "disclaimer": "This is a generic roadmap. Consider consulting a career counselor for a personalized plan."
    }


def get_available_career_paths() -> list:
    """Return list of supported career paths."""
    return list(CAREER_PATHS.keys())
