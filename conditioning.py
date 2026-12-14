import numpy as np
import pandas as pd


def condition_data(df: pd.DataFrame, student_id: str) -> pd.DataFrame:
    """Filters by student_id and computes conditioned metrics for plotting."""
    if df is None or df.empty or not student_id:
        return pd.DataFrame()

    target_id = str(student_id).strip().upper()
    user_df = df[df["student_id"].astype(str).str.strip().str.upper() == target_id].copy()
    if user_df.empty:
        return pd.DataFrame()

    user_df["date"] = pd.to_datetime(user_df["date"], errors="coerce")
    user_df = user_df.dropna(subset=["date"]).sort_values("date").reset_index(drop=True)
    if user_df.empty:
        return pd.DataFrame()

    num_cols = ["study_hours", "marks", "max_marks", "weight_kg", "sleep_hours", "mood_score"]
    for col in num_cols:
        if col in user_df.columns:
            user_df[col] = pd.to_numeric(user_df[col], errors="coerce")

    # Forward-fill and backfill missed weigh-in days
    user_df["weight_kg"] = user_df["weight_kg"].ffill().bfill()

    # Net weight change relative to baseline
    if user_df["weight_kg"].notna().any():
        baseline_weight = user_df["weight_kg"].dropna().iloc[0]
        user_df["weight_change"] = (user_df["weight_kg"] - baseline_weight).round(2)
    else:
        user_df["weight_change"] = 0.0

    # 7-day rolling study average
    user_df["study_avg"] = user_df["study_hours"].rolling(7, min_periods=1).mean().round(2)

    # Normalized exam score (0-100%), avoiding division by zero
    valid_exam = user_df["marks"].notna() & user_df["max_marks"].notna() & (user_df["max_marks"] > 0)
    user_df["exam_pct"] = np.where(
        valid_exam,
        ((user_df["marks"] / user_df["max_marks"]) * 100).round(1),
        np.nan,
    )

    return user_df