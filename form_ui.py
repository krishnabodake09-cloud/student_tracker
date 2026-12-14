import os
from datetime import date
import pandas as pd
import streamlit as st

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


def render_form(csv_path: str, student_id: str) -> None:
    """Renders header and 5-topic entry form for the active student_id."""
    st.markdown("## Student Study, Health & Mood Tracker")
    st.caption(f"Viewing records for **{student_id or 'New Student'}**")

    with st.expander("Log Today's Entry (5 Topics)", expanded=False):
        with st.form("student_entry_form", clear_on_submit=True):
            col1, col2, col3 = st.columns(3)

            with col1:
                entry_date = st.date_input("Date", value=date.today())
                study_hours = st.number_input(
                    "1. Study Hours", min_value=0.0, max_value=16.0, value=3.0, step=0.5
                )

            with col2:
                subject = st.selectbox(
                    "2. Exam Subject (if any)",
                    ["None", "Mathematics", "Physics", "Computer Science", "English"],
                )
                marks = st.number_input(
                    "Marks Obtained", min_value=0.0, max_value=500.0, value=0.0
                )
                max_marks = st.number_input(
                    "Maximum Marks", min_value=0.0, max_value=500.0, value=0.0
                )

            with col3:
                weight_input = st.number_input(
                    "3. Weight in kg (0 if not weighed)",
                    min_value=0.0,
                    max_value=250.0,
                    value=0.0,
                    step=0.1,
                )
                sleep_hours = st.slider("4. Sleep Hours", 0.0, 14.0, 7.0, 0.5)
                mood_score = st.slider("5. Mood Score (1 = Low, 10 = Great)", 1, 10, 7)

            submitted = st.form_submit_button("Save Entry", use_container_width=True)

            if submitted:
                clean_id = (student_id or "").strip().upper()
                if not clean_id:
                    st.error("Enter a valid Student ID in the sidebar before saving.")
                    return

                has_exam = subject != "None" and max_marks > 0
                new_row = pd.DataFrame(
                    [
                        {
                            "date": entry_date.isoformat(),
                            "student_id": clean_id,
                            "study_hours": float(study_hours),
                            "subject": str(subject).replace(",", " "),
                            "marks": float(marks) if has_exam else None,
                            "max_marks": float(max_marks) if has_exam else None,
                            "weight_kg": float(weight_input) if weight_input > 0 else None,
                            "sleep_hours": float(sleep_hours),
                            "mood_score": int(mood_score),
                        }
                    ],
                    columns=COLUMNS,
                )

                file_exists = os.path.exists(csv_path) and os.path.getsize(csv_path) > 0
                prefix = ""
                if file_exists:
                    with open(csv_path, "rb") as f:
                        f.seek(-1, os.SEEK_END)
                        if f.read(1) != b"\n":
                            prefix = "\n"

                with open(csv_path, "a", encoding="utf-8", newline="") as f:
                    if prefix:
                        f.write(prefix)
                    new_row.to_csv(
                        f,
                        mode="a",
                        header=not file_exists,
                        index=False,
                        lineterminator="\n",
                    )

                st.success(f"Saved entry for {clean_id} on {entry_date.isoformat()}.")
                st.rerun()