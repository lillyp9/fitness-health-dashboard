import pandas as pd
import sqlite3
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

# initializing app
# meta_tags makes the page scale correctly on phones
app = Dash(__name__, meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}])

# server to run (used by gunicorn on Render)
server = app.server

conn = sqlite3.connect("data/fitness.db")


# ====================== CHART STYLE HELPER
# Every figure goes through this so all charts look the same:
# transparent background (uses the card color), legend at the bottom, smaller margins
def style_fig(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=10, b=10),
        height=350,
        legend=dict(orientation="h", y=-0.25),
    )
    return fig


# ====================== SQL QUERY 1 : Total volume by exercise
query = """
SELECT exercise, SUM(volume) AS total_volume
FROM lifting
GROUP BY exercise
ORDER BY total_volume DESC
"""
volume_df = pd.read_sql_query(query, conn)
print(volume_df)

# total sets pulls from lifting
sets_query = """
SELECT COUNT(*) AS total_sets FROM lifting
"""
sets_stats = pd.read_sql_query(sets_query, conn)

# ============== CHART 1 - HORIZONTAL BAR
fig1 = style_fig(px.bar(
    volume_df,
    x="total_volume",
    y="exercise",
    orientation="h",
    labels={"total_volume": "Total volume (lbs x reps)", "exercise": "Exercise"},
    color="total_volume",  # darker = higher
))

# ======================== SQL Query 2 - weekly progression
query2 = """
SELECT exercise, date, AVG(weight_lbs) AS avg_weight
FROM lifting
GROUP BY exercise, date
ORDER BY exercise, date
"""
progression_df = pd.read_sql_query(query2, conn)
print(progression_df)
# (Chart 2 is built in the callback below so the dropdown can filter it)

# =============================== SQL Query 3 - average steps by day of week
query3 = """
SELECT day_of_week, AVG(steps) AS avg_steps
FROM health
GROUP BY day_of_week
ORDER BY avg_steps DESC
"""
health_df = pd.read_sql_query(query3, conn)
print(health_df)

# part of query 3 - month filter
monthly_query = """
SELECT day_of_week, month, AVG(steps) AS avg_steps
FROM health
GROUP BY month, day_of_week
ORDER BY avg_steps DESC
"""
monthly_df = pd.read_sql_query(monthly_query, conn)
# (Chart 3 is built in the callback below so the dropdown can filter it)

# ============================ SUMMARY STATS for the KPI cards
# one row with the true overall averages (no GROUP BY)
summary_query = """
SELECT AVG(sleep_hours) AS avg_sleep,
       AVG(resting_heart_rate) AS avg_rhr,
       AVG(steps) AS avg_steps
FROM health
"""
summary_stats = pd.read_sql_query(summary_query, conn)

# ============================ SQL Query 4 - avg volume and reps per muscle group
query4 = """
SELECT muscle_group, AVG(volume) AS avg_volume, AVG(reps) AS avg_reps
FROM lifting
GROUP BY muscle_group
ORDER BY avg_volume, avg_reps DESC
"""
muscle_df = pd.read_sql_query(query4, conn)
print(muscle_df)

# =========================== CHART 4 - SCATTER
fig4 = style_fig(px.scatter(
    muscle_df,
    x="avg_volume",
    y="avg_reps",
    color="muscle_group",
    labels={"avg_volume": "Avg Volume per Set", "avg_reps": "Avg Reps per Set", "muscle_group": "Muscle Group"},
))

# ============================ CHART 5 (Sleep vs Resting Heart Rate)
trend_query = """
SELECT date, sleep_hours, resting_heart_rate, steps, month
FROM health
ORDER BY date
"""
trend_df = pd.read_sql_query(trend_query, conn)
print(trend_df)

fig5 = style_fig(px.scatter(
    trend_df,
    x="sleep_hours",
    y="resting_heart_rate",
    color="month",
    labels={"sleep_hours": "Sleep (hrs)", "resting_heart_rate": "Resting HR (bpm)", "month": "Month"},
))

# ========================= CHART 6 (Total steps per month)
monthly_steps_query = """
SELECT month, SUM(steps) AS total_steps
FROM health
GROUP BY month
ORDER BY total_steps DESC
"""
monthly_steps_df = pd.read_sql_query(monthly_steps_query, conn)
print(monthly_steps_df)

fig6 = style_fig(px.bar(
    monthly_steps_df,
    x="month",
    y="total_steps",
    color="month",
    labels={"total_steps": "Total Steps", "month": "Month"},
))


