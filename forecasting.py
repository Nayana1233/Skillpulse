"""
forecasting.py – Future skill demand prediction using ML models.
"""
import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

MIN_DATA_POINTS = 6  # Minimum months of data required for forecasting
MIN_JOB_COUNT = 50   # Minimum total jobs


def prepare_time_series(df: pd.DataFrame, skill: str = None) -> pd.DataFrame:
    """
    Aggregate monthly job/skill counts for time series forecasting.
    If skill is provided, counts jobs requiring that skill.
    Otherwise, counts all job postings.
    """
    if df.empty or "posted_date" not in df.columns:
        return pd.DataFrame()

    work_df = df.copy()
    work_df["posted_date"] = pd.to_datetime(work_df["posted_date"], errors="coerce")
    work_df = work_df.dropna(subset=["posted_date"])

    if skill:
        # Filter jobs that require this skill
        skill_lower = skill.lower()
        mask = work_df["required_skills"].fillna("").str.lower().str.contains(skill_lower, regex=False)
        work_df = work_df[mask]

    if work_df.empty:
        return pd.DataFrame()

    work_df["month"] = work_df["posted_date"].dt.to_period("M")
    monthly = work_df.groupby("month").size().reset_index(name="count")
    monthly["month_str"] = monthly["month"].astype(str)
    monthly["month_num"] = range(len(monthly))
    return monthly.sort_values("month")


def evaluate_data_sufficiency(monthly_df: pd.DataFrame) -> dict:
    """Check if data is sufficient for forecasting."""
    if monthly_df.empty:
        return {"sufficient": False, "reason": "No data available."}
    n_months = len(monthly_df)
    total = monthly_df["count"].sum()
    if n_months < MIN_DATA_POINTS:
        return {
            "sufficient": False,
            "reason": f"Only {n_months} months of data. Need at least {MIN_DATA_POINTS} months."
        }
    if total < MIN_JOB_COUNT:
        return {
            "sufficient": False,
            "reason": f"Only {total} total records. Need at least {MIN_JOB_COUNT} for reliable forecasting."
        }
    return {"sufficient": True, "reason": f"{n_months} months, {total} records – sufficient for basic forecasting."}


def naive_forecast(monthly_df: pd.DataFrame, periods: int = 3) -> np.ndarray:
    """Naive baseline: last observed value repeated."""
    last = monthly_df["count"].iloc[-1]
    return np.array([last] * periods)


def linear_regression_forecast(monthly_df: pd.DataFrame, periods: int = 3) -> dict:
    """
    Fit linear regression on historical data and forecast future months.
    Returns forecast values, MAE, RMSE and model info.
    """
    from sklearn.linear_model import LinearRegression
    from sklearn.metrics import mean_absolute_error, mean_squared_error

    df = monthly_df.copy().reset_index(drop=True)
    n = len(df)

    if n < MIN_DATA_POINTS:
        return {"success": False, "reason": f"Need {MIN_DATA_POINTS}+ months, have {n}."}

    X = df["month_num"].values.reshape(-1, 1)
    y = df["count"].values.astype(float)

    # Chronological split: 80% train, 20% test
    split = max(int(n * 0.8), n - 3)
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]

    model = LinearRegression()
    model.fit(X_train, y_train)

    # Evaluate
    if len(X_test) > 0:
        y_pred_test = model.predict(X_test)
        mae = round(mean_absolute_error(y_test, y_pred_test), 2)
        rmse = round(np.sqrt(mean_squared_error(y_test, y_pred_test)), 2)
    else:
        mae, rmse = None, None

    # Forecast future periods
    last_month_num = df["month_num"].max()
    future_X = np.array(range(last_month_num + 1, last_month_num + 1 + periods)).reshape(-1, 1)
    forecast = model.predict(future_X)
    forecast = np.maximum(forecast, 0).round(1)

    # Generate future month labels
    last_period = monthly_df["month"].iloc[-1]
    future_months = []
    current = last_period
    for _ in range(periods):
        current = current + 1
        future_months.append(str(current))

    return {
        "success": True,
        "mae": mae,
        "rmse": rmse,
        "forecast": forecast.tolist(),
        "future_months": future_months,
        "slope": round(float(model.coef_[0]), 4),
        "trend": "increasing" if model.coef_[0] > 0 else "decreasing",
        "model": "Linear Regression",
        "train_size": split,
        "test_size": len(X_test),
        "naive_forecast": naive_forecast(monthly_df, periods).tolist()
    }


def forecast_skill_demand(df: pd.DataFrame, skill: str, periods: int = 3) -> dict:
    """Full forecasting pipeline for a specific skill."""
    monthly = prepare_time_series(df, skill=skill)
    sufficiency = evaluate_data_sufficiency(monthly)

    if not sufficiency["sufficient"]:
        return {
            "success": False,
            "skill": skill,
            "reason": sufficiency["reason"],
            "historical": pd.DataFrame()
        }

    result = linear_regression_forecast(monthly, periods)
    result["skill"] = skill
    result["historical"] = monthly
    result["data_note"] = f"Based on {len(monthly)} months of data ({monthly['count'].sum()} job postings)"
    result["disclaimer"] = (
        "These forecasts are estimates based on linear trend analysis of historical posting data. "
        "Actual future demand may differ significantly based on market conditions."
    )
    return result


def forecast_overall_demand(df: pd.DataFrame, periods: int = 6) -> dict:
    """Forecast overall job posting volume."""
    monthly = prepare_time_series(df)
    sufficiency = evaluate_data_sufficiency(monthly)

    if not sufficiency["sufficient"]:
        return {
            "success": False,
            "reason": sufficiency["reason"],
            "historical": pd.DataFrame()
        }

    result = linear_regression_forecast(monthly, periods)
    result["historical"] = monthly
    result["type"] = "overall"
    return result
