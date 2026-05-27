import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from datetime import datetime, timedelta
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"

@st.cache_data
def generate_sample_data():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    np.random.seed(42)

    college_names = ["Northview Institute", "Harbor Tech", "Greenfield University", "Summit Academy", "Lakeside College", "Metro Polytechnic"]
    skill_names = ["Python", "SQL", "Data Visualization", "Statistics", "Machine Learning", "Communication", "Project Management", "Critical Thinking"]
    companies = ["Apex Labs", "BrightWave", "CyberCore", "Delta Systems", "Echo Analytics", "FusionTech"]
    statuses = ["Active", "Interviewed", "Placed", "Dropped"]

    n_students = 220
    start_date = datetime(2024, 1, 1)
    signup_dates = [start_date + timedelta(days=int(x)) for x in np.random.uniform(0, 180, n_students)]
    student_ids = [f"S{1000 + i}" for i in range(n_students)]
    student_names = [f"Student {i+1}" for i in range(n_students)]
    colleges = np.random.choice(college_names, n_students, p=[0.18, 0.16, 0.19, 0.16, 0.16, 0.15])
    skill_focus = np.random.choice(skill_names, n_students)
    levels = np.clip(np.random.normal(loc=42, scale=18, size=n_students).astype(int), 10, 100)

    interviewed_flags = np.random.rand(n_students) < 0.55
    placed_flags = interviewed_flags & (np.random.rand(n_students) < 0.72)
    interview_dates = [signup_dates[i] + timedelta(days=int(np.random.uniform(20, 90))) if interviewed_flags[i] else pd.NaT for i in range(n_students)]
    placed_dates = [interview_dates[i] + timedelta(days=int(np.random.uniform(10, 40))) if placed_flags[i] else pd.NaT for i in range(n_students)]
    statuses = ["Placed" if placed_flags[i] else ("Interviewed" if interviewed_flags[i] else "Active") for i in range(n_students)]

    students = pd.DataFrame({
        "student_id": student_ids,
        "name": student_names,
        "college": colleges,
        "signup_date": [d.date().isoformat() for d in signup_dates],
        "current_level": levels,
        "skill_focus": skill_focus,
        "interview_date": [d.date().isoformat() if pd.notna(d) else "" for d in interview_dates],
        "placed_date": [d.date().isoformat() if pd.notna(d) else "" for d in placed_dates],
        "status": statuses,
    })

    rows = []
    for student_id, signup, level, skill in zip(student_ids, signup_dates, levels, skill_focus):
        days = int((datetime(2024, 7, 1) - signup).days)
        days = max(days, 10)
        for d in range(0, days, 3):
            date = signup + timedelta(days=d)
            if date > datetime(2024, 7, 1):
                break
            score = np.clip(np.random.normal(loc=72 + 0.2 * d, scale=12), 20, 100)
            passed = int(score > np.random.uniform(50, 70))
            rows.append({
                "student_id": student_id,
                "activity_date": date.date().isoformat(),
                "level": min(100, max(1, int(level + np.random.normal(0, 6)))),
                "skill": skill,
                "assessment_score": int(score),
                "passed": passed,
                "active": 1,
            })

    activity = pd.DataFrame(rows)
    activity = activity.sort_values(["student_id", "activity_date"])

    skill_records = []
    for idx, name in enumerate(skill_names, start=1):
        average_score = np.clip(np.random.normal(72, 8), 55, 90)
        pass_rate = np.clip(np.random.normal(0.78, 0.08), 0.5, 0.95)
        skill_records.append({
            "skill_id": f"K{idx}",
            "skill_name": name,
            "difficulty_score": round(np.clip(3.5 + np.random.normal(0, 0.9), 1.0, 5.0), 2),
            "avg_score": int(average_score),
            "pass_rate": round(pass_rate, 2),
            "common_failure_point": np.random.choice(["Syntax","Logic","Time Management","Conceptual Clarity","Debugging"]),
        })
    skills = pd.DataFrame(skill_records)

    placement_rows = []
    for i, student_id in enumerate(student_ids):
        if placed_flags[i]:
            placement_rows.append({
                "placement_id": f"P{i+1}",
                "student_id": student_id,
                "college": colleges[i],
                "company": np.random.choice(companies),
                "offer_date": placed_dates[i].date().isoformat(),
                "salary": int(np.random.normal(65000, 9000)),
                "placement_status": "Placed",
            })
    placements = pd.DataFrame(placement_rows)

    college_rows = []
    for college in college_names:
        subset = students[students["college"] == college]
        placement_count = placements[placements["college"] == college].shape[0]
        college_rows.append({
            "college_id": f"C{college_names.index(college) + 1}",
            "college_name": college,
            "city": np.random.choice(["Austin", "Boston", "Chicago", "Denver", "Orlando", "San Diego"]),
            "total_students": subset.shape[0],
            "avg_level": round(subset["current_level"].mean(), 1),
            "placement_rate": round(placement_count / max(1, subset.shape[0]), 2),
        })
    colleges_df = pd.DataFrame(college_rows)

    students.to_csv(DATA_DIR / "students.csv", index=False)
    activity.to_csv(DATA_DIR / "activity.csv", index=False)
    skills.to_csv(DATA_DIR / "skills.csv", index=False)
    placements.to_csv(DATA_DIR / "placements.csv", index=False)
    colleges_df.to_csv(DATA_DIR / "colleges.csv", index=False)

    return students, activity, skills, placements, colleges_df

