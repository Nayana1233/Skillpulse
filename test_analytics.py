"""
test_analytics.py – Tests for the analytics module.
"""
import pytest
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.analytics import (
    apply_filters, compute_kpis, top_skills_chart_data,
    monthly_job_trends, industry_distribution, location_distribution,
    salary_distribution, experience_distribution, work_mode_distribution,
    salary_by_role, salary_by_location, salary_by_experience,
    compare_roles, get_filter_options, role_skill_heatmap_data
)


class TestApplyFilters:
    def test_location_filter(self, sample_df):
        filtered = apply_filters(sample_df, {"location": ["Bengaluru"]})
        assert len(filtered) == 1
        assert filtered.iloc[0]["location_norm"] == "Bengaluru"

    def test_industry_filter(self, sample_df):
        filtered = apply_filters(sample_df, {"industry": ["IT Services"]})
        assert len(filtered) == 1

    def test_experience_filter(self, sample_df):
        filtered = apply_filters(sample_df, {"experience": ["Mid"]})
        assert len(filtered) == 1

    def test_no_filter(self, sample_df):
        filtered = apply_filters(sample_df, {})
        assert len(filtered) == len(sample_df)

    def test_search_filter(self, sample_df):
        filtered = apply_filters(sample_df, {"search": "cloud"})
        assert len(filtered) >= 1

    def test_work_mode_filter(self, sample_df):
        filtered = apply_filters(sample_df, {"work_mode": ["Remote"]})
        assert len(filtered) == 1

    def test_empty_df(self):
        result = apply_filters(pd.DataFrame(), {"location": ["Mumbai"]})
        assert result.empty

    def test_no_match_returns_empty(self, sample_df):
        filtered = apply_filters(sample_df, {"industry": ["NonexistentIndustry"]})
        assert len(filtered) == 0


class TestComputeKPIs:
    def test_returns_dict(self, sample_df):
        kpis = compute_kpis(sample_df)
        assert isinstance(kpis, dict)

    def test_total_jobs(self, sample_df):
        kpis = compute_kpis(sample_df)
        assert kpis["total_jobs"] == 3

    def test_total_companies(self, sample_df):
        kpis = compute_kpis(sample_df)
        assert kpis["total_companies"] == 3

    def test_top_skill_present(self, sample_df):
        kpis = compute_kpis(sample_df)
        assert kpis["top_skill"] != "N/A"

    def test_empty_df(self):
        kpis = compute_kpis(pd.DataFrame())
        assert kpis["total_jobs"] == 0

    def test_salary_metrics(self, sample_df):
        kpis = compute_kpis(sample_df)
        # Only 2 of 3 rows have salary_avg
        assert kpis["avg_salary"] is not None


class TestTopSkillsChartData:
    def test_returns_dataframe(self, sample_df):
        result = top_skills_chart_data(sample_df)
        assert isinstance(result, pd.DataFrame)

    def test_has_skill_column(self, sample_df):
        result = top_skills_chart_data(sample_df)
        assert "skill" in result.columns
        assert "count" in result.columns

    def test_respects_n_limit(self, sample_df):
        result = top_skills_chart_data(sample_df, n=2)
        assert len(result) <= 2

    def test_empty_df(self):
        result = top_skills_chart_data(pd.DataFrame())
        assert result.empty


class TestMonthlyJobTrends:
    def test_returns_dataframe(self, sample_df):
        result = monthly_job_trends(sample_df)
        assert isinstance(result, pd.DataFrame)

    def test_has_month_column(self, sample_df):
        result = monthly_job_trends(sample_df)
        assert "month" in result.columns
        assert "count" in result.columns

    def test_counts_correct(self, sample_df):
        result = monthly_job_trends(sample_df)
        assert result["count"].sum() == 3

    def test_sorted_chronologically(self, sample_df):
        result = monthly_job_trends(sample_df)
        months = result["month"].tolist()
        assert months == sorted(months)


class TestDistributions:
    def test_industry_distribution(self, sample_df):
        result = industry_distribution(sample_df)
        assert len(result) == 3

    def test_location_distribution(self, sample_df):
        result = location_distribution(sample_df)
        assert len(result) >= 1

    def test_experience_distribution(self, sample_df):
        result = experience_distribution(sample_df)
        assert len(result) == 3  # Entry, Mid, Senior

    def test_work_mode_distribution(self, sample_df):
        result = work_mode_distribution(sample_df)
        assert len(result) >= 2  # Remote, Onsite, Hybrid

    def test_salary_distribution(self, sample_df):
        sal = salary_distribution(sample_df)
        # Only 2 rows have salary
        assert len(sal) == 2


class TestSalaryAnalytics:
    def test_salary_by_role(self, sample_df):
        result = salary_by_role(sample_df)
        # Should have 2 roles with salary data
        assert len(result) >= 1

    def test_salary_by_location(self, sample_df):
        result = salary_by_location(sample_df)
        assert len(result) >= 1

    def test_salary_by_experience(self, sample_df):
        result = salary_by_experience(sample_df)
        assert len(result) >= 1


class TestCompareRoles:
    def test_compare_two_roles(self, sample_df):
        result = compare_roles(sample_df, ["Data Scientist", "Cloud Engineer"])
        assert "Data Scientist" in result
        assert "Cloud Engineer" in result

    def test_posting_counts(self, sample_df):
        result = compare_roles(sample_df, ["Data Scientist", "Cloud Engineer"])
        assert result["Data Scientist"]["posting_count"] == 1
        assert result["Cloud Engineer"]["posting_count"] == 1

    def test_skills_present(self, sample_df):
        result = compare_roles(sample_df, ["Data Scientist"])
        assert len(result["Data Scientist"]["top_skills"]) > 0


class TestGetFilterOptions:
    def test_returns_dict(self, sample_df):
        opts = get_filter_options(sample_df)
        assert isinstance(opts, dict)
        assert "locations" in opts
        assert "industries" in opts
        assert "job_roles" in opts

    def test_locations_populated(self, sample_df):
        opts = get_filter_options(sample_df)
        assert len(opts["locations"]) > 0
