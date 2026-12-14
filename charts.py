import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


def render_dashboard(clean_df: pd.DataFrame) -> None:
    """Displays KPI summary cards, insights, and interactive Plotly charts."""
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
        csv_bytes = clean_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download Conditioned CSV",
            data=csv_bytes,
            file_name="conditioned_student_report.csv",
            mime="text/csv",
        )