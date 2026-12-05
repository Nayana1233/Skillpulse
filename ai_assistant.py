"""
ai_assistant.py – Rule-based market intelligence assistant with optional IBM watsonx.ai integration.
"""
import os
import re
import logging
import pandas as pd
from collections import Counter

logger = logging.getLogger(__name__)


class SkillPulseAssistant:
    """
    Conversational assistant backed by the application's analytics.
    Falls back to rule-based responses when no AI credentials are configured.
    """

    def __init__(self, df: pd.DataFrame = None):
        self.df = df if df is not None else pd.DataFrame()
        self._watsonx_client = None
        self._init_watsonx()

    def _init_watsonx(self):
        """Try to initialize IBM watsonx.ai client from environment variables."""
        api_key = os.getenv("WATSONX_API_KEY")
        project_id = os.getenv("WATSONX_PROJECT_ID")
        url = os.getenv("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")

        if not api_key or not project_id:
            self._watsonx_client = None
            return

        try:
            from ibm_watsonx_ai import APIClient, Credentials
            from ibm_watsonx_ai.foundation_models import ModelInference

            credentials = Credentials(url=url, api_key=api_key)
            client = APIClient(credentials=credentials, project_id=project_id)
            self._watsonx_client = ModelInference(
                model_id="ibm/granite-13b-instruct-v2",
                api_client=client,
                project_id=project_id
            )
            logger.info("IBM watsonx.ai client initialized.")
        except ImportError:
            logger.info("ibm-watsonx-ai package not installed. Using rule-based assistant.")
        except Exception as e:
            logger.warning("watsonx.ai init failed: %s", e)

    def update_data(self, df: pd.DataFrame):
        self.df = df

    def answer(self, question: str) -> str:
        """Route question to AI or rule-based handler."""
        if self._watsonx_client:
            return self._watsonx_answer(question)
        return self._rule_based_answer(question)

    def _watsonx_answer(self, question: str) -> str:
        """Use watsonx.ai to answer with dataset context."""
        # Build a context summary
        context = self._build_context_summary()
        prompt = f"""You are SkillPulse, an AI job market intelligence assistant.
Use the following dataset summary to answer the user's question accurately.
Do not invent statistics. If the data doesn't support an answer, say so.

Dataset Summary:
{context}

User Question: {question}

Answer:"""
        try:
            response = self._watsonx_client.generate_text(prompt=prompt, params={"max_new_tokens": 300})
            return response.strip()
        except Exception as e:
            logger.error("watsonx.ai error: %s", e)
            return self._rule_based_answer(question)

    def _rule_based_answer(self, question: str) -> str:
        """Pattern-matching rule-based answer engine."""
        q = question.lower().strip()

        if self.df.empty:
            return "No dataset loaded. Please upload a job market dataset first from the **Dataset Management** page."

        # --- Skill demand questions ---
        if any(w in q for w in ["most in demand", "top skill", "in-demand skill", "demanded skill", "popular skill"]):
            return self._answer_top_skills(q)

        # --- Role-specific skills ---
        if "skill" in q and any(r in q for r in ["data analyst", "data scientist", "ai engineer",
                                                   "machine learning", "software", "cloud", "fullstack",
                                                   "full stack", "business analyst", "data engineer"]):
            return self._answer_role_skills(q)

        # --- Job counts / posting counts ---
        if any(w in q for w in ["how many job", "job count", "total job", "posting count", "number of job"]):
            return self._answer_job_counts(q)

        # --- Location/city questions ---
        if any(w in q for w in ["city", "location", "where", "cities"]):
            return self._answer_location(q)

        # --- Industry questions ---
        if any(w in q for w in ["industry", "sector", "field"]):
            return self._answer_industry(q)

        # --- Salary questions ---
        if any(w in q for w in ["salary", "pay", "compensation", "earning"]):
            return self._answer_salary(q)

        # --- Emerging skills ---
        if any(w in q for w in ["emerging", "growing", "trend", "future"]):
            return self._answer_emerging_skills()

        # --- Resume/skill gap ---
        if any(w in q for w in ["missing skill", "skill gap", "my resume", "improve resume"]):
            return "To analyze your skill gap, go to the **Skill Gap Analyzer** page and select your skills and target role."

        # --- Career path / how to become ---
        if any(w in q for w in ["how to become", "career path", "roadmap", "learn to become"]):
            return self._answer_career_path(q)

        # --- Python/specific skill industries ---
        if any(skill in q for skill in ["python", "java", "sql", "aws", "docker", "react", "machine learning"]):
            return self._answer_skill_industries(q)

        # --- Fallback ---
        return self._fallback_answer(question)

    def _answer_top_skills(self, q: str) -> str:
        from src.analytics import top_skills_chart_data
        skills_df = top_skills_chart_data(self.df, n=10)
        if skills_df.empty:
            return "No skill data available in the current dataset."

        role_match = None
        for role in ["data analyst", "data scientist", "ai engineer", "software developer",
                     "cloud engineer", "business analyst", "data engineer", "machine learning engineer"]:
            if role in q:
                role_match = role
                break

        if role_match:
            filtered = self.df[self.df["job_title"].str.lower().str.contains(role_match, na=False)]
            if not filtered.empty:
                skills_df = top_skills_chart_data(filtered, n=10)
                prefix = f"Top skills for **{role_match.title()}** roles in the dataset:\n\n"
            else:
                prefix = "Top skills across all roles (no specific role matched):\n\n"
        else:
            prefix = "Top in-demand skills across all job postings:\n\n"

        lines = [f"{i+1}. **{row['skill']}** – {row['count']} postings ({row['pct']}%)"
                 for i, row in skills_df.iterrows()]
        return prefix + "\n".join(lines)

    def _answer_role_skills(self, q: str) -> str:
        from src.analytics import top_skills_chart_data
        roles = {
            "data analyst": "Data Analyst", "data scientist": "Data Scientist",
            "ai engineer": "AI Engineer", "machine learning": "Machine Learning Engineer",
            "software developer": "Software Developer", "software engineer": "Software Engineer",
            "cloud engineer": "Cloud Engineer", "fullstack": "Full Stack Developer",
            "full stack": "Full Stack Developer", "business analyst": "Business Analyst",
            "data engineer": "Data Engineer", "cybersecurity": "Cybersecurity Analyst"
        }
        matched_role = None
        for key, val in roles.items():
            if key in q:
                matched_role = val
                break

        if not matched_role:
            return "Please specify a role (e.g., Data Analyst, Data Scientist, Cloud Engineer)."

        filtered = self.df[self.df["job_title"].str.lower().str.contains(matched_role.lower(), na=False)]
        if filtered.empty:
            return f"No postings found for **{matched_role}** in the current dataset."

        skills_df = top_skills_chart_data(filtered, n=10)
        lines = [f"{i+1}. **{row['skill']}** – {row['count']} postings ({row['pct']}%)"
                 for i, row in skills_df.iterrows()]
        return f"Top skills for **{matched_role}** ({len(filtered)} postings):\n\n" + "\n".join(lines)

    def _answer_job_counts(self, q: str) -> str:
        total = len(self.df)
        roles = self.df["job_title"].value_counts().head(5)
        lines = [f"- **{role}**: {count} postings" for role, count in roles.items()]
        return (f"Total job postings in the dataset: **{total}**\n\n"
                f"Top 5 roles by posting count:\n" + "\n".join(lines))

    def _answer_location(self, q: str) -> str:
        loc_col = "location_norm" if "location_norm" in self.df.columns else "location"
        locations = self.df[loc_col].value_counts().head(8)
        lines = [f"- **{loc}**: {count} postings" for loc, count in locations.items()]
        return "Job posting distribution by location:\n\n" + "\n".join(lines)

    def _answer_industry(self, q: str) -> str:
        industries = self.df["industry"].value_counts().head(8)
        lines = [f"- **{ind}**: {count} postings" for ind, count in industries.items()]
        return "Job distribution by industry:\n\n" + "\n".join(lines)

    def _answer_salary(self, q: str) -> str:
        sal = self.df[self.df["salary_avg"].notna() & (self.df["salary_avg"] > 0)]
        if sal.empty:
            return "Salary data is not available in the current dataset."
        avg = round(sal["salary_avg"].mean(), 0)
        med = round(sal["salary_avg"].median(), 0)
        return (f"Salary insights from {len(sal)} postings with salary data:\n\n"
                f"- **Average salary**: ₹{avg:,.0f}\n"
                f"- **Median salary**: ₹{med:,.0f}\n\n"
                f"For detailed salary breakdowns, visit the **Salary Intelligence** page.")

    def _answer_emerging_skills(self) -> str:
        from src.skill_extraction import identify_emerging_skills
        emerging = identify_emerging_skills(self.df, min_months=3)
        if emerging.empty:
            return "Not enough historical data to identify emerging skill trends."
        top = emerging.head(8)
        lines = [f"- **{row['skill']}** (growth rate: {row['growth_rate']:+.3f}/month)"
                 for _, row in top.iterrows()]
        return "Emerging skills based on posting trend analysis:\n\n" + "\n".join(lines)

    def _answer_career_path(self, q: str) -> str:
        from src.career_roadmap import get_available_career_paths
        paths = get_available_career_paths()
        return (f"I can help generate a career roadmap for these roles:\n\n"
                + "\n".join(f"- {p}" for p in paths)
                + "\n\nGo to the **AI Career Roadmap** page to get your personalized roadmap.")

    def _answer_skill_industries(self, q: str) -> str:
        # Extract skill name from question
        skills_to_check = ["python", "java", "sql", "aws", "docker", "react",
                           "machine learning", "javascript", "kubernetes"]
        matched_skill = None
        for s in skills_to_check:
            if s in q:
                matched_skill = s
                break

        if not matched_skill:
            return "Could not identify the specific skill from your question."

        mask = self.df["required_skills"].fillna("").str.lower().str.contains(matched_skill, regex=False)
        skill_df = self.df[mask]
        if skill_df.empty:
            return f"No postings found requiring **{matched_skill}** in the current dataset."

        industries = skill_df["industry"].value_counts().head(5)
        lines = [f"- **{ind}**: {count} postings" for ind, count in industries.items()]
        return (f"**{matched_skill.title()}** is required in {len(skill_df)} postings.\n\n"
                f"Top industries:\n" + "\n".join(lines))

    def _fallback_answer(self, question: str) -> str:
        return (
            f"I can answer questions about:\n\n"
            f"- 📊 **Skill demand** – e.g., 'What are the top skills for data scientists?'\n"
            f"- 🏢 **Job counts** – e.g., 'How many jobs are posted for cloud engineers?'\n"
            f"- 📍 **Locations** – e.g., 'Which cities have the most software jobs?'\n"
            f"- 💰 **Salaries** – e.g., 'What is the average salary for data engineers?'\n"
            f"- 📈 **Trends** – e.g., 'What are the emerging skills?'\n"
            f"- 🎓 **Career paths** – e.g., 'How to become a cloud engineer?'\n\n"
            f"Try rephrasing your question or navigate to the relevant page for detailed analysis."
        )

    def _build_context_summary(self) -> str:
        """Build a text summary of the dataset for LLM context."""
        if self.df.empty:
            return "No dataset loaded."
        from src.analytics import compute_kpis, top_skills_chart_data
        kpis = compute_kpis(self.df)
        top_skills = top_skills_chart_data(self.df, n=10)
        skills_str = ", ".join(top_skills["skill"].tolist()) if not top_skills.empty else "N/A"
        return (
            f"Total jobs: {kpis['total_jobs']}\n"
            f"Companies: {kpis['total_companies']}\n"
            f"Unique roles: {kpis['unique_roles']}\n"
            f"Top location: {kpis['top_location']}\n"
            f"Top skill: {kpis['top_skill']}\n"
            f"Top 10 skills: {skills_str}\n"
            f"Avg salary: {kpis['avg_salary']}\n"
            f"Dataset updated: {kpis['last_updated']}"
        )

    def get_suggested_questions(self) -> list:
        """Return sample questions for the UI."""
        return [
            "Which skills are most in demand for data analysts?",
            "Which job roles have the highest posting counts?",
            "What skills should I learn to become an AI engineer?",
            "Which cities have more software development opportunities?",
            "Which industries require Python?",
            "What are the emerging skills in the current dataset?",
            "What is the average salary for data scientists?",
            "How many Cloud Engineer jobs are in the dataset?",
        ]