@st.cache_data
def load_data():
    files = {
        "students": DATA_DIR / "students.csv",
        "activity": DATA_DIR / "activity.csv",
        "skills": DATA_DIR / "skills.csv",
        "placements": DATA_DIR / "placements.csv",
        "colleges": DATA_DIR / "colleges.csv",
    }

    if any((not path.exists() or path.stat().st_size == 0) for path in files.values()):
        return generate_sample_data()

    students = pd.read_csv(files["students"])
    activity = pd.read_csv(files["activity"])
    skills = pd.read_csv(files["skills"])
    placements = pd.read_csv(files["placements"])
    colleges_df = pd.read_csv(files["colleges"])

    for df, col in [
        (students, "signup_date"),
        (students, "interview_date"),
        (students, "placed_date"),
        (activity, "activity_date"),
        (placements, "offer_date"),
    ]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")

    return students, activity, skills, placements, colleges_df

@st.cache_data
def prepare_data():
    students, activity, skills, placements, colleges_df = load_data()
    activity = activity.copy()
    activity["activity_date"] = pd.to_datetime(activity["activity_date"], errors="coerce")
    activity["passed"] = activity["passed"].astype(int)
    activity["week"] = activity["activity_date"].dt.to_period("W").apply(lambda r: r.start_time)
    return students, activity, skills, placements, colleges_df

@st.cache_data
def get_filters(students, skills, placements):
    college_options = sorted(students["college"].unique())
    skill_options = sorted(skills["skill_name"].unique())
    default_colleges = college_options
    default_skills = skill_options
    return college_options, skill_options, default_colleges, default_skills

@st.cache_data
def build_weekly_trends(activity):
    weekly = activity.groupby("week").agg(
        active_students=("student_id", "nunique"),
        avg_assessment=("assessment_score", "mean"),
        pass_rate=("passed", "mean"),
    ).reset_index()
    return weekly

@st.cache_data
def build_college_metrics(students, placements, activity):
    placement_counts = placements.groupby("college").size().rename("placements")
    level_means = students.groupby("college")["current_level"].mean().rename("avg_level")
    student_counts = students.groupby("college").size().rename("students")
    college_metrics = pd.concat([student_counts, level_means, placement_counts], axis=1).fillna(0)
    college_metrics["placement_rate"] = (college_metrics["placements"] / college_metrics["students"]).round(2)
    return college_metrics.reset_index().sort_values(by=["placement_rate", "avg_level"], ascending=False)

def detect_anomalies(weekly):
    anomalies = []
    if len(weekly) >= 3:
        recent = weekly["active_students"].iloc[-1]
        previous = weekly["active_students"].iloc[-2]
        if previous > 0 and recent < previous * 0.75:
            anomalies.append(f"Active students dropped {int(100 - recent / previous * 100)}% from the prior week.")
    low_pass = weekly[weekly["pass_rate"] < weekly["pass_rate"].mean() - 0.12]
    if not low_pass.empty:
        anomalies.append("Recent pass rates are below the long-term average for one or more weeks.")
    return anomalies

