import os
import shutil
import pandas as pd
import streamlit as st

from charts import render_dashboard
from conditioning import condition_data
from form_ui import render_form

DATA_FILE = "student_data.csv"
SAMPLE_FILE = "sample_data.csv"

st.set_page_config(
    page_title="Student Wellness & Study Tracker",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    div[data-testid="stMetric"] {
        background-color: rgba(79, 70, 229, 0.08);
        border: 1px solid rgba(79, 70, 229, 0.25);
        border-radius: 12px;
        padding: 16px 20px;
    }
    div[data-testid="stMetricValue"] {
        font-size: 1.8rem;
        font-weight: 700;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def seed_data_if_missing() -> None:
    if not os.path.exists(DATA_FILE) and os.path.exists(SAMPLE_FILE):
        shutil.copy(SAMPLE_FILE, DATA_FILE)


def load_raw_data(csv_path: str) -> pd.DataFrame:
    if not os.path.exists(csv_path) or os.path.getsize(csv_path) == 0:
        return pd.DataFrame()
    return pd.read_csv(csv_path, on_bad_lines="skip")


seed_data_if_missing()

# Clean Sidebar: Single Student ID input (no Existing ID switcher or Reset button)
with st.sidebar:
    st.header("Student Portal")
    active_student = (
        st.text_input(
            "Enter Your Student ID",
            value="STU001",
            placeholder="e.g., STU001 or your roll no.",
        )
        .strip()
        .upper()
    )
    st.caption("Type your existing ID to view history, or a new ID to start logging.")

# Render Entry Form & History Delete Manager
render_form(DATA_FILE, active_student)

# Load, condition, and render dashboard
raw_df = load_raw_data(DATA_FILE)
conditioned_df = condition_data(raw_df, active_student) if active_student else pd.DataFrame()
render_dashboard(conditioned_df)