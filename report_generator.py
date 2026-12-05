"""
report_generator.py – Generate and export reports in CSV, Excel and PDF formats.
"""
import io
import os
import logging
import pandas as pd
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

REPORTS_DIR = Path(__file__).parent.parent / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def _safe_filename(name: str) -> str:
    return "".join(c if c.isalnum() or c in "-_" else "_" for c in name)


def generate_csv(df: pd.DataFrame, report_name: str) -> bytes:
    """Return CSV bytes."""
    return df.to_csv(index=False).encode("utf-8")


def generate_excel(dataframes: dict, report_name: str) -> bytes:
    """
    Generate multi-sheet Excel workbook.
    dataframes: {sheet_name: DataFrame}
    Returns bytes.
    """
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        for sheet_name, df in dataframes.items():
            safe_name = sheet_name[:31]
            df.to_excel(writer, sheet_name=safe_name, index=False)
            # Auto-fit columns
            worksheet = writer.sheets[safe_name]
            for i, col in enumerate(df.columns):
                max_len = max(len(str(col)), df[col].astype(str).str.len().max() if not df.empty else 10)
                worksheet.set_column(i, i, min(max_len + 2, 50))
    return output.getvalue()


def generate_pdf_report(content: dict, report_title: str) -> bytes:
    """
    Generate a simple PDF report using reportlab.
    content: {'sections': [{'title': str, 'text': str, 'table': DataFrame}]}
    """
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.lib import colors
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
        )

        output = io.BytesIO()
        doc = SimpleDocTemplate(output, pagesize=A4,
                                leftMargin=2*cm, rightMargin=2*cm,
                                topMargin=2*cm, bottomMargin=2*cm)
        styles = getSampleStyleSheet()
        story = []

        # Title
        title_style = ParagraphStyle("Title", parent=styles["Title"],
                                     fontSize=18, spaceAfter=12,
                                     textColor=colors.HexColor("#0d2137"))
        story.append(Paragraph(report_title, title_style))
        story.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles["Normal"]))
        story.append(Spacer(1, 0.4*cm))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#3b82d4")))
        story.append(Spacer(1, 0.4*cm))

        heading_style = ParagraphStyle("H2", parent=styles["Heading2"],
                                       fontSize=13, textColor=colors.HexColor("#1e3a5f"))

        for section in content.get("sections", []):
            if section.get("title"):
                story.append(Paragraph(section["title"], heading_style))
                story.append(Spacer(1, 0.2*cm))

            if section.get("text"):
                for line in str(section["text"]).split("\n"):
                    if line.strip():
                        story.append(Paragraph(line.strip(), styles["Normal"]))
                story.append(Spacer(1, 0.3*cm))

            if section.get("table") is not None:
                df = section["table"]
                if not df.empty:
                    table_data = [list(df.columns)] + df.head(30).astype(str).values.tolist()
                    t = Table(table_data, repeatRows=1)
                    t.setStyle(TableStyle([
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a5f")),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                        ("FONTSIZE", (0, 0), (-1, 0), 9),
                        ("FONTSIZE", (0, 1), (-1, -1), 8),
                        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f7f8fa")]),
                        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e5e7eb")),
                        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                        ("LEFTPADDING", (0, 0), (-1, -1), 4),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                    ]))
                    story.append(t)
                    story.append(Spacer(1, 0.3*cm))

        # Footer
        story.append(Spacer(1, 0.5*cm))
        story.append(HRFlowable(width="100%", thickness=0.5, color=colors.grey))
        story.append(Paragraph("SkillPulse – AI-Powered Job Market Intelligence | Academic Project",
                                styles["Normal"]))

        doc.build(story)
        return output.getvalue()

    except ImportError:
        logger.warning("reportlab not installed. Returning CSV fallback.")
        return b"PDF generation requires reportlab. Install with: pip install reportlab"
    except Exception as e:
        logger.error("PDF generation error: %s", e)
        return f"PDF generation error: {e}".encode()


# ─── Report Builders ─────────────────────────────────────────────────────────

def build_job_market_report(df: pd.DataFrame, filters: dict = None) -> dict:
    """Build job market intelligence report content."""
    from src.analytics import compute_kpis, top_skills_chart_data, industry_distribution, location_distribution
    kpis = compute_kpis(df)
    top_skills = top_skills_chart_data(df, n=20)
    industries = industry_distribution(df)
    locations = location_distribution(df)

    return {
        "sections": [
            {
                "title": "Executive Summary",
                "text": (
                    f"Total Job Postings: {kpis['total_jobs']}\n"
                    f"Total Companies: {kpis['total_companies']}\n"
                    f"Unique Roles: {kpis['unique_roles']}\n"
                    f"Most Demanded Skill: {kpis['top_skill']}\n"
                    f"Top Location: {kpis['top_location']}\n"
                    f"Dataset Last Updated: {kpis['last_updated']}\n"
                    f"Filters Applied: {filters or 'None'}"
                )
            },
            {"title": "Top In-Demand Skills", "table": top_skills},
            {"title": "Industry Distribution", "table": industries},
            {"title": "Location Distribution", "table": locations.head(15)},
        ]
    }


def build_skill_demand_report(df: pd.DataFrame) -> dict:
    from src.skill_extraction import compute_skill_demand
    demand = compute_skill_demand(df)
    return {
        "sections": [
            {"title": "Skill Demand Analysis",
             "text": f"Analysis based on {len(df)} job postings."},
            {"title": "Skill Demand Table", "table": demand.head(50)}
        ]
    }


def build_salary_report(df: pd.DataFrame) -> dict:
    from src.analytics import salary_by_role, salary_by_location, salary_by_experience
    return {
        "sections": [
            {"title": "Salary by Role", "table": salary_by_role(df).head(20)},
            {"title": "Salary by Location", "table": salary_by_location(df).head(20)},
            {"title": "Salary by Experience", "table": salary_by_experience(df)}
        ]
    }


def build_data_quality_report(original_df: pd.DataFrame, cleaned_df: pd.DataFrame) -> dict:
    from src.data_cleaning import generate_quality_report
    quality = generate_quality_report(original_df, cleaned_df)
    before = pd.DataFrame([{"metric": k, "before": v}
                            for k, v in quality.get("before", {}).items() if isinstance(v, (int, float))])
    after = pd.DataFrame([{"metric": k, "after": v}
                           for k, v in quality.get("after", {}).items() if isinstance(v, (int, float))])
    return {
        "sections": [
            {"title": "Data Quality Report",
             "text": f"Before cleaning: {quality['before']['total_rows']} rows\nAfter cleaning: {quality['after']['total_rows']} rows"},
            {"title": "Before Cleaning Stats", "table": before},
            {"title": "After Cleaning Stats", "table": after}
        ]
    }
