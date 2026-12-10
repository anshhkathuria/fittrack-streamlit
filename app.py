import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json, os, uuid
from datetime import date, timedelta

# ================= SETTINGS =================

st.set_page_config(page_title="FitTrack", page_icon="🏋️", layout="wide")

BLUE, BRIGHT = "#6c5ce7", "#a29bfe"
GREEN, PURPLE, ORANGE = "#55efc4", "#a29bfe", "#ffeaa7"
TEXT, MUTED, BORDER = "#f5f6fa", "#95a5a6", "rgba(255,255,255,0.08)"
TRANSPARENT = "rgba(0,0,0,0)"

WORKOUT_FILE, GOALS_FILE, WATER_FILE = "workouts.csv", "goals.json", "water.csv"

PAGES = [
    "Dashboard", "Add Workout", "Fitness Goals",
    "BMI Calculator", "Analytics"
]

DESCRIPTIONS = {
    "Dashboard": "Track your workouts, monitor your daily activity and view your overall fitness progress.",
    "Add Workout": "Create a workout session and add multiple exercises under it.",
    "Fitness Goals": "Set your daily fitness targets and monitor your progress.",
    "BMI Calculator": "Calculate your Body Mass Index using your height and weight.",
    "Analytics": "Explore charts and statistics to understand your workout performance."
}

CATEGORIES = [
    "Chest", "Back", "Shoulders", "Arms", "Legs", "Abs", "Cardio",
    "Strength Training", "Running", "Walking", "Cycling", "Yoga", "Other"
]

# ================= DESIGN =================