# ======= App Layout =============
app.layout = html.Div(className="page", children=[
    html.H1("Fitness Health Dashboard", className="title"),
    html.P("Tracking lifting progress, daily activity, and health metrics", className="subtitle"),

    # ============== KPI CARDS ==============
    html.Div(className="kpi-row", children=[
        html.Div(className="card card--blue", children=[
            html.H3("Total Sets", className="card-label"),
            html.H2(f"{sets_stats['total_sets'].iloc[0]}", className="card-value"),
        ]),
        html.Div(className="card card--green", children=[
            html.H3("Avg Daily Steps", className="card-label"),
            html.H2(f"{summary_stats['avg_steps'].iloc[0]:,.0f}", className="card-value"),
        ]),
        html.Div(className="card card--red", children=[
            html.H3("Avg Sleep", className="card-label"),
            html.H2(f"{summary_stats['avg_sleep'].iloc[0]:.1f} hrs", className="card-value"),
        ]),
        html.Div(className="card card--orange", children=[
            html.H3("Avg Resting HR", className="card-label"),
            html.H2(f"{summary_stats['avg_rhr'].iloc[0]:.1f} bpm", className="card-value"),
        ]),
    ]),

    # ============== CHARTS ==============
    html.Div(className="chart-grid", children=[
        # Chart 1
        html.Div(className="chart-card", children=[
            html.H2("Total Volume by Exercise", className="section-title"),
            dcc.Graph(figure=fig1),
        ]),
        # Chart 2 - with exercise filter
        html.Div(className="chart-card", children=[
            html.H2("Weekly Progression", className="section-title"),
            dcc.Dropdown(
                id="exercise-dropdown",  # callback finds it by this id
                options=[{"label": ex, "value": ex} for ex in progression_df["exercise"].unique()],
                value=None,
                placeholder="Filter by exercise",
                multi=True,  # pick more than one exercise
            ),
            dcc.Graph(id="progression-chart"),
        ]),
        # Chart 3 - with month filter
        html.Div(className="chart-card", children=[
            html.H2("Average Steps by Day of Week", className="section-title"),
            dcc.Dropdown(
                id="monthly-dropdown",
                options=[{"label": m, "value": m} for m in monthly_df["month"].unique()],
                value=None,
                placeholder="Filter by month",
                multi=True,
            ),
            dcc.Graph(id="steps-chart"),
        ]),
        # Chart 4
        html.Div(className="chart-card", children=[
            html.H2("Volume vs Reps by Muscle Group", className="section-title"),
            dcc.Graph(figure=fig4),
        ]),
        # Chart 5
        html.Div(className="chart-card", children=[
            html.H2("Sleep vs Resting Heart Rate", className="section-title"),
            dcc.Graph(figure=fig5),
        ]),
        # Chart 6
        html.Div(className="chart-card", children=[
            html.H2("Monthly Steps Trend", className="section-title"),
            dcc.Graph(figure=fig6),
        ]),
    ]),  # closes chart-grid
])  # closes page


# =========== CALLBACK FOR CHART 2 ==============
@app.callback(
    Output("progression-chart", "figure"),  # chart that gets updated
    Input("exercise-dropdown", "value"),    # what triggers the update
)
def update_progression(selected_exercises):
    if not selected_exercises:  # nothing selected -> show all exercises
        filtered_df = progression_df
    else:  # only the exercises the user picked
        filtered_df = progression_df[progression_df["exercise"].isin(selected_exercises)]

    fig = px.line(
        filtered_df,
        x="date",
        y="avg_weight",
        color="exercise",
        labels={"avg_weight": "Avg Weight (lbs)", "date": "Date", "exercise": "Exercise"},
    )
    return style_fig(fig)


# ============ CALLBACK FOR CHART 3 =============
@app.callback(
    Output("steps-chart", "figure"),
    Input("monthly-dropdown", "value"),
)
def update_steps(selected_months):
    if not selected_months:
        filtered_df = monthly_df
    else:
        filtered_df = monthly_df[monthly_df["month"].isin(selected_months)]

    fig = px.bar(
        filtered_df,
        x="day_of_week",
        y="avg_steps",
        color="month",
        barmode="group",  # months side by side to compare
        labels={"avg_steps": "Avg Steps", "day_of_week": "Day", "month": "Month"},
    )
    return style_fig(fig)


# run app
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=8050)