def main():
    st.set_page_config(page_title="Student Analytics Dashboard", layout="wide")
    students, activity, skills, placements, colleges_df = prepare_data()

    st.title("Student Learning Analytics Dashboard")
    st.markdown(
        "Explore student progress, college performance, placement funnel, skill difficulty, and weekly trends."
    )

    date_min = activity["activity_date"].min().date()
    date_max = activity["activity_date"].max().date()

    college_options, skill_options, default_colleges, default_skills = get_filters(students, skills, placements)

    st.sidebar.header("Filters")
    selected_colleges = st.sidebar.multiselect("College", college_options, default=default_colleges)
    selected_skills = st.sidebar.multiselect("Skill", skill_options, default=default_skills)
    selected_range = st.sidebar.date_input("Date range", value=[date_min, date_max], min_value=date_min, max_value=date_max)

    if len(selected_range) != 2:
        st.sidebar.error("Please select a valid start and end date.")
        return

    start_date, end_date = selected_range
    if start_date > end_date:
        st.sidebar.error("Start date must be before end date.")
        return

    filtered_students = students[students["college"].isin(selected_colleges)]
    filtered_activity = activity[
        (activity["activity_date"].dt.date >= start_date)
        & (activity["activity_date"].dt.date <= end_date)
        & (activity["skill"].isin(selected_skills))
        & (activity["student_id"].isin(filtered_students["student_id"]))
    ]
    filtered_placements = placements[placements["student_id"].isin(filtered_students["student_id"])]

    kpi_students = filtered_students["student_id"].nunique()
    dau = filtered_activity[
    filtered_activity["activity_date"].dt.date >= (end_date - timedelta(days=7))
    ]["student_id"].nunique()
    avg_level = round(filtered_students["current_level"].mean() if kpi_students else 0, 1)
    overall_pass_rate = round(filtered_activity["passed"].mean() if not filtered_activity.empty else 0, 2)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Students", int(kpi_students))
    col2.metric("DAU (7-day)", int(dau))
    col3.metric("Avg Level", avg_level)
    col4.metric("Pass Rate", f"{overall_pass_rate:.0%}")

    st.subheader("Student Journey Funnel")
    funnel_counts = {
        "Signups": filtered_students.shape[0],
        "Level ≥ 50": filtered_students[filtered_students["current_level"] >= 50].shape[0],
        "Interviewed": filtered_students[filtered_students["interview_date"].notna()].shape[0],
        "Placed": filtered_placements.shape[0],
    }
    funnel_fig = go.Figure(go.Funnel(
        y=list(funnel_counts.keys()),
        x=list(funnel_counts.values()),
        textinfo="value+percent initial"
    ))
    st.plotly_chart(funnel_fig, use_container_width=True)

    st.subheader("Skill Difficulty & Pass Rates")
    skill_stats = filtered_activity.groupby("skill").agg(
        attempts=("student_id", "count"),
        pass_rate=("passed", "mean"),
        avg_score=("assessment_score", "mean")
    ).reset_index().rename(columns={"skill": "Skill"})
    skill_stats["pass_rate"] = skill_stats["pass_rate"].fillna(0)
    skill_stats["avg_score"] = skill_stats["avg_score"].round(1)

    skill_col1, skill_col2 = st.columns([2, 1])
    fig_hist = px.histogram(filtered_activity, x="assessment_score", nbins=20, title="Assessment Score Distribution", color="skill")
    fig_bar = px.bar(skill_stats, x="Skill", y="pass_rate", title="Pass Rate by Skill", text=skill_stats["pass_rate"].apply(lambda x: f"{x:.0%}"))
    fig_bar.update_layout(yaxis_tickformat=".0%")
    skill_col1.plotly_chart(fig_hist, use_container_width=True)
    skill_col2.plotly_chart(fig_bar, use_container_width=True)

    st.markdown("**Common failure points by skill**")
    skill_merged = skills[skills["skill_name"].isin(selected_skills)][["skill_name", "difficulty_score", "pass_rate", "common_failure_point"]]
    skill_merged = skill_merged.rename(columns={"skill_name": "Skill", "difficulty_score": "Difficulty", "pass_rate": "Skill Pass Rate", "common_failure_point": "Common Failure Point"})
    st.data_editor(skill_merged, hide_index=True)

    st.subheader("College Performance Comparison")
    college_metrics = build_college_metrics(filtered_students, filtered_placements, filtered_activity)
    college_fig = px.bar(college_metrics, x="college", y=["avg_level", "placement_rate"], barmode="group", title="College Average Level and Placement Rate")
    college_fig.update_layout(yaxis=dict(title="Value"))
    st.plotly_chart(college_fig, use_container_width=True)

    heatmap_data = filtered_activity.merge(filtered_students[["student_id", "college"]], on="student_id", how="left")
    heatmap_table = heatmap_data.groupby(["college", "skill"]) ["assessment_score"].mean().reset_index()
    heatmap_pivot = heatmap_table.pivot(index="college", columns="skill", values="assessment_score").fillna(0)
    heatmap_fig = px.imshow(heatmap_pivot, text_auto=True, aspect="auto", title="Avg Assessment Score by College and Skill", color_continuous_scale="Viridis")
    st.plotly_chart(heatmap_fig, use_container_width=True)

    st.subheader("Weekly Progression Trends")
    weekly = build_weekly_trends(filtered_activity)
    if weekly.empty:
        st.warning("No activity available for the selected filters and date range.")
    else:
        trend_fig = px.line(weekly, x="week", y=["active_students", "avg_assessment", "pass_rate"], markers=True)
        trend_fig.update_layout(yaxis_title="Value", legend_title_text="Metric")
        st.plotly_chart(trend_fig, use_container_width=True)

        anomalies = detect_anomalies(weekly)
        if anomalies:
            for issue in anomalies:
                st.error(issue)
        else:
            st.success("No major anomalies detected in weekly activity and pass rate trends.")

    st.subheader("Placement Funnel & Trends")
    placed_by_company = filtered_placements.groupby("company").size().reset_index(name="offers").sort_values(by="offers", ascending=False)
    placed_fig = px.bar(placed_by_company.head(8), x="company", y="offers", title="Top Employers by Placement Count")
    st.plotly_chart(placed_fig, use_container_width=True)

    st.markdown("---")
    st.caption("Generated sample dashboard data loads from local CSV files. If CSV files are missing or empty, sample data is generated automatically.")

if __name__ == "__main__":
    main()
