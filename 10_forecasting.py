"""Page 10 – Future Demand Forecast"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

st.markdown("## 📈 Future Skill Demand Forecast")
st.caption("ML-based forecasting of future skill demand using linear regression with validation metrics.")

df = st.session_state.get("df", pd.DataFrame())
if df.empty:
    st.warning("No dataset loaded. Go to **Dataset Management** to upload data.")
    st.stop()

from src.forecasting import (
    forecast_skill_demand, forecast_overall_demand,
    prepare_time_series, evaluate_data_sufficiency
)
from src.analytics import top_skills_chart_data

# ── Overall Demand Forecast ───────────────────────────────
st.markdown("### 📊 Overall Job Posting Forecast")
periods_overall = st.slider("Forecast horizon (months)", 1, 6, 3, key="fc_overall_periods")

with st.spinner("Computing overall forecast..."):
    overall = forecast_overall_demand(df, periods=periods_overall)

if not overall.get("success"):
    st.warning(f"Cannot forecast overall demand: {overall.get('reason')}")
else:
    hist = overall["historical"]
    fc_vals = overall["forecast"]
    fc_months = overall["future_months"]
    naive_fc = overall.get("naive_forecast", [])

    # Build combined chart
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=hist["month_str"].tolist(),
        y=hist["count"].tolist(),
        name="Historical",
        line=dict(color="#3b82d4", width=2),
        mode="lines+markers"
    ))
    fig.add_trace(go.Scatter(
        x=fc_months,
        y=fc_vals,
        name="Forecast (Linear Regression)",
        line=dict(color="#22c55e", width=2, dash="dash"),
        mode="lines+markers"
    ))
    if naive_fc:
        fig.add_trace(go.Scatter(
            x=fc_months,
            y=naive_fc,
            name="Naive Baseline",
            line=dict(color="#94a3b8", width=1, dash="dot"),
            mode="lines+markers"
        ))
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font_color="#f0f4f8", height=380, margin=dict(l=0, r=0, t=20, b=0),
        legend=dict(bgcolor="rgba(0,0,0,0)")
    )
    st.plotly_chart(fig, use_container_width=True)

    c1, c2, c3 = st.columns(3)
    with c1:
        mae = overall.get("mae")
        st.metric("MAE", f"{mae:.2f}" if mae else "N/A", help="Mean Absolute Error on test set")
    with c2:
        rmse = overall.get("rmse")
        st.metric("RMSE", f"{rmse:.2f}" if rmse else "N/A", help="Root Mean Square Error on test set")
    with c3:
        trend = overall.get("trend", "N/A")
        st.metric("Trend", trend.capitalize())

    st.caption(f"📊 {overall.get('data_note', '')}")
    st.caption(overall.get("disclaimer", ""))

# ── Individual Skill Forecast ─────────────────────────────
st.markdown("---")
st.markdown("### 🔥 Skill-Specific Demand Forecast")

top_skills = top_skills_chart_data(df, n=30)
skill_options = top_skills["skill"].tolist() if not top_skills.empty else []

col1, col2 = st.columns(2)
with col1:
    sel_skill = st.selectbox("Select Skill to Forecast", skill_options, key="fc_skill")
with col2:
    fc_periods = st.slider("Forecast months", 1, 6, 3, key="fc_skill_periods")

if st.button("📈 Forecast Skill Demand", type="primary") and sel_skill:
    with st.spinner(f"Forecasting demand for {sel_skill}..."):
        result = forecast_skill_demand(df, sel_skill, periods=fc_periods)

    if not result.get("success"):
        st.warning(f"Cannot forecast for **{sel_skill}**: {result.get('reason')}")
        st.info("Try a more popular skill or upload a larger dataset with longer time history.")
    else:
        hist_s = result["historical"]
        fc_s = result["forecast"]
        fc_m_s = result["future_months"]
        naive_s = result.get("naive_forecast", [])

        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(
            x=hist_s["month_str"].tolist(), y=hist_s["count"].tolist(),
            name="Historical", line=dict(color="#3b82d4", width=2), mode="lines+markers"
        ))
        fig2.add_trace(go.Scatter(
            x=fc_m_s, y=fc_s,
            name="Forecast", line=dict(color="#22c55e", width=2, dash="dash"), mode="lines+markers"
        ))
        if naive_s:
            fig2.add_trace(go.Scatter(
                x=fc_m_s, y=naive_s,
                name="Naive Baseline", line=dict(color="#94a3b8", width=1, dash="dot"), mode="lines+markers"
            ))
        fig2.update_layout(
            title=f"Demand Forecast: {sel_skill}",
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            font_color="#f0f4f8", height=380, margin=dict(l=0, r=0, t=40, b=0),
            legend=dict(bgcolor="rgba(0,0,0,0)")
        )
        st.plotly_chart(fig2, use_container_width=True)

        c1, c2, c3, c4 = st.columns(4)
        mae_s = result.get("mae")
        rmse_s = result.get("rmse")
        with c1: st.metric("MAE", f"{mae_s:.2f}" if mae_s else "N/A")
        with c2: st.metric("RMSE", f"{rmse_s:.2f}" if rmse_s else "N/A")
        with c3: st.metric("Trend", result.get("trend", "N/A").capitalize())
        with c4: st.metric("Slope", f"{result.get('slope', 0):+.3f}")

        st.caption(f"📊 {result.get('data_note', '')}")

# ── Limitations ───────────────────────────────────────────
with st.expander("⚠️ Model Limitations & Methodology"):
    st.markdown("""
    **Methodology:**
    - Monthly job posting counts are aggregated from the dataset's posted_date field
    - Chronological train-test split (80% train, 20% test)
    - Linear regression model is fitted on historical monthly counts
    - Naive baseline: last observed value repeated
    - Evaluation: MAE (Mean Absolute Error) and RMSE (Root Mean Squared Error) on test set

    **Limitations:**
    - Only 3–6 month forecasts are shown when supported by adequate data
    - Requires at least 6 months of historical data and 50+ job records
    - Linear regression assumes a constant trend – real markets are non-linear
    - Demo datasets with synthetic dates may show non-realistic trends
    - External factors (layoffs, new technologies, economic conditions) are not modeled
    - These forecasts should NOT be used for investment or hiring decisions
    """)
