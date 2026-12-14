import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


def render_dashboard(clean_df: pd.DataFrame, csv_path: str = "student_data.csv") -> None:
    """Displays KPI summary cards, insights, interactive Plotly charts, and row deletion."""
    if clean_df is None or clean_df.empty:
        st.info("No records found for this Student ID yet. Open **Log Today's Entry** above to add a row.")
        return

    k1, k2, k3, k4 = st.columns(4)

    avg_study = clean_df["study_hours"].mean()
    avg_exam = clean_df["exam_pct"].mean()
    net_weight = clean_df["weight_change"].iloc[-1]
    avg_mood = clean_df["mood_score"].mean()

    k1.metric("Avg Study / Day", f"{avg_study:.1f} hrs" if pd.notna(avg_study) else "N/A")
    k2.metric("Avg Exam Score", f"{avg_exam:.1f}%" if pd.notna(avg_exam) else "No Exams")
    k3.metric("Net Weight Change", f"{net_weight:+.1f} kg" if pd.notna(net_weight) else "N/A")
    k4.metric("Avg Mood Score", f"{avg_mood:.1f} / 10" if pd.notna(avg_mood) else "N/A")

    well_rested = clean_df[clean_df["sleep_hours"] >= 7.0]["study_hours"].mean()
    low_sleep = clean_df[clean_df["sleep_hours"] < 7.0]["study_hours"].mean()
    if pd.notna(well_rested) and pd.notna(low_sleep):
        diff = well_rested - low_sleep
        st.info(
            f"**Sleep & Study Insight:** Days with 7+ hrs sleep average **{well_rested:.1f} study hrs/day** "
            f"vs. **{low_sleep:.1f} hrs/day** under 7 hrs sleep ({diff:+.1f} hrs)."
        )

    tab1, tab2, tab3 = st.tabs(["Study & Wellness Trends", "Exam Performance", "Conditioned Data"])

    with tab1:
        fig_study = px.bar(
            clean_df,
            x="date",
            y="study_hours",
            title="Daily Study Hours vs. 7-Day Rolling Average",
            labels={"date": "Date", "study_hours": "Study Hours"},
            color_discrete_sequence=["#6366F1"],
        )
        fig_study.add_trace(
            go.Scatter(
                x=clean_df["date"],
                y=clean_df["study_avg"],
                mode="lines+markers",
                name="7-Day Rolling Avg",
                line=dict(color="#F59E0B", width=3),
            )
        )
        fig_study.update_layout(template="plotly_dark", hovermode="x unified")
        st.plotly_chart(fig_study, use_container_width=True)

        fig_wellness = px.line(
            clean_df,
            x="date",
            y=["mood_score", "weight_change"],
            markers=True,
            title="Mood Score & Net Weight Change Over Time",
            labels={"date": "Date", "value": "Score / kg Change", "variable": "Metric"},
            color_discrete_sequence=["#10B981", "#EC4899"],
        )
        fig_wellness.update_layout(template="plotly_dark", hovermode="x unified")
        st.plotly_chart(fig_wellness, use_container_width=True)

    with tab2:
        exam_df = clean_df.dropna(subset=["exam_pct"])
        if not exam_df.empty:
            c_left, c_right = st.columns(2)
            with c_left:
                try:
                    fig_exam = px.scatter(
                        exam_df,
                        x="study_hours",
                        y="exam_pct",
                        color="subject",
                        size="sleep_hours",
                        trendline="ols" if len(exam_df) >= 2 else None,
                        title="Study Hours vs. Exam Score (%)",
                        labels={"study_hours": "Study Hours", "exam_pct": "Exam Score (%)"},
                    )
                except Exception:
                    fig_exam = px.scatter(
                        exam_df,
                        x="study_hours",
                        y="exam_pct",
                        color="subject",
                        title="Study Hours vs. Exam Score (%)",
                        labels={"study_hours": "Study Hours", "exam_pct": "Exam Score (%)"},
                    )
                fig_exam.update_layout(template="plotly_dark")
                st.plotly_chart(fig_exam, use_container_width=True)

            with c_right:
                subj_avg = exam_df.groupby("subject", as_index=False)["exam_pct"].mean()
                fig_subj = px.bar(
                    subj_avg,
                    x="subject",
                    y="exam_pct",
                    color="subject",
                    title="Average Score (%) by Subject",
                    labels={"subject": "Subject", "exam_pct": "Average Score (%)"},
                )
                fig_subj.update_layout(template="plotly_dark", showlegend=False)
                st.plotly_chart(fig_subj, use_container_width=True)
        else:
            st.warning("Log at least one exam score to view Exam Performance charts.")

    with tab3:
        st.dataframe(clean_df, use_container_width=True)

        # --- Delete Specific Rows Directly From Conditioned Data Tab ---
        row_options = {}
        for idx, r in clean_df.iterrows():
            date_str = pd.to_datetime(r["date"]).strftime("%Y-%m-%d")
            exam_part = (
                f"{r['subject']} ({r['marks']}/{r['max_marks']})"
                if pd.notna(r.get("marks")) and pd.notna(r.get("max_marks"))
                else "No Exam"
            )
            label = (
                f"Row {idx} | {date_str} — Study: {r['study_hours']}h, "
                f"{exam_part}, Sleep: {r['sleep_hours']}h, Mood: {r['mood_score']}/10"
            )
            row_options[label] = idx

        selected_rows = st.multiselect(
            "Select row(s) to delete:",
            options=list(row_options.keys()),
            placeholder="Pick row number(s) from the table above to delete...",
        )

        col_dl, col_del = st.columns([1, 1])

        with col_dl:
            csv_bytes = clean_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "Download Conditioned CSV",
                data=csv_bytes,
                file_name="conditioned_student_report.csv",
                mime="text/csv",
                use_container_width=True,
            )

        with col_del:
            if st.button("🗑️ Delete Selected Row(s)", type="primary", use_container_width=True):
                if not selected_rows:
                    st.warning("Select at least one row from the dropdown above first.")
                elif os.path.exists(csv_path):
                    full_df = pd.read_csv(csv_path, on_bad_lines="skip")
                    active_id = str(clean_df["student_id"].iloc[0]).strip().upper()

                    # Match the exact sorted order used in condition_data()
                    student_mask = full_df["student_id"].astype(str).str.strip().str.upper() == active_id
                    student_subset = full_df[student_mask].copy()
                    student_subset["_parsed_date"] = pd.to_datetime(student_subset["date"], errors="coerce")
                    student_subset = student_subset.dropna(subset=["_parsed_date"]).sort_values("_parsed_date")

                    selected_positions = [row_options[lbl] for lbl in selected_rows]
                    csv_indices_to_drop = student_subset.iloc[selected_positions].index.tolist()

                    updated_df = full_df.drop(index=csv_indices_to_drop)
                    updated_df.to_csv(csv_path, index=False, lineterminator="\n")
                    st.success(f"Deleted {len(csv_indices_to_drop)} row(s) for {active_id}.")
                    st.rerun()