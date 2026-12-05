# SkillPulse – Complete Technical Documentation

> **Version:** 1.0 | **Type:** CSE Academic Project | **Language:** Python 3.10+

---

## Table of Contents

1. [Project Overview and Problem Statement](#1-project-overview-and-problem-statement)
2. [Technology Stack](#2-technology-stack)
3. [System Architecture and Project Workflow](#3-system-architecture-and-project-workflow)
4. [Module and Feature Explanation](#4-module-and-feature-explanation)
5. [AI/ML Algorithms, Models and Implementation](#5-aiml-algorithms-models-and-implementation)
6. [Database Tables and Relationships](#6-database-tables-and-relationships)
7. [Dataset and Data Preprocessing](#7-dataset-and-data-preprocessing)
8. [Important Files and Their Responsibilities](#8-important-files-and-their-responsibilities)
9. [Installation, Dependencies and Execution Steps](#9-installation-dependencies-and-execution-steps)
10. [Testing, Limitations and Future Enhancements](#10-testing-limitations-and-future-enhancements)

---

## 1. Project Overview and Problem Statement

### Problem Statement

Students, freshers and early-career professionals lack access to consolidated, actionable intelligence about the job market. They struggle to identify which technical skills are in demand, where to focus their learning effort, how their current skills compare to job requirements and what career roadmap to follow — all without expensive tools or access to premium data sources.

### Proposed Solution

**SkillPulse** is a full-stack, data-driven web application that processes uploaded job market datasets (CSV/Excel), stores structured records in a local SQLite database and delivers a comprehensive suite of analytics, AI-powered recommendations and career guidance — entirely offline and without any paid third-party API dependency (IBM watsonx.ai integration is optional).

### Primary Objectives

| # | Objective |
|---|-----------|
| 1 | Analyze job market data and identify the most in-demand technical and soft skills |
| 2 | Discover emerging technologies and rising job roles using trend analysis |
| 3 | Analyze company hiring patterns, salary trends and location distributions |
| 4 | Identify individual skill gaps against real job market requirements |
| 5 | Recommend personalized career paths and learning roadmaps |
| 6 | Automate data cleaning, processing and reporting workflows |
| 7 | Provide interactive dashboards with actionable, role-specific insights |

### Target Users

- Final-year CS/IT students seeking market intelligence before placement season
- Freshers identifying skill gaps vs. real job requirements
- Working professionals planning a career transition
- Academic faculty analyzing market trends for curriculum design

---

## 2. Technology Stack

| Layer | Technology | Version | Purpose |
|-------|------------|---------|---------|
| Language | Python | 3.10+ | Core application runtime |
| Frontend | Streamlit | ≥1.32.0 | Web UI, interactive widgets, session state, page routing |
| Database | SQLite | (stdlib) | Local relational data store (WAL mode, FK enforcement) |
| ORM/SQL | sqlite3 (stdlib) + SQLAlchemy | ≥2.0.0 | Parameterized queries; SQLAlchemy listed as dependency for future use |
| Data Processing | Pandas | ≥2.0.0 | DataFrame operations, groupby, merge, pivot, time-series |
| Numerical | NumPy | ≥1.24.0 | Array operations, polyfit for regression slope, random |
| Visualization | Plotly | ≥5.18.0 | All interactive charts (bar, pie, line, scatter, box, heatmap) |
| Machine Learning | Scikit-learn | ≥1.3.0 | TF-IDF vectorization, cosine similarity, Linear Regression, MAE/RMSE |
| NLP | Dictionary-based (custom) | — | Skill extraction via regex phrase matching against curated catalog |
| PDF Parsing | PyMuPDF (fitz) | ≥1.23.0 | Primary PDF text extractor for resume analysis |
| PDF Fallback | pypdf | ≥4.0.0 | Pure-Python fallback when PyMuPDF is unavailable |
| DOCX Parsing | python-docx | ≥1.1.0 | DOCX resume text extraction (stdlib zipfile fallback included) |
| PDF Reports | ReportLab | ≥4.0.0 | Server-side PDF report generation with tables and styled layouts |
| Excel Export | XlsxWriter | ≥3.1.0 | Multi-sheet Excel workbook generation with auto-fit columns |
| Excel Read | openpyxl | ≥3.1.0 | Reading Excel files during dataset upload |
| Environment | python-dotenv | ≥1.0.0 | Loading `.env` file for optional IBM watsonx.ai credentials |
| AI (Optional) | ibm-watsonx-ai | (not in requirements.txt) | LLM-backed responses for the AI Market Assistant (optional) |
| Testing | Pytest | ≥7.4.0 | Unit and integration test suite (169 tests) |
| Styling | Custom CSS | — | `assets/styles.css` injected into Streamlit via `st.markdown` |

---

## 3. System Architecture and Project Workflow

### High-Level Architecture

```
┌────────────────────────────────────────────────────────────┐
│                    Streamlit Frontend                       │
│         app.py  (entry point, routing, session state)       │
│  ┌────────────────────────────────────────────────────┐    │
│  │  pages/  (15 page modules, executed via exec())    │    │
│  └────────────────────────────────────────────────────┘    │
└──────────────────────────┬─────────────────────────────────┘
                           │  Python function calls
┌──────────────────────────▼─────────────────────────────────┐
│                   Backend Services (src/)                   │
│                                                             │
│  database.py     ←── All SQLite CRUD and schema management  │
│  ingest.py       ←── File upload, validation, DB insertion  │
│  data_cleaning.py←── Normalization, dedup, date parsing     │
│  skill_extraction.py ←── NLP skill detection from text      │
│  analytics.py    ←── KPIs, charts, filters, comparisons     │
│  recommendation.py ←── TF-IDF + cosine similarity engine    │
│  resume_analyzer.py ←── PDF/DOCX/TXT parsing + matching     │
│  skill_gap.py    ←── Gap analysis vs. market data           │
│  career_roadmap.py ←── Personalized learning roadmaps       │
│  forecasting.py  ←── Linear regression demand forecasting   │
│  ai_assistant.py ←── Rule-based + optional watsonx.ai chat  │
│  report_generator.py ←── CSV / Excel / PDF export           │
│  automation.py   ←── Data refresh, backup, validation       │
└──────────────────────────┬─────────────────────────────────┘
                           │  sqlite3 (WAL mode)
┌──────────────────────────▼─────────────────────────────────┐
│          SQLite Database  (data/skillpulse.db)              │
│  jobs  │  companies  │  skills  │  job_skills               │
│  career_roles  │  role_skills  │  ingestion_runs            │
│  learning_resources                                         │
└─────────────────────────────────────────────────────────────┘
                           │  CSV/Excel
┌──────────────────────────▼─────────────────────────────────┐
│          Data Files                                         │
│  data/demo/    ←── SkillPulse_Demo.csv (demo dataset)       │
│  data/raw/     ←── Saved copies of uploaded raw files       │
│  data/processed/ ←── Cleaned CSV saved after ingestion      │
│  config/       ←── skills.json, learning_resources.json     │
└─────────────────────────────────────────────────────────────┘
```

### Data Flow (End to End)

```
User uploads CSV/Excel
        ↓
ingest.py: validate_file() → load_raw_dataframe() → auto_map_columns()
        ↓
data_cleaning.py: clean_dataset()
  - Remove duplicate job_id rows
  - Remove duplicates on (title + company + location + date)
  - Normalize job titles, locations, company names
  - Parse and standardize dates (8 format variants)
  - Validate and swap inverted salary ranges
  - Compute salary_avg = (min + max) / 2
  - Flag rows with missing job_id as is_valid=0
        ↓
ingest.py: ingest_dataframe()
  - Save processed CSV to data/processed/
  - Save raw copy to data/raw/
  - For each valid row:
      ├── get_or_create_company() → companies table
      ├── bulk_upsert_jobs()       → jobs table
      └── extract_skills_from_job() → skills + job_skills tables
  - Log run to ingestion_runs table
        ↓
app.py: get_jobs_dataframe() on startup
  - SELECT jobs JOIN companies + GROUP_CONCAT(skills) per job
  - Load into st.session_state["df"]
        ↓
All 15 page modules read from st.session_state["df"]
and call src/ backend functions for analytics, ML, etc.
```

### Navigation Flow

`app.py` maintains a `current_page` key in Streamlit session state. Each sidebar button updates `current_page` and calls `st.rerun()`. The router reads the current page, looks up the corresponding file path in the `PAGES` dict and executes it via `exec(compile(...))`, passing `__file__` so relative imports resolve correctly.

---

## 4. Module and Feature Explanation

### 4.1 `app.py` — Main Entry Point

- Configures Streamlit page settings (title, icon, layout, sidebar state)
- Loads custom CSS from `assets/styles.css` on every render
- Initializes the SQLite database (once per session via `@st.cache_resource`)
- Loads job data from DB into `st.session_state["df"]` on startup
- Renders the sidebar with navigation buttons and dataset status indicator
- Routes to the selected page via `exec()` call

### 4.2 Pages (pages/)

| File | Page Name | Key Functionality |
|------|-----------|-------------------|
| `01_home.py` | 🏠 Home | Platform overview, quick-access cards, live KPI summary (total jobs, companies, top skill, avg salary) |
| `02_market_overview.py` | 📊 Market Overview | Full dashboard: KPI tiles, top skills bar chart, monthly job trend line, industry/location pie charts, experience distribution, role-skill heatmap |
| `03_skill_demand.py` | 🔥 Skill Demand Analytics | NLP skill extraction, demand frequency table, monthly skill trend lines, emerging vs. declining skills (slope-based), skill co-occurrence matrix |
| `04_job_explorer.py` | 🔍 Job Explorer | Search bar, multi-select filters (location, industry, role, experience, work mode, employment type), sortable paginated job table with detailed row view |
| `05_salary_intelligence.py` | 💰 Salary Intelligence | Salary by role (avg/median/min/max), salary by location, salary by experience, box plot distributions, salary histogram |
| `06_resume_analyzer.py` | 📄 Resume Analyzer | File upload (PDF/DOCX/TXT), skill extraction, experience/education detection, job matching, improvement issues chart, role comparison |
| `07_skill_gap.py` | 🎯 Skill Gap Analyzer | Skill input (manual or from resume), target role selection, gap vs. market data, priority badges (High/Medium/Low), recommended next skills |
| `08_career_roadmap.py` | 🗺️ AI Career Roadmap | Selects one of 10 pre-defined career paths from `learning_resources.json`, filters topics by current skills, 12-week schedule, projects, certs, resources |
| `09_job_recommendations.py` | 💼 Job Recommendations | Input skills/preferences → TF-IDF + skill match → ranked job list with match %, matched skills, missing skills and reasoning |
| `10_forecasting.py` | 📈 Future Demand Forecast | Monthly aggregation, linear regression, forecasted values for next 3–6 months, MAE/RMSE validation, naive baseline comparison |
| `11_role_comparison.py` | ⚖️ Role Comparison | Select 2–4 roles, side-by-side comparison of top skills, salary stats, posting counts, experience distribution, location distribution |
| `12_ai_assistant.py` | 🤖 AI Market Assistant | Chat interface; routes to watsonx.ai if credentials present, else rule-based pattern matching engine backed by live dataset analytics |
| `13_dataset_management.py` | 📂 Dataset Management | File upload widget → triggers full ingestion pipeline, column mapping preview, ingestion audit log table, manual refresh trigger |
| `14_reports.py` | 📥 Reports & Downloads | Generates and downloads CSV, multi-sheet Excel and PDF reports for: job market, skill demand, salary analysis, data quality |
| `15_about.py` | ℹ️ About Project | Project description, architecture diagram, schema reference, deployment guide displayed as static content |

### 4.3 `src/database.py` — Database Layer

Manages all interactions with `data/skillpulse.db`. Key functions:

- **`init_db()`** — Creates all 8 tables if they do not exist. Uses `executescript()` with `CREATE TABLE IF NOT EXISTS`. Enables WAL journal mode and foreign key enforcement on every connection.
- **`get_connection()`** — Returns a `sqlite3.Connection` with `row_factory = sqlite3.Row` (dict-like rows) and FK+WAL PRAGMAs applied.
- **`execute_query(sql, params, fetch)`** — Parameterized SELECT helper; returns list of dicts (`fetch='all'`), single dict (`fetch='one'`) or None.
- **`execute_write(sql, params, many)`** — Parameterized INSERT/UPDATE/DELETE; supports `executemany` for bulk operations; rolls back on exception.
- **`get_or_create_company(name, normalized)`** — Upsert pattern: SELECT then INSERT if not found.
- **`get_or_create_skill(name, category)`** — Same upsert pattern for skill registry.
- **`bulk_upsert_jobs(jobs_data)`** — Loops through records, skips existing `job_id`, inserts new rows, returns inserted count.
- **`upsert_job_skills(job_id, skill_ids)`** — `INSERT OR IGNORE` to maintain the many-to-many `job_skills` table.
- **`log_ingestion_run(...)`** — Writes an audit record to `ingestion_runs` table with start/finish timestamps, row counts and status.
- **`get_db_stats()`** — Returns row counts for 5 key tables for the UI dashboard.

### 4.4 `src/ingest.py` — Ingestion Pipeline

- **`validate_file(file_path)`** — Checks existence, file extension (`.csv`, `.xlsx`, `.xls`), and size limit (50 MB).
- **`load_raw_dataframe(file_path)`** — Reads CSV (dtype=str, low_memory=False) or Excel into Pandas DataFrame; strips column name whitespace.
- **`auto_map_columns(df_columns)`** — Attempts automatic column name mapping to the standard schema using exact lowercase match and keyword fuzzy match (e.g., `"title"` → `job_title`, `"city"` → `location`). User-supplied mappings override auto-detected ones.
- **`ingest_dataframe(df, filename)`** — The core pipeline: clean → save processed/raw CSVs → iterate rows → upsert companies, jobs, skills → log run → return result dict.
- **`get_jobs_dataframe()`** — Full SQL JOIN query that loads all valid jobs with aggregated `required_skills` (via `GROUP_CONCAT`) back into a flat DataFrame for the UI.

### 4.5 `src/data_cleaning.py` — Data Cleaning

Normalization dictionaries defined at module level:

- **`TITLE_NORMALIZATIONS`** — 12 abbreviation expansions (e.g., `"sr."` → `"Senior"`, `"ml "` → `"Machine Learning "`)
- **`LOCATION_NORMALIZATIONS`** — 20 Indian city aliases (e.g., `"bangalore"` → `"Bengaluru"`, `"wfh"` → `"Remote"`)
- **`EMPLOYMENT_TYPES`**, **`WORK_MODES`**, **`EXPERIENCE_LEVELS`** — Allowed value sets for categorical validation

Key functions:
- **`normalize_text()`** — Strips whitespace and collapses multiple spaces.
- **`normalize_job_title()`** — Applies `TITLE_NORMALIZATIONS` regex substitutions.
- **`normalize_location()`** — Lowercase dict lookup with `.title()` fallback.
- **`normalize_company()`** — Strips legal suffixes (Pvt, Ltd, Inc, Corp, LLP) using regex.
- **`validate_salary()`** — Converts to float, sets None for non-positive values, swaps inverted min/max.
- **`parse_date()`** — Tries 8 format strings in order; returns ISO `YYYY-MM-DD` or None.
- **`clean_dataset(df)`** — Orchestrates all above steps; computes `salary_avg`, adds `job_title_norm`, `company_norm`, `location_norm`; flags invalid rows; returns stats dict.
- **`generate_quality_report(original, cleaned)`** — Before/after comparison of null counts, duplicate counts and salary coverage.

### 4.6 `src/skill_extraction.py` — NLP Skill Extraction

Skill catalog loaded from `config/skills.json` at import time:
- **86 technical skills** (programming languages, frameworks, cloud, ML, databases, tools)
- **17 soft skills** (communication, teamwork, leadership, etc.)
- **63 skill aliases** for normalization (e.g., `"sklearn"` → `"Scikit-learn"`, `"k8s"` → `"Kubernetes"`)

Skills sorted longest-first to enable greedy matching (prevents partial matches).

Key functions:
- **`normalize_skill(skill)`** — Alias lookup then case-insensitive ALL_SKILLS match, then `.title()` fallback.
- **`extract_skills_from_text(text)`** — Regex word-boundary scan over all 103 known skills; returns deduplicated normalized list.
- **`extract_skills_from_csv_field(skills_str)`** — Splits on `;` or `,`, normalizes each part.
- **`extract_skills_from_job(row)`** — Merges CSV field skills + text-extracted skills; CSV field takes precedence.
- **`compute_skill_demand(df)`** — Counts how many jobs require each skill; returns DataFrame with `skill, count, pct_jobs, category`.
- **`compute_monthly_skill_trends(df, top_n=10)`** — Monthly pivot table of top-N skill demand counts.
- **`compute_skill_cooccurrence(df, top_n=20)`** — Builds N×N matrix counting how often skill pairs co-appear in job postings.
- **`identify_emerging_skills(df, min_months=3)`** — Applies `np.polyfit(x, y, 1)` to monthly counts; positive slope = emerging.

### 4.7 `src/analytics.py` — Analytics Engine

- **`apply_filters(df, filters)`** — Applies up to 8 filter dimensions: location, industry, job_role, experience, employment_type, work_mode, salary range, date range, and free-text search (title/company/industry).
- **`compute_kpis(df)`** — Returns 9 KPI values: total_jobs, total_companies, unique_roles, unique_skills, top_skill, top_location, avg_salary, median_salary, last_updated.
- **`top_skills_chart_data(df, n=15)`** — Top N skills by posting count with percentage.
- **`monthly_job_trends(df)`** — Groups by `posted_date` period-month; returns sorted count series.
- **`industry_distribution(df)`** — `groupby("industry").size()`.
- **`location_distribution(df)`** — Uses `location_norm` column preferentially.
- **`salary_by_role/location/experience(df)`** — `groupby().agg(["mean", "median", "min", "max", "count"])` on `salary_avg`.
- **`role_skill_heatmap_data(df, top_roles=10, top_skills=12)`** — Builds role × skill count matrix for heatmap visualization.
- **`compare_roles(df, roles)`** — Returns per-role stats dict: top 10 skills, salary stats, experience distribution, location distribution, posting count.
- **`get_filter_options(df)`** — Returns sorted unique values for all 6 filter dropdowns.

### 4.8 `src/recommendation.py` — Job Recommendation Engine

Implements a hybrid scoring model (see Section 5 for algorithm details).

- Accepts: `user_skills` list, filters (target_role, experience, location, industry, work_mode), `top_n`
- Pre-filters the DataFrame to at most 2,000 rows for performance
- Returns DataFrame with columns: `job_title, company_name, location, industry, salary_avg, experience_level, work_mode, employment_type, required_skills, application_url, skill_match_pct, recommendation_score, matched_skills, missing_skills, reason`

### 4.9 `src/resume_analyzer.py` — Resume Parser

- **`extract_text_from_pdf(bytes)`** — Tries PyMuPDF first (C extension, fast); falls back to pypdf (pure-Python).
- **`extract_text_from_docx(bytes)`** — Tries python-docx first; falls back to stdlib `zipfile` + `xml.etree` to parse `word/document.xml` directly (no native DLLs required).
- **`extract_text_from_txt(bytes)`** — Tries UTF-8, Latin-1 and CP1252 encodings in order.
- **`analyze_resume(bytes, filename)`** — Full pipeline: extract text → separate technical/soft skills → detect experience years via regex → detect education keywords.
- **`match_resume_to_jobs(resume_skills, df, target_role, top_n)`** — TF-IDF cosine similarity between resume and job texts; combined score = TF-IDF×50 + skill_match_pct×0.5.
- **`compare_resume_to_role(resume_skills, df, target_role)`** — Aggregates skill frequencies across all postings for the role; computes coverage %; classifies missing skills as high/medium/low priority.
- **`get_resume_suggestions(analysis, comparison)`** — Generates text recommendations based on detected gaps (too few technical skills, missing experience years, short word count, high-priority missing skills).
- **`get_improvement_issues(analysis, comparison)`** — Returns structured issue list (section, issue, status, severity) for a visual improvement chart in the UI.

### 4.10 `src/skill_gap.py` — Skill Gap Analyzer

- **`analyze_skill_gap(user_skills, target_role, df, experience_level, industry, location)`** — Filters jobs, aggregates required skills using `Counter`, compares against user skill set, categorizes missing skills by priority (High ≥50%, Medium 25–49%, Low <25%), picks top 6 `recommended_next` skills (high priority first).
- **`get_role_requirements(role, df)`** — Returns skill frequency table for a role (top 20 skills).

### 4.11 `src/career_roadmap.py` — Career Roadmap Generator

Loads `config/learning_resources.json` at import time. Contains detailed roadmaps for **10 career paths**: Data Analyst, Data Scientist, AI Engineer, Machine Learning Engineer, Software Developer, Full Stack Developer, Cloud Engineer, Cybersecurity Analyst, Business Analyst, Data Engineer.

Each path includes:
- Beginner / intermediate / advanced topic lists with `duration_weeks`
- 5 portfolio project suggestions
- 4 industry certifications
- 4 learning resources (free/paid)
- 6 interview topics

Key logic in `generate_roadmap()`:
- Case-insensitive partial match of `target_role` to available path names
- Topics already known by the user are flagged `already_known: True` and given 1.5 hrs/day instead of 2
- Topics matching missing skills are flagged `priority: "high"`
- Total estimated weeks computed by summing `duration_weeks` of unknown topics only
- 12-week schedule generated by `_generate_weekly_schedule()` (adjusts starting level for Mid/Senior users)
- Falls back to `_generate_generic_roadmap()` for unrecognized roles

### 4.12 `src/forecasting.py` — Demand Forecasting

See Section 5 for the full algorithmic description.

- **`prepare_time_series(df, skill=None)`** — Aggregates monthly job/skill counts; assigns sequential integer `month_num` as the feature.
- **`evaluate_data_sufficiency(monthly_df)`** — Checks minimum 6 months and 50 total records.
- **`naive_forecast(monthly_df, periods)`** — Returns last observed value repeated `periods` times.
- **`linear_regression_forecast(monthly_df, periods)`** — Fits `sklearn.linear_model.LinearRegression`, 80/20 chronological split, computes MAE/RMSE on test, forecasts future months, ensures non-negative predictions.
- **`forecast_skill_demand(df, skill, periods=3)`** — Full pipeline for a specific skill with disclaimer.
- **`forecast_overall_demand(df, periods=6)`** — Full pipeline for overall posting volume.

### 4.13 `src/ai_assistant.py` — AI Market Assistant

`SkillPulseAssistant` class with two operating modes:

**IBM watsonx.ai Mode** (when `WATSONX_API_KEY` and `WATSONX_PROJECT_ID` env vars are set):
- Uses `ibm-watsonx-ai` package to initialize `ModelInference` with model `ibm/granite-13b-instruct-v2`
- Builds a dataset context summary (KPIs + top skills) and injects it into the LLM prompt
- Falls back to rule-based if the LLM call fails

**Rule-Based Mode** (default, no credentials required):
- 10 intent categories detected via keyword matching in the question string:
  - Skill demand, role-specific skills, job counts, location, industry, salary, emerging skills, resume/gap, career path, skill-industry queries
- Each intent calls the relevant `analytics.py` or `skill_extraction.py` function and formats a markdown response using live dataset data
- Provides suggested questions list for the UI chat prompt area

### 4.14 `src/report_generator.py` — Report Exporter

- **`generate_csv(df, name)`** — UTF-8 CSV bytes from any DataFrame.
- **`generate_excel(dataframes_dict, name)`** — Multi-sheet `.xlsx` using `xlsxwriter`; each sheet auto-fits column widths (capped at 50 chars).
- **`generate_pdf_report(content_dict, title)`** — ReportLab `SimpleDocTemplate` on A4; renders title, sections with text paragraphs and styled tables (alternating row colors, header background `#1e3a5f`); returns bytes.
- **Four report builders**: `build_job_market_report`, `build_skill_demand_report`, `build_salary_report`, `build_data_quality_report` — each call the relevant analytics functions and return a `{sections: [...]}` content dict.

### 4.15 `src/automation.py` — Automated Refresh

- **`refresh_data(source_path=None)`** — 4-step pipeline: find source → validate → backup processed data → re-ingest. Writes a log entry to `data/refresh_log.txt`. Rolls back to backup if ingestion fails.
- **`_backup_processed_data()`** — Copies all CSVs from `data/processed/` to `data/backup/` with timestamp suffix.
- **`_restore_backup()`** — Copies the 5 most recent backup CSVs back to `data/processed/`.
- **`run_data_validation(df)`** — Checks for missing titles, missing company names (>50%), salary coverage; returns structured report dict.
- **`generate_automation_report()`** — Returns last 10 `ingestion_runs` rows from the database.

---

## 5. AI/ML Algorithms, Models and Implementation

### 5.1 TF-IDF + Cosine Similarity (Job Recommendations & Resume Matching)

**Used in:** `src/recommendation.py` → `recommend_jobs()`, `src/resume_analyzer.py` → `match_resume_to_jobs()`

**Algorithm:**
1. Build a text corpus: concatenate `required_skills + " " + job_description + " " + job_title` for each job
2. Add the user's skills/resume text as the first document
3. Fit `TfidfVectorizer(ngram_range=(1, 2), max_features=1000)` on the full corpus
4. Compute `cosine_similarity(user_vector, job_vectors)` → TF-IDF score per job

**Skill Match Score** (direct, transparent signal):
```
skill_match_pct = |user_skills ∩ required_skills| / |required_skills| × 100
```

**Final Recommendation Score (Job Recommendations):**
```
recommendation_score = tfidf_score × 40 + skill_match_pct × 0.6
```
(TF-IDF contributes contextual/semantic similarity; skill match contributes explicit overlap)

**Combined Score (Resume Matching):**
```
combined_score = tfidf_score × 50 + skill_match_pct × 0.5
```

**Performance limit:** corpus is capped at 2,000 jobs (recommendations) or 1,000 jobs (resume matching) to stay responsive in a synchronous Streamlit session.

### 5.2 Linear Regression Forecasting

**Used in:** `src/forecasting.py`

**Algorithm:**
1. Aggregate monthly job/skill posting counts from `posted_date`
2. Create feature `X = [0, 1, 2, ..., n-1]` (month index)
3. 80/20 chronological train/test split (`split = max(int(n*0.8), n-3)`)
4. Fit `sklearn.linear_model.LinearRegression` on training portion
5. Evaluate on test: MAE and RMSE via `sklearn.metrics`
6. Forecast `periods` future months; clip predictions to ≥0
7. Naive baseline (last-value repeat) provided for comparison

**Data Requirements:**
- Minimum 6 months of data (`MIN_DATA_POINTS = 6`)
- Minimum 50 total job records (`MIN_JOB_COUNT = 50`)

**Outputs per forecast call:**
- `forecast`: list of predicted values
- `future_months`: ISO period strings for x-axis labels
- `slope`: regression coefficient (positive = growing demand)
- `trend`: `"increasing"` or `"decreasing"`
- `mae`, `rmse`: evaluation metrics on test split
- `naive_forecast`: baseline for visual comparison

### 5.3 Skill Trend Detection (Linear Regression Slope)

**Used in:** `src/skill_extraction.py` → `identify_emerging_skills()`

**Algorithm:**
1. Compute monthly skill demand pivot table (top 30 skills × months)
2. For each skill, extract the monthly count array `y`
3. Fit a degree-1 polynomial: `slope = np.polyfit(x, y, 1)[0]`
4. Sort skills by slope descending: highest positive slope = fastest growing

**Interpretation:** slope represents average additional job postings mentioning the skill per month.

### 5.4 Dictionary-Based NLP Skill Extraction

**Used in:** `src/skill_extraction.py` → `extract_skills_from_text()`

**Method:** Greedy regex phrase matching (not transformer-based NLP)

1. Skills sorted longest-first to match multi-word skills before their substrings (e.g., `"Machine Learning"` before `"Machine"`)
2. For each skill, compile `\b<skill>\b` regex and search in lowercased text
3. Matched skills passed through `normalize_skill()` alias lookup
4. Returns deduplicated sorted list

**Catalog size:** 86 technical + 17 soft = 103 known skills; 63 aliases

**Coverage note:** Skills not in the catalog will not be detected. Niche, new or domain-specific skills (e.g., Rust, newer LLM frameworks) may be absent unless added to `config/skills.json`.

### 5.5 Skill Gap Prioritization

**Used in:** `src/skill_gap.py`, `src/resume_analyzer.py`

**Algorithm:** Demand-frequency thresholding
```
demand_pct = frequency_in_filtered_jobs / total_filtered_jobs × 100

if demand_pct >= 50: priority = "high"
elif demand_pct >= 25: priority = "medium"
else: priority = "low"
```

This threshold-based classification requires no training data and is interpretable: a "high priority" skill appears in at least half the job postings for the target role.

---

## 6. Database Tables and Relationships

### Entity-Relationship Summary

```
companies ──< jobs >──< job_skills >── skills
                │
                └── ingestion_runs (audit log, no FK)

career_roles >──< role_skills >── skills

learning_resources (standalone lookup table)
```

### Table Definitions

#### `companies`
| Column | Type | Constraint | Description |
|--------|------|-----------|-------------|
| company_id | INTEGER | PRIMARY KEY AUTOINCREMENT | Internal company ID |
| name | TEXT | NOT NULL | Original company name as submitted |
| normalized | TEXT | NOT NULL UNIQUE | Cleaned name (legal suffixes removed, title-cased) |
| created_at | TEXT | DEFAULT datetime('now') | Insertion timestamp |

Index: `idx_companies_normalized ON companies(normalized)`

#### `skills`
| Column | Type | Constraint | Description |
|--------|------|-----------|-------------|
| skill_id | INTEGER | PRIMARY KEY AUTOINCREMENT | Internal skill ID |
| name | TEXT | NOT NULL UNIQUE | Canonical skill name |
| category | TEXT | NOT NULL DEFAULT 'technical' | `'technical'` or `'soft'` |
| created_at | TEXT | DEFAULT datetime('now') | Insertion timestamp |

Index: `idx_skills_name ON skills(name)`

#### `jobs`
| Column | Type | Constraint | Description |
|--------|------|-----------|-------------|
| job_id | TEXT | PRIMARY KEY | Unique job identifier from source data |
| job_title | TEXT | — | Original job title |
| job_title_norm | TEXT | — | Normalized job title (abbreviations expanded) |
| company_id | INTEGER | REFERENCES companies | Foreign key to companies |
| location | TEXT | — | Original location string |
| location_norm | TEXT | — | Normalized city name |
| industry | TEXT | — | Industry/sector |
| job_description | TEXT | — | Full job description text |
| experience_level | TEXT | — | Entry / Mid / Senior / Lead / Executive |
| salary_min | REAL | — | Minimum salary (NULL if undisclosed) |
| salary_max | REAL | — | Maximum salary (NULL if undisclosed) |
| salary_avg | REAL | — | Computed average: (min+max)/2 |
| currency | TEXT | — | Currency code (e.g., INR) |
| salary_period | TEXT | — | `annual`, `monthly`, etc. |
| employment_type | TEXT | — | Full-time, Part-time, Contract, Internship, Freelance |
| work_mode | TEXT | — | Remote, Onsite, Hybrid |
| education_req | TEXT | — | Education requirements |
| posted_date | TEXT | — | ISO 8601 date string (YYYY-MM-DD) |
| source | TEXT | — | Dataset source identifier |
| application_url | TEXT | — | Job application link |
| is_valid | INTEGER | DEFAULT 1 | 1=valid, 0=flagged (missing title/job_id) |
| ingestion_run_id | INTEGER | — | Reference to ingestion_runs (no FK constraint) |
| created_at | TEXT | DEFAULT datetime('now') | DB insertion timestamp |

Indexes: `job_title_norm`, `location_norm`, `industry`, `posted_date`, `experience_level`

#### `job_skills`
| Column | Type | Constraint | Description |
|--------|------|-----------|-------------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | Row ID |
| job_id | TEXT | NOT NULL REFERENCES jobs ON DELETE CASCADE | Foreign key |
| skill_id | INTEGER | NOT NULL REFERENCES skills | Foreign key |
| — | — | UNIQUE(job_id, skill_id) | Prevents duplicate associations |

Indexes: `idx_job_skills_job`, `idx_job_skills_skill`

#### `ingestion_runs`
| Column | Type | Description |
|--------|------|-------------|
| run_id | INTEGER PK | Auto-increment run identifier |
| filename | TEXT | Uploaded file name |
| total_rows | INTEGER | Total rows in source file |
| valid_rows | INTEGER | Rows successfully inserted |
| duplicate_rows | INTEGER | Rows skipped as duplicates |
| invalid_rows | INTEGER | Rows flagged as invalid |
| status | TEXT | `success` or `partial` |
| started_at | TEXT | ISO timestamp |
| finished_at | TEXT | ISO timestamp |
| notes | TEXT | Error count or other notes |

#### `career_roles`
| Column | Type | Description |
|--------|------|-------------|
| role_id | INTEGER PK | Auto-increment |
| role_name | TEXT UNIQUE | Career role name |
| description | TEXT | Role description |

#### `role_skills`
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER PK | Auto-increment |
| role_id | INTEGER | FK → career_roles |
| skill_id | INTEGER | FK → skills |
| priority | TEXT DEFAULT 'medium' | Skill priority for the role |

Unique constraint: `(role_id, skill_id)`

#### `learning_resources`
| Column | Type | Description |
|--------|------|-------------|
| resource_id | INTEGER PK | Auto-increment |
| role_name | TEXT | Career role name |
| level | TEXT | beginner / intermediate / advanced |
| topic | TEXT | Learning topic |
| resource_url | TEXT | Optional URL |
| resource_type | TEXT | free / paid / freemium |
| duration_weeks | INTEGER | Estimated weeks to complete |

---

## 7. Dataset and Data Preprocessing

### 7.1 Supported Dataset Schema

The application expects a CSV or Excel file with the following columns (column mapping is flexible — the auto-mapper handles common naming variants):

| Column | Type | Required | Notes |
|--------|------|----------|-------|
| job_id | TEXT | ✅ | Must be unique; rows without job_id are flagged invalid |
| job_title | TEXT | ✅ | Rows with blank title are flagged invalid |
| company_name | TEXT | Recommended | Defaults to `"Unknown"` if missing |
| location | TEXT | Recommended | Normalized to standard city name |
| industry | TEXT | Recommended | Free-text industry/sector |
| job_description | TEXT | Recommended | Used for NLP skill extraction |
| required_skills | TEXT | Recommended | Semicolon- or comma-separated skill list |
| experience_level | TEXT | Optional | Entry / Mid / Senior |
| salary_min | NUMERIC | Optional | Numeric; NULL if blank |
| salary_max | NUMERIC | Optional | Numeric; NULL if blank |
| currency | TEXT | Optional | e.g., INR |
| salary_period | TEXT | Optional | e.g., annual |
| employment_type | TEXT | Optional | Full-time, Contract, etc. |
| work_mode | TEXT | Optional | Remote / Onsite / Hybrid |
| education_requirements | TEXT | Optional | Free-text |
| posted_date | TEXT | Recommended | YYYY-MM-DD or other common formats |
| source | TEXT | Optional | Dataset source label |
| job_application_url | TEXT | Optional | Link to apply |

### 7.2 Demo Dataset

**File:** `SkillPulse_Updated_Dataset.csv` (project root) and `skillpulse/data/demo/SkillPulse_Demo.csv`

| Attribute | Detail |
|-----------|--------|
| Total rows | 2,000 synthetic job postings |
| Job roles | 10 (Data Scientist, Data Engineer, Cloud Engineer, Software Developer, Business Analyst, Cybersecurity Analyst, etc.) |
| Industries | 10 (IT Services, Healthcare, E-commerce, Education, Consulting, Finance, etc.) |
| Locations | Indian cities: Bengaluru, Mumbai, Delhi, Hyderabad, Chennai, Kolkata, Pune, Gurugram, Noida, Ahmedabad, Mysuru |
| Salary range | Entry ~₹500K–1.2M; Mid ~₹700K–1.5M; Senior ~₹1.5M–3M (annual INR) |
| Skills per job | 3–8 skills (from the 103-skill catalog) |
| Date range | 2024-06-01 to 2026-08-31 (synthetic) |
| Source | Labeled `"Synthetic demonstration data"` |
| IDs | Prefixed `DEMO-00001` through `DEMO-02000` |

**Note:** The dataset also contains extra columns `skill`, `role` and `requirement` which are non-standard. The auto-mapper ignores unrecognized columns; they do not affect ingestion.

### 7.3 Preprocessing Pipeline (Step-by-Step)

1. **Load** — `pd.read_csv(dtype=str)` or `pd.read_excel(dtype=str)` (all columns as string to prevent dtype inference issues)
2. **Column mapping** — Auto-map or user-provided rename dict applied
3. **Add missing columns** — Any of the 18 standard columns not present are added as `None`
4. **Deduplication**
   - Remove rows with duplicate `job_id` (keep first)
   - Remove rows with duplicate `(job_title, company_name, location, posted_date)` combination (keep first)
5. **Text normalization** — `normalize_text()` on title, company, location, industry (strip + collapse spaces)
6. **Title normalization** — Abbreviation expansion via regex substitution
7. **Company normalization** — Strip legal suffixes (Pvt, Ltd, Inc, Corp, LLP, Limited); title-case result
8. **Location normalization** — Dict lookup (20 Indian city variants + Remote/WFH); `.title()` fallback
9. **Missing titles** — Rows with blank `job_title` flagged `is_valid = 0`
10. **Date standardization** — Tries 8 format strings; unparse-able dates become `None`
11. **Salary validation** — Non-numeric → `None`; negative → `None`; inverted range → swap min/max; compute `salary_avg`
12. **Categorical normalization** — `employment_type`, `work_mode`, `experience_level` stripped of extra whitespace
13. **Invalid row flagging** — Rows with missing/empty `job_id` flagged `is_valid = 0`
14. **Quality report** — Before/after null counts, duplicate counts, salary coverage computed
15. **Save** — Cleaned data written to `data/processed/<filename>_cleaned.csv`; original to `data/raw/<filename>_raw.csv`
16. **DB insertion** — Valid rows upserted row-by-row; skills extracted and linked

---

## 8. Important Files and Their Responsibilities

```
SkillPulse/
├── SkillPulse_Updated_Dataset.csv      ← Demo dataset (2,000 synthetic job postings)
└── skillpulse/
    ├── app.py                          ← Main entry point: page config, CSS, DB init,
    │                                     session state, sidebar navigation, page router
    ├── init_and_load.py                ← One-time setup script: init DB + ingest demo data
    ├── requirements.txt                ← All Python dependencies with minimum versions
    ├── .env.example                    ← Template for optional IBM watsonx.ai config
    │
    ├── config/
    │   ├── skills.json                 ← 86 technical skills, 17 soft skills, 63 aliases
    │   └── learning_resources.json    ← 10 career path roadmaps with topics, projects,
    │                                     certifications, resources, interview topics
    │
    ├── assets/
    │   └── styles.css                  ← Custom CSS injected into Streamlit frontend
    │
    ├── src/                            ← All backend logic (pure Python, no Streamlit)
    │   ├── __init__.py
    │   ├── database.py                 ← SQLite schema, connection, CRUD helpers
    │   ├── ingest.py                   ← File validation, loading, pipeline, DB writing
    │   ├── data_cleaning.py            ← Normalization, dedup, date parsing, salary fix
    │   ├── skill_extraction.py         ← NLP skill detection, demand computation, trends
    │   ├── analytics.py                ← KPIs, filters, chart data, salary stats, compare
    │   ├── recommendation.py           ← TF-IDF + cosine similarity job recommendation
    │   ├── resume_analyzer.py          ← PDF/DOCX/TXT parsing, resume skill analysis
    │   ├── skill_gap.py                ← User vs. market gap analysis with prioritization
    │   ├── career_roadmap.py           ← Personalized roadmap generator from JSON config
    │   ├── forecasting.py              ← Linear regression demand forecasting with metrics
    │   ├── ai_assistant.py             ← Rule-based + optional watsonx.ai chat assistant
    │   ├── report_generator.py         ← CSV/Excel/PDF export generators
    │   └── automation.py               ← Data refresh, backup, validation workflows
    │
    ├── pages/                          ← 15 Streamlit page modules (UI only)
    │   ├── 01_home.py                  ← Platform landing page with KPI summary
    │   ├── 02_market_overview.py       ← Full market intelligence dashboard
    │   ├── 03_skill_demand.py          ← NLP skill analytics and trend charts
    │   ├── 04_job_explorer.py          ← Searchable, filterable job listing
    │   ├── 05_salary_intelligence.py   ← Salary breakdowns and distributions
    │   ├── 06_resume_analyzer.py       ← Resume upload, parse, match, suggest
    │   ├── 07_skill_gap.py             ← Personal skill gap vs. market data
    │   ├── 08_career_roadmap.py        ← AI career path and learning roadmap
    │   ├── 09_job_recommendations.py   ← Personalized job recommendation engine
    │   ├── 10_forecasting.py           ← Future demand prediction charts
    │   ├── 11_role_comparison.py       ← Side-by-side multi-role comparison
    │   ├── 12_ai_assistant.py          ← Conversational market intelligence chat
    │   ├── 13_dataset_management.py    ← Dataset upload and ingestion management
    │   ├── 14_reports.py               ← Report generation and download
    │   └── 15_about.py                 ← Project documentation and architecture
    │
    ├── data/
    │   ├── skillpulse.db               ← SQLite database (created by init_and_load.py)
    │   ├── demo/SkillPulse_Demo.csv    ← Demo dataset (copy of root-level CSV)
    │   ├── raw/                        ← Saved raw uploaded files (before cleaning)
    │   └── processed/                  ← Saved cleaned CSV files after each ingestion
    │
    └── tests/                          ← Pytest test suite
        ├── conftest.py                 ← Shared fixtures: sample_df, db_path
        ├── test_analytics.py           ← 35 analytics function tests
        ├── test_database.py            ← 11 database operation tests
        ├── test_data_cleaning.py       ← 19 data cleaning tests
        ├── test_ingest.py              ← 11 ingestion pipeline tests
        ├── test_misc.py                ← 5 edge case tests
        ├── test_recommendation.py      ← 9 recommendation engine tests
        ├── test_skill_extraction.py    ← 22 skill extraction tests
        ├── test_skill_gap.py           ← 10 skill gap tests
        └── __init__.py
```

---

## 9. Installation, Dependencies and Execution Steps

### Prerequisites

- Python 3.10 or later
- pip package manager
- Git (for cloning)

### Step-by-Step Installation

```bash
# 1. Navigate to the project directory
cd path/to/SkillPulse/skillpulse

# 2. Create a virtual environment
python -m venv venv

# 3. Activate the virtual environment
#    Windows:
venv\Scripts\activate
#    Linux / macOS:
source venv/bin/activate

# 4. Install all dependencies
pip install -r requirements.txt

# 5. (Optional) Configure IBM watsonx.ai
#    Windows:
copy .env.example .env
#    Linux / macOS:
cp .env.example .env
# Then edit .env and add your WATSONX_API_KEY and WATSONX_PROJECT_ID

# 6. Initialize database and load demo data
python init_and_load.py
```

### Dependencies (requirements.txt)

| Package | Min Version | Purpose |
|---------|-------------|---------|
| streamlit | 1.32.0 | Web application framework |
| pandas | 2.0.0 | Data manipulation and analysis |
| numpy | 1.24.0 | Numerical computations, polyfit |
| plotly | 5.18.0 | Interactive charts and visualizations |
| scikit-learn | 1.3.0 | TF-IDF, cosine similarity, Linear Regression, metrics |
| sqlalchemy | 2.0.0 | Listed as dependency (stdlib sqlite3 used directly) |
| openpyxl | 3.1.0 | Reading Excel files during dataset upload |
| pymupdf | 1.23.0 | Fast PDF text extraction (C extension) |
| pypdf | 4.0.0 | Pure-Python PDF fallback |
| python-docx | 1.1.0 | DOCX resume text extraction |
| reportlab | 4.0.0 | PDF report generation |
| python-dotenv | 1.0.0 | Loading .env configuration |
| pytest | 7.4.0 | Test runner |
| xlsxwriter | 3.1.0 | Excel report generation |

**Not in requirements.txt (optional):**
- `ibm-watsonx-ai` — Required only for IBM watsonx.ai AI assistant. Install manually: `pip install ibm-watsonx-ai`

### Running the Application

```bash
# From the skillpulse/ directory (with venv active):
streamlit run app.py
```

The app opens at `http://localhost:8501`

### Manual Data Refresh

```bash
# From the skillpulse/ directory:
python -c "from src.automation import refresh_data; print(refresh_data())"
```

### Environment Variables (.env)

```ini
WATSONX_API_KEY=your_api_key_here
WATSONX_PROJECT_ID=your_project_id_here
WATSONX_URL=https://us-south.ml.cloud.ibm.com
AUTO_REFRESH_SOURCE=/path/to/your/dataset.csv
LOG_LEVEL=INFO
```

### Docker Deployment

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY skillpulse/ .
RUN pip install -r requirements.txt
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### Streamlit Community Cloud

1. Push the repository to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub repo; set `skillpulse/app.py` as the main file
4. Add secrets in the Streamlit Cloud dashboard (equivalent to `.env` values)

---

## 10. Testing, Limitations and Future Enhancements

### 10.1 Test Suite

**Runner:** pytest | **Total:** 169 tests, all passing (v1.0)

```bash
# Run all tests
pytest tests/ -v

# Run with coverage report
pip install pytest-cov
pytest tests/ --cov=src --cov-report=term-missing
```

**Test coverage by module:**

| Test File | Tests | What Is Tested |
|-----------|-------|----------------|
| `test_data_cleaning.py` | 19 | normalize_text, normalize_job_title, normalize_location, normalize_company, validate_salary, parse_date, clean_dataset (duplication, missing titles, date standardization, salary fix) |
| `test_skill_extraction.py` | 22 | normalize_skill, extract_skills_from_text, extract_skills_from_csv_field, extract_skills_from_job, compute_skill_demand, compute_monthly_skill_trends, compute_skill_cooccurrence, identify_emerging_skills |
| `test_analytics.py` | 35 | apply_filters (8 dimensions), compute_kpis, top_skills_chart_data, monthly_job_trends, industry_distribution, location_distribution, salary_by_role/location/experience, compare_roles, role_skill_heatmap_data, get_filter_options |
| `test_database.py` | 11 | init_db, get_connection, execute_query, execute_write, get_or_create_company, get_or_create_skill, bulk_upsert_jobs, upsert_job_skills, log_ingestion_run |
| `test_recommendation.py` | 9 | recommend_jobs with various user skill sets, pre-filtering, empty df, TF-IDF + skill match scoring |
| `test_skill_gap.py` | 10 | analyze_skill_gap with/without filters, priority categorization, empty df, missing columns |
| `test_skill_extraction.py` | 22 | (see above) |
| `test_ingest.py` | 11 | validate_file, load_raw_dataframe, auto_map_columns, ingest_dataframe, get_jobs_dataframe |
| `test_misc.py` | 5 | Edge cases: empty DataFrames, None inputs, malformed dates, invalid salary strings |

**Shared test fixture (`conftest.py`):**
- `sample_df` — 3-row DataFrame with TEST-001 (Data Scientist), TEST-002 (Cloud Engineer), TEST-003 (Data Analyst)
- `db_path` — Temporary SQLite database path (auto-cleaned after each test)

### 10.2 Known Limitations

| Area | Limitation |
|------|-----------|
| **Forecasting** | Requires ≥6 months of historical data and ≥50 total records per skill; Linear Regression assumes linearity — does not capture seasonal or non-linear demand patterns |
| **Resume Parsing** | PDF text extraction accuracy depends on the PDF encoding (scanned/image PDFs not supported); two-column layouts may be concatenated incorrectly |
| **Skill Dictionary** | Covers 103 skills; niche, new or domain-specific skills absent from `config/skills.json` will not be detected |
| **Salary Data** | Analysis only covers jobs with disclosed salary_min/salary_max; many postings have no salary data |
| **IBM watsonx.ai** | Requires valid API credentials; `ibm-watsonx-ai` package is not in `requirements.txt` and must be installed separately |
| **Demo Dataset** | 2,000 synthetic records — patterns do not reflect real Indian job market conditions; for demonstration only |
| **No Real-Time Data** | No job scraping; dataset must be manually uploaded via Dataset Management page |
| **Concurrency** | SQLite WAL mode handles read concurrency; no connection pooling — not suitable for multi-user production deployment |
| **Recommendation Scope** | TF-IDF is a bag-of-words model; does not capture semantic similarity between skill synonyms not in the alias list |
| **Career Roadmap** | Covers 10 pre-defined career paths; roles outside these paths receive a generic skill-list roadmap |

### 10.3 Future Enhancements

| Priority | Enhancement |
|----------|-------------|
| High | Real-time job scraping from LinkedIn, Naukri or Indeed APIs to eliminate manual upload requirement |
| High | Transformer-based NLP (BERT, spaCy) for more accurate skill extraction from job descriptions |
| High | Replace SQLite with PostgreSQL for concurrent multi-user production deployment |
| Medium | Collaborative filtering for personalized job recommendations based on user interaction history |
| Medium | LLM-powered resume rewriting suggestions (beyond the current checklist approach) |
| Medium | Integration with LinkedIn/GitHub profiles for automatic skill portfolio extraction |
| Medium | Multi-dataset comparison (e.g., 2024 vs. 2025 data) with time-delta analytics |
| Low | Mobile-responsive Progressive Web App (PWA) build |
| Low | Multi-language support for non-English job postings |
| Low | Role-specific interview question generator based on skill gaps |
| Low | Advanced forecasting models (ARIMA, Prophet) for more accurate time-series predictions |
| Low | User accounts and saved preferences (currently stateless per session) |

---

## Appendix: Module Dependency Map

```
app.py
  └── src/database.py      (init_db)
  └── src/ingest.py        (get_jobs_dataframe)
       └── src/data_cleaning.py
       └── src/skill_extraction.py
       └── src/database.py

pages/02–11, 13–14 (via exec())
  └── src/analytics.py
       └── (no src deps — pure pandas/numpy)
  └── src/skill_extraction.py
  └── src/recommendation.py
       └── scikit-learn
  └── src/resume_analyzer.py
       └── src/skill_extraction.py
       └── scikit-learn
       └── pymupdf / pypdf / python-docx
  └── src/skill_gap.py
  └── src/career_roadmap.py
       └── config/learning_resources.json
  └── src/forecasting.py
       └── scikit-learn
  └── src/ai_assistant.py
       └── src/analytics.py
       └── src/skill_extraction.py
       └── src/career_roadmap.py
       └── ibm-watsonx-ai (optional)
  └── src/report_generator.py
       └── src/analytics.py
       └── src/skill_extraction.py
       └── src/data_cleaning.py
       └── reportlab / xlsxwriter
  └── src/automation.py
       └── src/ingest.py
       └── src/database.py

config/skills.json         ← loaded by src/skill_extraction.py at import time
config/learning_resources.json ← loaded by src/career_roadmap.py at import time
```

---

*SkillPulse v1.0 | CSE Academic Project*
*All analyses are based on the uploaded dataset. Not intended for professional hiring decisions.*
*Documentation generated from source code inspection — all implementation details are grounded in actual code.*
