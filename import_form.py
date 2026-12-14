import os
import pandas as pd

FORM_CSV = "classmate_responses.csv"
TARGET_CSV = "student_data.csv"

COLUMNS = [
    "date",
    "student_id",
    "study_hours",
    "subject",
    "marks",
    "max_marks",
    "weight_kg",
    "sleep_hours",
    "mood_score",
]

form_df = pd.read_csv(FORM_CSV)

# Map Google Form question columns by position or partial title match
def find_col(keyword: str, fallback_idx: int):
    for col in form_df.columns:
        if keyword.lower() in col.lower():
            return col
    return form_df.columns[fallback_idx]

mapped = pd.DataFrame({
    "date": pd.to_datetime(form_df[find_col("Entry Date", 2)], errors="coerce").dt.strftime("%Y-%m-%d"),
    "student_id": form_df[find_col("Student ID", 1)].astype(str).str.strip().str.upper(),
    "study_hours": pd.to_numeric(form_df[find_col("Study Hours", 3)], errors="coerce"),
    "subject": form_df[find_col("Exam Subject", 4)].fillna("None").astype(str).str.strip(),
    "marks": pd.to_numeric(form_df[find_col("Marks Obtained", 5)], errors="coerce"),
    "max_marks": pd.to_numeric(form_df[find_col("Maximum Marks", 6)], errors="coerce"),
    "weight_kg": pd.to_numeric(form_df[find_col("Weight", 7)], errors="coerce"),
    "sleep_hours": pd.to_numeric(form_df[find_col("Sleep Hours", 8)], errors="coerce"),
    "mood_score": pd.to_numeric(form_df[find_col("Mood Score", 9)], errors="coerce"),
})[COLUMNS]

# Clear marks/max_marks if subject is "None" or max_marks <= 0
no_exam = (mapped["subject"].str.lower() == "none") | (mapped["max_marks"].fillna(0) <= 0)
mapped.loc[no_exam, ["marks", "max_marks"]] = None

# Treat weight <= 0 as unlogged so conditioning.py forward-fills it
mapped.loc[mapped["weight_kg"].fillna(0) <= 0, "weight_kg"] = None

# Drop incomplete rows missing required fields
mapped = mapped.dropna(subset=["date", "student_id", "study_hours", "sleep_hours", "mood_score"])

file_exists = os.path.exists(TARGET_CSV) and os.path.getsize(TARGET_CSV) > 0
mapped.to_csv(TARGET_CSV, mode="a", header=not file_exists, index=False, lineterminator="\n")
print(f"Appended {len(mapped)} classmate rows to {TARGET_CSV}.")