with open("style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

with open("effects.html") as f:
    components.html(f.read(), height=0)

# ================= DATA FUNCTIONS =================

def load_workouts():
    cols = ["ID", "Date", "Exercise", "Category", "Duration", "Calories", "Steps", "Session ID", "Workout Name", "Sets", "Reps"]
    if not os.path.exists(WORKOUT_FILE):
        return pd.DataFrame(columns=cols)
    df = pd.read_csv(WORKOUT_FILE)
    for c in cols:
        if c not in df.columns:
            df[c] = None
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce").dt.date
    for c in ["ID", "Duration", "Calories", "Steps", "Sets", "Reps"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df[cols]

def load_water():
    if not os.path.exists(WATER_FILE):
        return pd.DataFrame(columns=["Date", "Glasses"])
    df = pd.read_csv(WATER_FILE)
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce").dt.date
    df["Glasses"] = pd.to_numeric(df["Glasses"], errors="coerce").fillna(0)
    return df

def load_goals():
    if os.path.exists(GOALS_FILE):
        with open(GOALS_FILE) as f:
            return json.load(f)
    return {"steps": 8000, "calories": 500, "duration": 60}

def progress(title, current, target, unit):
    st.write(title)
    st.progress(min(current / max(target, 1), 1.0))
    st.caption(f"{current} / {target} {unit}")

def chart_layout(fig, height=400):
    fig.update_layout(
        height=height, paper_bgcolor=TRANSPARENT, plot_bgcolor=TRANSPARENT,
        font=dict(color=TEXT), margin=dict(l=40, r=40, t=35, b=40),
        xaxis=dict(title_font=dict(color=TEXT), tickfont=dict(color=TEXT), gridcolor=BORDER),
        yaxis=dict(title_font=dict(color=TEXT), tickfont=dict(color=TEXT), gridcolor=BORDER)
    )
    return fig

# ================= LOAD DATA =================

workouts = load_workouts()
water = load_water()
goals = load_goals()
today = date.today()

valid_workouts = workouts.dropna(subset=["Date"]).copy()
today_data = valid_workouts[valid_workouts["Date"] == today]

today_steps = int(today_data["Steps"].fillna(0).sum())
today_calories = int(today_data["Calories"].fillna(0).sum())
today_duration = int(today_data["Duration"].fillna(0).sum())

# ================= NAVIGATION =================

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

def change_page(name):
    st.session_state.page = name

st.markdown('<div class="brand"><svg width="26" height="26" viewBox="0 0 24 24" fill="currentColor" style="vertical-align:middle;margin-right:8px;"><path d="M20.57 14.86L22 13.43 20.57 12 17 15.57 8.43 7 12 3.43 10.57 2 9.14 3.43 7.71 2 5.57 4.14 4.14 2.71 2.71 4.14l1.43 1.43L2 7.71l1.43 1.43L2 10.57 3.43 12 7 8.43 15.57 17 12 20.57 13.43 22l1.43-1.43L16.29 22l2.14-2.14 1.43 1.43 1.43-1.43-1.43-1.43L22 16.29z"/></svg>FitTrack</div>', unsafe_allow_html=True)
nav_cols = st.columns(len(PAGES))
for col, item in zip(nav_cols, PAGES):
    col.button(
        item, key="nav_" + item, width="stretch",
        type="primary" if st.session_state.page == item else "secondary",
        on_click=change_page, args=(item,)
    )
page = st.session_state.page
if page == "Dashboard":
    st.title("Welcome Back, Athlete")
    st.caption("Track your workouts, nutrition, and progress.")
else:
    st.title(page)
    st.markdown(f'<p class="page-description">{DESCRIPTIONS[page]}</p>', unsafe_allow_html=True)
st.divider()

# ================= DASHBOARD =================

if page == "Dashboard":
    st.subheader("Overall Statistics")
    session_count = workouts["Session ID"].nunique() if not workouts.empty else 0
    cols = st.columns(4)
    totals = [
        ("Total Workouts", session_count),
        ("Calories Burned", int(workouts["Calories"].fillna(0).sum())),
        ("Total Steps", int(workouts["Steps"].fillna(0).sum())),
        ("Workout Minutes", int(workouts["Duration"].fillna(0).sum()))
    ]
    for col, (label, value) in zip(cols, totals):
        col.metric(label, value)

    st.subheader("Today's Activity")
    for col, label, value in zip(
        st.columns(3), ["Calories", "Steps", "Duration"],
        [today_calories, today_steps, f"{today_duration} min"]
    ):
        col.metric(label, value)

    st.subheader("Daily Goal Progress")
    for col, label, current, target, unit in zip(
        st.columns(3), ["Steps Goal", "Calories Goal", "Duration Goal"],
        [today_steps, today_calories, today_duration],
        [goals["steps"], goals["calories"], goals["duration"]],
        ["steps", "calories", "minutes"]
    ):
        with col:
            progress(label, current, target, unit)


    st.subheader("Daily Water Intake 💧")
    today_water = int(water[water["Date"] == today]["Glasses"].sum()) if not water.empty else 0
    wc1, wc2 = st.columns([2, 1])
    with wc1:
        st.progress(min(today_water * 0.25 / 5, 1.0))
        st.caption(f"{today_water * 0.25:.2f} L / 5 L ({today_water} glasses)")
    with wc2:
        add_g = st.number_input("Glasses", 1, 30, 1, key="water_glasses")
        if st.button("Add Water", width="stretch"):
            pd.concat([water, pd.DataFrame([{"Date": today, "Glasses": add_g}])], ignore_index=True).to_csv(WATER_FILE, index=False)
            st.toast("Water intake recorded! 💧")
            st.rerun()

    st.subheader("Recent Workouts")
    if not workouts.empty:
        recent = workouts.sort_values("Date", ascending=False).groupby("Session ID").first().reset_index()
        st.dataframe(recent[["Workout Name", "Date", "Session ID"]].head(5), width="stretch", hide_index=True)
    else:
        st.info("No workouts added yet.")

    st.subheader("Fitness Performance")
    st.caption("Daily goal completion over the last 7 days")
    dates = [today - timedelta(days=i) for i in range(6, -1, -1)]
    daily = pd.DataFrame({"Date": dates})
    if not valid_workouts.empty:
        summary = valid_workouts.groupby("Date").agg(
            Workouts=("Session ID", "nunique"), Calories=("Calories", "sum"), Steps=("Steps", "sum")
        ).reset_index()
        daily = daily.merge(summary, on="Date", how="left")
    valid_water = water.dropna(subset=["Date"]).copy()
    if not valid_water.empty:
        valid_water["Litres"] = valid_water["Glasses"] * 0.25
        water_summary = valid_water.groupby("Date")["Litres"].sum().reset_index()
        daily = daily.merge(water_summary, on="Date", how="left")
    for col in ["Workouts", "Calories", "Steps", "Litres"]:
        if col not in daily.columns:
            daily[col] = 0
        daily[col] = daily[col].fillna(0)
    daily["Workout Progress"] = (daily["Workouts"] * 100).clip(upper=100)
    daily["Calories Progress"] = (daily["Calories"] / max(goals["calories"], 1) * 100).clip(upper=100)
    daily["Steps Progress"] = (daily["Steps"] / max(goals["steps"], 1) * 100).clip(upper=100)
    daily["Water Progress"] = (daily["Litres"] / 5 * 100).clip(upper=100)

    fig = go.Figure()
    for column, name, color in [
        ("Workout Progress", "Workouts", BRIGHT),
        ("Calories Progress", "Calories", GREEN),
        ("Steps Progress", "Steps", PURPLE),
        ("Water Progress", "Water", ORANGE),
    ]:
        fig.add_trace(go.Scatter(x=daily["Date"], y=daily[column], name=name, mode="lines+markers", line=dict(color=color, width=3), marker=dict(size=8)))
    fig.update_layout(
        height=430, paper_bgcolor=TRANSPARENT, plot_bgcolor=TRANSPARENT,
        font=dict(color=TEXT), margin=dict(l=45, r=25, t=35, b=45),
        legend=dict(orientation="h", y=1.15),
        xaxis=dict(title="Date", tickfont=dict(color=TEXT), title_font=dict(color=TEXT), gridcolor=BORDER),
        yaxis=dict(title="Goal Completion (%)", range=[0, 100], ticksuffix="%", tickfont=dict(color=TEXT), title_font=dict(color=TEXT), gridcolor=BORDER),
        hovermode="x unified"
    )
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

    if not valid_workouts.empty:
        d1, d2 = st.columns(2)
        with d1:
            st.subheader("Category Breakdown")
            cat_df = valid_workouts["Category"].value_counts().reset_index()
            cat_df.columns = ["Category", "Count"]
            d_pie = px.pie(cat_df, names="Category", values="Count", hole=0.45)
            d_pie.update_layout(paper_bgcolor=TRANSPARENT, plot_bgcolor=TRANSPARENT, font=dict(color=TEXT))
            st.plotly_chart(d_pie, width="stretch", config={"displayModeBar": False})
        with d2:
            st.subheader("Daily Steps (Last 7 Days)")
            d_bar = px.bar(daily, x="Date", y="Steps", color_discrete_sequence=[GREEN])
            st.plotly_chart(chart_layout(d_bar, height=340), width="stretch", config={"displayModeBar": False})

    pr_col, rm_col = st.columns(2)
    with pr_col:
        st.subheader("Personal Records 🏆")
        if not valid_workouts.empty:
            top_cal = valid_workouts.loc[valid_workouts["Calories"].idxmax()]
            top_dur = valid_workouts.loc[valid_workouts["Duration"].idxmax()]
            top_stp = valid_workouts.loc[valid_workouts["Steps"].idxmax()]
            st.metric("🔥 Max Calories", f"{int(top_cal['Calories'])} kcal", str(top_cal["Exercise"]))
            st.metric("⏱️ Longest Exercise", f"{int(top_dur['Duration'])} min", str(top_dur["Exercise"]))
            st.metric("👟 Most Steps", f"{int(top_stp['Steps']):,} steps", str(top_stp["Exercise"]))
        else:
            st.info("Log workouts to unlock your Personal Records!")

    with rm_col:
        st.subheader("1RM Predictor 🏋️")
        w_col, r_col = st.columns(2)
        lift_weight = w_col.number_input("Weight (kg)", 1.0, 500.0, 100.0, 2.5, key="rm_w", help="Epley formula: Weight * (1 + Reps / 30)")
        lift_reps = r_col.number_input("Reps", 1, 30, 5, 1, key="rm_r")
        one_rm = lift_weight if lift_reps == 1 else lift_weight * (1 + lift_reps / 30)
        st.success(f"Estimated 1RM: **{one_rm:.0f} kg**")

# ================= ADD WORKOUT =================

elif page == "Add Workout":
    st.subheader("Create Your Workout")
    workout_name = st.text_input("Workout Name", placeholder="e.g., Upper Body Strength")
    workout_date = st.date_input("Workout Date", value=today)
    exercise_count = st.number_input("Number of Exercises", 1, 20, 1)

    with st.form("workout_form"):
        exercises = []
        for i in range(int(exercise_count)):
            st.markdown(f"### Exercise {i + 1}")
            name = st.text_input("Exercise Name", key=f"ex_name_{i}")
            category = st.selectbox("Category", CATEGORIES, key=f"ex_cat_{i}")
            c1, c2, c3 = st.columns(3)
            sets = c1.number_input("Sets", 1, 20, 3, key=f"sets_{i}")
            reps = c2.number_input("Reps", 1, 100, 12, key=f"reps_{i}")
            duration = c3.number_input("Duration (minutes)", 1, 600, 30, key=f"duration_{i}")
            c4, c5 = st.columns(2)
            calories = c4.number_input("Calories Burned", 0, 10000, 100, key=f"calories_{i}")
            steps = c5.number_input("Steps", 0, 100000, 0, key=f"steps_{i}")
            exercises.append({
                "Exercise": name, "Category": category, "Sets": sets, "Reps": reps,
                "Duration": duration, "Calories": calories, "Steps": steps
            })
            st.divider()
        save_session = st.form_submit_button("Save Complete Workout", width="stretch")

    if save_session:
        if any(not e["Exercise"].strip() for e in exercises):
            st.error("Please enter a name for every exercise.")
        else:
            session_id = str(uuid.uuid4())[:8]
            next_id = int(workouts["ID"].max()) + 1 if workouts["ID"].notna().any() else 1
            new_rows = []
            for i, e in enumerate(exercises):
                new_rows.append({
                    "ID": next_id + i, "Date": workout_date, "Exercise": e["Exercise"],
                    "Category": e["Category"], "Duration": e["Duration"], "Calories": e["Calories"],
                    "Steps": e["Steps"], "Session ID": session_id,
                    "Workout Name": workout_name or e["Exercise"], "Sets": e["Sets"], "Reps": e["Reps"]
                })
            pd.concat([workouts, pd.DataFrame(new_rows)], ignore_index=True).to_csv(WORKOUT_FILE, index=False)
            st.toast("Workout session saved! 💪")
            st.rerun()

# ================= FITNESS GOALS =================

elif page == "Fitness Goals":
    st.subheader("Set Your Daily Fitness Goals")
    with st.form("goals_form"):
        steps_g = st.number_input("Daily Steps Goal", 1, 100000, int(goals["steps"]))
        cal_g = st.number_input("Daily Calories Goal", 1, 10000, int(goals["calories"]))
        dur_g = st.number_input("Daily Duration Goal (min)", 1, 1440, int(goals["duration"]))
        if st.form_submit_button("Save Goals", width="stretch"):
            with open(GOALS_FILE, "w") as f:
                json.dump({"steps": steps_g, "calories": cal_g, "duration": dur_g}, f)
            st.success("Goals updated!")
            st.rerun()
    st.subheader("Your Daily Progress")
    progress("Steps", today_steps, goals["steps"], "steps")
    progress("Calories", today_calories, goals["calories"], "calories")
    progress("Duration", today_duration, goals["duration"], "minutes")

# ================= BMI CALCULATOR =================

elif page == "BMI Calculator":
    st.subheader("Calculate Your BMI")
    c1, c2, c3 = st.columns(3)
    feet = c1.slider("Height (Feet)", 3, 8, 5)
    inches = c2.slider("Height (Inches)", 0, 11, 7)
    w = c3.slider("Weight (kg)", 30.0, 200.0, 70.0, 0.5)
    height_m = ((feet * 12) + inches) * 0.0254
    bmi = w / (height_m ** 2)
    st.metric("Your BMI", f"{bmi:.1f}")
    if bmi < 18.5:
        st.info("Category: Underweight")
    elif bmi < 25:
        st.success("Category: Normal weight")
    elif bmi < 30:
        st.warning("Category: Overweight")
    else:
        st.error("Category: Obese")

# ================= ANALYTICS =================

elif page == "Analytics":
    st.subheader("Workout Analytics")
    if workouts.empty:
        st.info("Add workouts to view your analytics.")
    else:
        st.markdown("### Workout Category Distribution")
        category_data = workouts["Category"].value_counts().reset_index()
        category_data.columns = ["Category", "Count"]
        pie = px.pie(category_data, names="Category", values="Count", hole=0.4)
        pie.update_layout(paper_bgcolor=TRANSPARENT, plot_bgcolor=TRANSPARENT, font=dict(color=TEXT))
        st.plotly_chart(pie, width="stretch", config={"displayModeBar": False})

        st.markdown("### Calories Burned by Exercise")
        calorie_data = workouts.groupby("Exercise")["Calories"].sum().reset_index()
        bar = px.bar(calorie_data, x="Exercise", y="Calories", color_discrete_sequence=[BRIGHT])
        st.plotly_chart(chart_layout(bar), width="stretch", config={"displayModeBar": False})

        st.markdown("### Calories Burned Over Time")
        date_data = valid_workouts.groupby("Date")["Calories"].sum().reset_index()
        line = px.line(date_data, x="Date", y="Calories", markers=True)
        line.update_traces(line_color=BLUE, line_width=3)
        st.plotly_chart(chart_layout(line), width="stretch", config={"displayModeBar": False})

        st.markdown("### Workout Duration by Category")
        dur_data = workouts.groupby("Category")["Duration"].sum().reset_index()
        dur_bar = px.bar(dur_data, x="Category", y="Duration", color_discrete_sequence=[GREEN])
        st.plotly_chart(chart_layout(dur_bar), width="stretch", config={"displayModeBar": False})

        st.markdown("### Steps Over Time")
        step_data = valid_workouts.groupby("Date")["Steps"].sum().reset_index()
        area = px.area(step_data, x="Date", y="Steps", markers=True, color_discrete_sequence=[PURPLE])
        st.plotly_chart(chart_layout(area), width="stretch", config={"displayModeBar": False})

        st.download_button(
            "Download All Workout Data", workouts.to_csv(index=False),
            "fittrack_data.csv", "text/csv", icon=":material/download:"
        )
