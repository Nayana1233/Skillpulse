"""
test_misc.py – Tests for AI assistant, reports, automation and edge cases.
"""
import pytest
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))


class TestAIAssistant:
    def test_init_no_credentials(self, sample_df):
        from src.ai_assistant import SkillPulseAssistant
        assistant = SkillPulseAssistant(df=sample_df)
        assert assistant._watsonx_client is None

    def test_top_skills_answer(self, sample_df):
        from src.ai_assistant import SkillPulseAssistant
        assistant = SkillPulseAssistant(df=sample_df)
        answer = assistant.answer("What are the most in demand skills?")
        assert isinstance(answer, str)
        assert len(answer) > 20

    def test_job_count_answer(self, sample_df):
        from src.ai_assistant import SkillPulseAssistant
        assistant = SkillPulseAssistant(df=sample_df)
        answer = assistant.answer("How many job postings are there?")
        assert "3" in answer or "total" in answer.lower()

    def test_location_answer(self, sample_df):
        from src.ai_assistant import SkillPulseAssistant
        assistant = SkillPulseAssistant(df=sample_df)
        answer = assistant.answer("Which cities have the most jobs?")
        assert isinstance(answer, str)

    def test_salary_answer(self, sample_df):
        from src.ai_assistant import SkillPulseAssistant
        assistant = SkillPulseAssistant(df=sample_df)
        answer = assistant.answer("What is the average salary?")
        assert isinstance(answer, str)

    def test_no_data_response(self):
        from src.ai_assistant import SkillPulseAssistant
        assistant = SkillPulseAssistant(df=pd.DataFrame())
        answer = assistant.answer("What are the top skills?")
        assert "No dataset" in answer or "upload" in answer.lower()

    def test_suggested_questions(self, sample_df):
        from src.ai_assistant import SkillPulseAssistant
        assistant = SkillPulseAssistant(df=sample_df)
        questions = assistant.get_suggested_questions()
        assert len(questions) >= 5

    def test_career_path_answer(self, sample_df):
        from src.ai_assistant import SkillPulseAssistant
        assistant = SkillPulseAssistant(df=sample_df)
        answer = assistant.answer("How to become a cloud engineer?")
        assert "roadmap" in answer.lower() or "career" in answer.lower()


class TestReportGenerator:
    def test_generate_csv(self, sample_df):
        from src.report_generator import generate_csv
        csv_bytes = generate_csv(sample_df, "test_report")
        assert isinstance(csv_bytes, bytes)
        assert len(csv_bytes) > 0
        assert b"job_title" in csv_bytes or b"job_id" in csv_bytes

    def test_generate_excel(self, sample_df):
        from src.report_generator import generate_excel
        excel_bytes = generate_excel({"Jobs": sample_df}, "test_excel")
        assert isinstance(excel_bytes, bytes)
        assert len(excel_bytes) > 0

    def test_generate_pdf(self):
        from src.report_generator import generate_pdf_report
        content = {
            "sections": [
                {"title": "Test Section", "text": "This is a test report."},
                {"title": "Data", "table": pd.DataFrame([{"a": 1, "b": 2}])}
            ]
        }
        pdf_bytes = generate_pdf_report(content, "Test Report")
        assert isinstance(pdf_bytes, bytes)
        assert len(pdf_bytes) > 100

    def test_build_market_report(self, sample_df):
        from src.report_generator import build_job_market_report
        content = build_job_market_report(sample_df)
        assert "sections" in content
        assert len(content["sections"]) > 0

    def test_build_skill_demand_report(self, sample_df):
        from src.report_generator import build_skill_demand_report
        content = build_skill_demand_report(sample_df)
        assert "sections" in content

    def test_build_salary_report(self, sample_df):
        from src.report_generator import build_salary_report
        content = build_salary_report(sample_df)
        assert "sections" in content

    def test_build_quality_report(self, sample_df):
        from src.report_generator import build_data_quality_report
        content = build_data_quality_report(sample_df, sample_df)
        assert "sections" in content


class TestAutomation:
    def test_validation_with_data(self, sample_df):
        from src.automation import run_data_validation
        result = run_data_validation(sample_df)
        assert "valid" in result
        assert "total_records" in result
        assert result["total_records"] == 3

    def test_validation_no_data(self):
        from src.automation import run_data_validation
        result = run_data_validation(pd.DataFrame())
        assert result["valid"] is False

    def test_automation_report(self, tmp_path, monkeypatch):
        from src import database as db_mod
        db_file = tmp_path / "auto_test.db"
        monkeypatch.setattr(db_mod, "DB_PATH", db_file)
        db_mod.init_db()

        from src.automation import generate_automation_report
        report = generate_automation_report()
        assert "ingestion_runs" in report
        assert isinstance(report["ingestion_runs"], list)


class TestEdgeCases:
    def test_skill_demand_no_skills(self):
        """DataFrame with no skills column should handle gracefully."""
        from src.skill_extraction import compute_skill_demand
        df = pd.DataFrame([{"job_id": "X1", "job_title": "Dev", "required_skills": None}])
        result = compute_skill_demand(df)
        assert isinstance(result, pd.DataFrame)

    def test_analytics_with_null_dates(self):
        from src.analytics import monthly_job_trends
        df = pd.DataFrame([
            {"job_id": "X1", "job_title": "Dev", "posted_date": None},
            {"job_id": "X2", "job_title": "Dev2", "posted_date": "2024-01-01"},
        ])
        result = monthly_job_trends(df)
        # Should not error; null dates are dropped
        assert isinstance(result, pd.DataFrame)

    def test_recommend_jobs_no_match(self, sample_df):
        from src.recommendation import recommend_jobs
        result = recommend_jobs(
            ["Skill_XYZ_123"],
            sample_df,
            target_role="NonexistentRole"
        )
        # Should return a DataFrame (possibly empty or with low scores)
        assert isinstance(result, pd.DataFrame)

    def test_clean_already_clean_dataset(self, sample_df):
        from src.data_cleaning import clean_dataset
        result = clean_dataset(sample_df)
        assert result["cleaned_df"] is not None
        assert result["stats"]["duplicates_removed"] == 0

    def test_missing_api_credentials(self):
        """AI assistant should work without watsonx credentials."""
        import os
        # Ensure no credentials in env
        env_bak = os.environ.pop("WATSONX_API_KEY", None)
        try:
            from src.ai_assistant import SkillPulseAssistant
            assistant = SkillPulseAssistant()
            assert assistant._watsonx_client is None
        finally:
            if env_bak:
                os.environ["WATSONX_API_KEY"] = env_bak
