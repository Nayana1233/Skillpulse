# SkillPulse – AI-Powered Job Market Intelligence

> **CSE Academic Project** | Python · Streamlit · SQLite · Scikit-learn · Plotly

SkillPulse is a full-stack, data-driven web application that empowers students, freshers, and job seekers to understand job market trends, discover in-demand skills, identify skill gaps, and generate personalized AI career roadmaps — all from their own uploaded job market data.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Objectives](#2-objectives)
3. [Features](#3-features)
4. [Technology Stack](#4-technology-stack)
5. [System Architecture](#5-system-architecture)
6. [Database Schema](#6-database-schema)
7. [Dataset Details](#7-dataset-details)
8. [Installation](#8-installation)
9. [Running the Application](#9-running-the-application)
10. [Machine Learning Methodology](#10-machine-learning-methodology)
11. [Testing](#11-testing)
12. [Deployment](#12-deployment)
13. [Limitations](#13-limitations)
14. [Future Enhancements](#14-future-enhancements)

---

## 1. Project Overview

SkillPulse provides an interactive platform for job market intelligence. Users can upload job posting datasets (CSV/Excel), explore interactive dashboards, analyze skill demand trends, receive personalized job recommendations, and generate AI-powered career roadmaps — without requiring any external API or paid service.

---

## 2. Objectives

- Analyze job market data and identify the most in-demand technical and soft skills
- Discover emerging technologies and rising job roles
- Analyze company hiring patterns, salary trends, and location distributions
- Identify individual skill gaps against real job market requirements
- Recommend personalized career paths and learning roadmaps
- Automate data cleaning, processing, and reporting
- Provide interactive dashboards with actionable insights

---

## 3. Features

| Module | Description |
|--------|-------------|
| **Home** | Platform overview, quick navigation, live KPI summary |
| **Market Overview** | Full dashboard: KPIs, skill charts, industry/location/salary distributions, heatmaps |
| **Skill Demand Analytics** | NLP extraction, demand frequency, monthly trends, emerging/declining skills, co-occurrence |
| **Job Explorer** | Search, filter, sort, paginate, and view detailed job postings |
| **Salary Intelligence** | Role/location/experience salary comparisons, box plots, distributions |
| **Resume Analyzer** | PDF/DOCX/TXT parsing, skill extraction, job matching, suggestions |
| **Skill Gap Analyzer** | Gap analysis against market data, priority skills, job recommendations |
| **AI Career Roadmap** | Personalized roadmaps for 10 career paths with projects, certs, weekly schedule |
| **Job Recommendations** | TF-IDF + cosine similarity engine with skill match % and explanations |
| **Future Demand Forecast** | Linear regression forecasting with MAE/RMSE validation |
| **Role Comparison** | Multi-role comparison across skills, salaries, experience distribution |
| **AI Market Assistant** | Rule-based conversational assistant (optional IBM watsonx.ai) |
| **Dataset Management** | Upload, ingest, validate, refresh data; ingestion audit log |
| **Reports & Downloads** | CSV, Excel, PDF exports for all report types |
| **About Project** | Architecture, schema, deployment guide |

---

## 4. Technology Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.10+ |
| Frontend | Streamlit 1.32+ with custom CSS |
| Database | SQLite (parameterized SQL, WAL mode) |
| Data Processing | Pandas, NumPy |
| Visualization | Plotly |
| Machine Learning | Scikit-learn (TF-IDF, Cosine Similarity, Linear Regression) |
| NLP | Dictionary-based phrase matching with skill normalization |
| Resume Parsing | PyMuPDF (PDF), python-docx (DOCX) |
| PDF Reports | ReportLab |
| Excel Export | XlsxWriter, openpyxl |
| AI Integration | Optional IBM watsonx.ai (ibm-watsonx-ai) |
| Testing | Pytest |

---

## 5. System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   Streamlit Frontend                     │
│            app.py + 15 pages (pages/)                   │
└──────────────────┬──────────────────────────────────────┘
                   │ Python exec()
┌──────────────────▼──────────────────────────────────────┐
│                 Backend Services (src/)                  │
│  database.py    ingest.py      data_cleaning.py         │
│  skill_extraction.py    analytics.py                    │
│  resume_analyzer.py     skill_gap.py                    │
│  recommendation.py      career_roadmap.py               │
│  forecasting.py         ai_assistant.py                 │
│  report_generator.py    automation.py                   │
└──────────────────┬──────────────────────────────────────┘
                   │ SQLite
┌──────────────────▼──────────────────────────────────────┐
│          SQLite Database (data/skillpulse.db)           │
│  jobs  |  companies  |  skills  |  job_skills           │
│  career_roles  |  role_skills  |  ingestion_runs        │
│  learning_resources                                     │
└─────────────────────────────────────────────────────────┘
```

---

## 6. Database Schema

### `jobs`
| Column | Type | Description |
|--------|------|-------------|
| job_id | TEXT PK | Unique job identifier |
| job_title / job_title_norm | TEXT | Original and normalized title |
| company_id | INT FK | Reference to companies table |
| location / location_norm | TEXT | City and normalized city |
| industry | TEXT | Industry sector |
| job_description | TEXT | Full text description |
| experience_level | TEXT | Entry / Mid / Senior |
| salary_min / max / avg | REAL | Salary range (NULL if unknown) |
| currency / salary_period | TEXT | INR, annual etc. |
| employment_type / work_mode | TEXT | Type and mode |
| posted_date | TEXT | ISO 8601 date string |
| is_valid | INT | 1=valid, 0=flagged |

### Other Tables
- **companies** – Canonical company names
- **skills** – Skill names with technical/soft category
- **job_skills** – Many-to-many job ↔ skill (unique constraint)
- **ingestion_runs** – Full ingestion audit log
- **career_roles / role_skills / learning_resources** – Career path support

---

## 7. Dataset Details

**Supported schema:**

```
job_id, job_title, company_name, location, industry, job_description,
required_skills, experience_level, salary_min, salary_max, currency,
salary_period, employment_type, work_mode, education_requirements,
posted_date, source, job_application_url
```

- Skills separated by `;` or `,`
- Dates in ISO format (`YYYY-MM-DD`) or common variants
- Salaries as numeric values (or blank for unknown)
- Flexible column mapping supports differently-named datasets

**Demo dataset:** `SkillPulse_Updated_Dataset.csv` — 2,000 synthetic job postings across 10 roles, 10 industries, and multiple Indian cities.

---

## 8. Installation

```bash
# 1. Navigate to project directory
cd path/to/SkillPulse/skillpulse

# 2. Create and activate virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. (Optional) Configure IBM watsonx.ai
copy .env.example .env
# Edit .env with your credentials

# 5. Initialize database and load demo data
python init_and_load.py
```

---

## 9. Running the Application

```bash
# From the skillpulse/ directory:
streamlit run app.py
```

The application will open at `http://localhost:8501`

**Manual data refresh:**
```bash
python -c "from src.automation import refresh_data; print(refresh_data())"
```

---

## 10. Machine Learning Methodology

### TF-IDF + Cosine Similarity (Resume & Job Recommendations)
- Job descriptions and required skills are vectorized using TF-IDF (1-gram, 2-gram, max 1000 features)
- User skills / resume text is vectorized in the same space
- Cosine similarity is computed between user vector and all job vectors
- Final score combines TF-IDF similarity (40%) and direct skill match % (60%)

### Skill Gap Analysis
- Required skills are aggregated from filtered job postings
- Demand frequency is computed per skill (% of jobs requiring it)
- Priority: High ≥50%, Medium 25–49%, Low <25%

### Linear Regression Forecasting
- Monthly job posting counts aggregated from posted_date
- Features: sequential month index (0, 1, 2, ...)
- Chronological train/test split (80%/20%)
- Metrics: MAE and RMSE reported on test set
- Naive baseline: last observed value repeated
- Minimum requirements: 6 months of data, 50+ records

### Skill Trend Detection
- Linear regression slope applied to monthly skill counts
- Positive slope = emerging, negative slope = declining

---

## 11. Testing

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_analytics.py -v

# Run with coverage (install pytest-cov first)
pip install pytest-cov
pytest tests/ --cov=src --cov-report=term-missing
```

**Test results:** 169 tests, 169 passed (as of v1.0)

**Test coverage:**
- Data cleaning (19 tests)
- Skill extraction (22 tests)  
- Database operations (11 tests)
- Analytics (35 tests)
- Skill gap analysis (10 tests)
- Job recommendations (9 tests)
- Resume analyzer (6 tests)
- Forecasting (4 tests)
- Career roadmap (5 tests)
- AI assistant (8 tests)
- Report generator (7 tests)
- Automation (3 tests)
- Edge cases (5 tests)
- Ingestion pipeline (11 tests)

---

## 12. Deployment

### Streamlit Community Cloud (Recommended for demos)
1. Push repository to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub repo
4. Set `app.py` as the entry point
5. Add secrets in the Streamlit Cloud dashboard

### Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY skillpulse/ .
RUN pip install -r requirements.txt
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### Environment Variables
```
WATSONX_API_KEY=your_key
WATSONX_PROJECT_ID=your_project
WATSONX_URL=https://us-south.ml.cloud.ibm.com
AUTO_REFRESH_SOURCE=/path/to/dataset.csv
```

---

## 13. Limitations

- **Forecasting** requires ≥6 months of historical data and ≥50 records per skill
- **Resume parsing** accuracy depends on file structure and formatting
- **Salary analysis** only covers postings with disclosed salary fields
- **IBM watsonx.ai** requires valid credentials (fully optional)
- **Demo dataset** is synthetic – trends may not reflect real market conditions
- Skill dictionary covers ~80 skills; niche or new skills may not be recognized
- No real-time job scraping; dataset must be manually uploaded

---

## 14. Future Enhancements

- Real-time job scraping from LinkedIn/Naukri/Indeed APIs
- Advanced NLP with transformer-based skill extraction (BERT/spaCy)
- Collaborative filtering for personalized recommendations
- Multi-language support
- Mobile-responsive Progressive Web App (PWA)
- Integration with LinkedIn/GitHub profiles for automatic skill extraction
- LLM-powered detailed resume rewriting suggestions
- Multi-dataset comparison across time periods
- Role-specific interview question generator

---

## Academic Documentation

For the complete academic project report (Problem Statement, Proposed System, Methodology, Architecture, Implementation, Evaluation, and Expected Outcomes), see the **About Project** page within the application.

---

*SkillPulse v1.0 | CSE Academic Project | Built with Python, Streamlit, Scikit-learn & SQLite*  
*All analyses are based on the uploaded dataset. Not intended for professional hiring decisions.*
