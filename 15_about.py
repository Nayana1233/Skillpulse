"""Page 15 – About Project"""
import streamlit as st

st.markdown("## ℹ️ About SkillPulse")

st.markdown("""
<div style='background:rgba(30,58,95,0.4);border:1px solid rgba(59,130,212,0.2);border-radius:12px;padding:1.5rem;margin-bottom:1.5rem;'>
    <h3 style='color:#3b82d4;margin:0 0 0.5rem;'>🎯 SkillPulse – AI-Powered Job Market Intelligence</h3>
    <p style='color:#cbd5e1;margin:0;'>
        An innovative CSE academic project designed to help students, freshers, job seekers and 
        educational institutions understand job market trends, industry requirements, emerging technologies 
        and skill gaps through data-driven analysis and AI-powered recommendations.
    </p>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(["📋 Project Overview", "🏗️ Architecture", "🗄️ Database Schema", "🚀 Deployment"])

with tab1:
    st.markdown("""
    ### 🎯 Objectives
    - Analyze job market data and identify in-demand skills
    - Discover emerging technologies and job roles
    - Analyze company hiring patterns and salary trends
    - Identify individual skill gaps
    - Recommend personalized career paths
    - Generate AI-powered learning roadmaps
    - Automate data cleaning, processing and reporting

    ### ✨ Features
    | Module | Description |
    |--------|-------------|
    | 📊 Market Overview | Interactive KPI dashboard with charts and global filters |
    | 🔥 Skill Demand Analytics | NLP-based skill extraction and trend analysis |
    | 🔍 Job Explorer | Filter, search and paginate job postings |
    | 💰 Salary Intelligence | Role/location/experience salary comparisons |
    | 📄 Resume Analyzer | PDF/DOCX resume parsing and job matching |
    | 🎯 Skill Gap Analyzer | Personalized gap analysis against job market |
    | 🗺️ AI Career Roadmap | 10 curated career path roadmaps |
    | 💼 Job Recommendations | TF-IDF + cosine similarity engine |
    | 📈 Future Forecast | ML-based demand prediction with validation |
    | ⚖️ Role Comparison | Multi-role comparative analytics |
    | 🤖 AI Assistant | Rule-based + optional IBM watsonx.ai chat |
    | 📂 Dataset Management | Upload, ingest, validate and refresh data |
    | 📥 Reports | CSV, Excel and PDF export |

    ### 🛠️ Technology Stack
    - **Frontend:** Python + Streamlit + Custom CSS
    - **Backend:** Modular Python services
    - **Database:** SQLite with parameterized SQL
    - **Data Processing:** Pandas, NumPy
    - **Visualization:** Plotly
    - **Machine Learning:** Scikit-learn (TF-IDF, Cosine Similarity, Linear Regression)
    - **NLP:** Dictionary-based phrase extraction with skill normalization
    - **Resume Processing:** PyMuPDF (PDF), python-docx (DOCX)
    - **Reports:** ReportLab (PDF), XlsxWriter (Excel)
    - **AI Integration:** Optional IBM watsonx.ai
    - **Testing:** Pytest
    """)

with tab2:
    st.markdown("""
    ### 🏗️ System Architecture

    ```
    ┌─────────────────────────────────────────────────────────┐
    │                    Streamlit Frontend                    │
    │  (15 pages: Home, Dashboard, Skill Analytics, ...)      │
    └────────────────────┬────────────────────────────────────┘
                         │
    ┌────────────────────▼────────────────────────────────────┐
    │                   Python Backend Services                │
    │  ┌─────────┐ ┌──────────┐ ┌──────────┐ ┌───────────┐  │
    │  │ ingest  │ │analytics │ │skill_ext │ │ resume    │  │
    │  └─────────┘ └──────────┘ └──────────┘ │ analyzer  │  │
    │  ┌─────────┐ ┌──────────┐ ┌──────────┐ └───────────┘  │
    │  │ skill   │ │recommend │ │forecast  │ ┌───────────┐  │
    │  │  gap    │ │  engine  │ │  engine  │ │ career    │  │
    │  └─────────┘ └──────────┘ └──────────┘ │ roadmap   │  │
    │  ┌─────────┐ ┌──────────┐ ┌──────────┐ └───────────┘  │
    │  │  ai     │ │ report   │ │automation│                 │
    │  │assistant│ │generator │ │          │                 │
    │  └─────────┘ └──────────┘ └──────────┘                 │
    └────────────────────┬────────────────────────────────────┘
                         │
    ┌────────────────────▼────────────────────────────────────┐
    │                   SQLite Database                        │
    │  jobs | companies | skills | job_skills                  │
    │  career_roles | role_skills | ingestion_runs            │
    │  learning_resources                                      │
    └─────────────────────────────────────────────────────────┘
    ```

    ### 📂 Folder Structure
    ```
    skillpulse/
    ├── app.py                    # Main Streamlit entry point
    ├── pages/                    # 15 frontend pages
    │   ├── 01_home.py
    │   ├── 02_market_overview.py
    │   ├── ...
    │   └── 15_about.py
    ├── src/                      # Backend modules
    │   ├── database.py           # SQLite operations
    │   ├── ingest.py             # Data ingestion pipeline
    │   ├── data_cleaning.py      # Cleaning & normalization
    │   ├── skill_extraction.py   # NLP skill extraction
    │   ├── analytics.py          # KPIs, charts, filters
    │   ├── resume_analyzer.py    # Resume processing
    │   ├── skill_gap.py          # Gap analysis
    │   ├── recommendation.py     # Job recommendations
    │   ├── career_roadmap.py     # Roadmap generation
    │   ├── forecasting.py        # ML demand prediction
    │   ├── ai_assistant.py       # Conversational AI
    │   ├── report_generator.py   # Export engine
    │   └── automation.py        # Automated workflows
    ├── config/
    │   ├── skills.json           # Skill catalog & aliases
    │   └── learning_resources.json  # Career path data
    ├── assets/styles.css         # Custom CSS theme
    ├── data/                     # Data directories
    ├── tests/                    # Pytest test suite
    └── requirements.txt
    ```
    """)

with tab3:
    st.markdown("""
    ### 🗄️ Database Schema

    **jobs** – Core job postings table
    | Column | Type | Description |
    |--------|------|-------------|
    | job_id | TEXT PK | Unique job identifier |
    | job_title | TEXT | Original job title |
    | job_title_norm | TEXT | Normalized title |
    | company_id | INT FK | Reference to companies |
    | location, location_norm | TEXT | City/location |
    | industry | TEXT | Industry sector |
    | job_description | TEXT | Full description |
    | experience_level | TEXT | Entry/Mid/Senior |
    | salary_min/max/avg | REAL | Salary range |
    | currency, salary_period | TEXT | INR, annual etc. |
    | employment_type | TEXT | Full-time/Contract |
    | work_mode | TEXT | Remote/Onsite/Hybrid |
    | posted_date | TEXT | ISO date string |
    | is_valid | INT | 1=valid, 0=flagged |

    **companies** – Normalized company names
    
    **skills** – Canonical skill names with categories
    
    **job_skills** – Many-to-many job ↔ skill associations
    
    **ingestion_runs** – Audit log of all data imports
    
    **career_roles, role_skills, learning_resources** – Career path support data

    All queries use parameterized SQL. Foreign key constraints enforced. WAL journal mode enabled.
    """)

with tab4:
    st.markdown("""
    ### 🚀 Installation & Deployment

    #### Local Development
    ```bash
    # 1. Clone the repository
    git clone <repo-url>
    cd SkillPulse/skillpulse

    # 2. Create virtual environment
    python -m venv venv
    # Windows:
    venv\\Scripts\\activate
    # Linux/Mac:
    source venv/bin/activate

    # 3. Install dependencies
    pip install -r requirements.txt

    # 4. Configure environment (optional)
    cp .env.example .env
    # Edit .env with your credentials

    # 5. Run the application
    streamlit run app.py
    ```

    #### Environment Variables (.env)
    ```
    WATSONX_API_KEY=your_key_here
    WATSONX_PROJECT_ID=your_project_id
    WATSONX_URL=https://us-south.ml.cloud.ibm.com
    ```

    #### Running Tests
    ```bash
    cd skillpulse
    pytest tests/ -v
    ```

    #### Production Deployment
    - **Streamlit Community Cloud:** Push to GitHub, connect at share.streamlit.io
    - **Docker:** Build with provided Dockerfile (see README.md)
    - **Cloud Platforms:** AWS EC2, Azure App Service, GCP Cloud Run

    ### ⚠️ Limitations
    - Forecasting requires 6+ months of data and 50+ records
    - Resume parsing accuracy depends on file formatting
    - Salary analysis limited to postings with disclosed salaries
    - IBM watsonx.ai requires valid credentials (optional)
    - spaCy full NLP not required – dictionary-based extraction used
    
    ### 🔮 Future Enhancements
    - Real-time job scraping from job boards
    - Advanced NLP with transformer-based skill extraction
    - Multi-language support
    - Mobile-responsive UI
    - Collaborative filtering for recommendations
    - Integration with LinkedIn/GitHub profiles
    """)

st.markdown("---")
st.markdown("""
<div style='text-align:center; color:#57606a; font-size:0.85rem;'>
    SkillPulse – AI-Powered Job Market Intelligence<br>
    CSE Academic Project | Built with Python, Streamlit, Scikit-learn & SQLite<br>
    <em>All analyses are based on the uploaded dataset. Not intended for production hiring decisions.</em>
</div>
""", unsafe_allow_html=True)
