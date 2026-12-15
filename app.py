import pandas as pd
import sqlite3
import plotly.express as px
#from pathlib import Path
from dash import Dash, dcc, html, Input, Output

#===================== ASSETS PATH
# this is the path to the assets folder (CSS, images, etc.)
#assets_path = Path(__file__).parent.parent /"assets"
# initializing app
# meta_tags makes the page scale correctly on phones
app = Dash(
    __name__,
    title="Health Wealth",
    #assets_folder=str(assets_path),
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}],
)

# server to run (used by gunicorn on Render)
server = app.server

conn = sqlite3.connect("data/fitness.db")


# ====================== COLORS (same as the CSS, Apple dark-mode system colors)
BLUE = "#0a84ff"
GREEN = "#30d158"
PURPLE = "#bf5af2"
ORANGE = "#ff9f0a"
PINK = "#ff375f"
TEAL = "#64d2ff"
YELLOW = "#ffd60a"
MUTED_BAR = "#3a3a3c"   # gray for bars that are not highlighted
PALETTE = [BLUE, GREEN, ORANGE, PURPLE, PINK, TEAL, YELLOW]

# months in calendar order (SQL sorts them alphabetically or by value otherwise)
MONTH_ORDER = ["September", "October", "November", "December", "January", "February", "March"]
DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# defaults for every px chart: dark template + Apple color palette
px.defaults.template = "plotly_dark"
px.defaults.color_discrete_sequence = PALETTE


# ====================== CHART STYLE HELPER
# Every figure goes through this so all charts look the same:
# transparent background (uses the card color), Apple-like font, soft gridlines
def style_fig(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="-apple-system, BlinkMacSystemFont, Inter, Segoe UI, Arial", color="#d1d1d6", size=13),
        margin=dict(l=10, r=10, t=10, b=10),
        height=340,
        legend=dict(orientation="h", y=-0.22, title_text=""),
        hoverlabel=dict(bgcolor="#2c2c2e", bordercolor="#2c2c2e", font_color="#f5f5f7"),
        colorway=PALETTE,
    )
    fig.update_xaxes(gridcolor="rgba(255,255,255,0.06)", zeroline=False, title_font_color="#8e8e93")
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.06)", zeroline=False, title_font_color="#8e8e93")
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
SELECT COUNT(*) AS total_sets, COUNT(DISTINCT exercise) AS total_exercises
FROM lifting
"""
sets_stats = pd.read_sql_query(sets_query, conn)

# ============== CHART 1 - HORIZONTAL BAR
# highlight the top exercise in blue, the rest in gray (story: what carries your training)
bar_colors = [BLUE if i == 0 else MUTED_BAR for i in range(len(volume_df))]
fig1 = px.bar(
    volume_df,
    x="total_volume",
    y="exercise",
    orientation="h",
    text="total_volume",
    labels={"total_volume": "Total volume (lbs x reps)", "exercise": ""},
)
fig1.update_traces(marker_color=bar_colors, texttemplate="%{text:,.0f}", textposition="outside",
                   cliponaxis=False)
fig1.update_yaxes(autorange="reversed")  # biggest bar at the top
style_fig(fig1)
fig1.update_layout(margin=dict(r=50))  # room for the number at the end of the longest bar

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
       AVG(steps) AS avg_steps,
       MIN(date) AS first_day,
       MAX(date) AS last_day
FROM health
"""
summary_stats = pd.read_sql_query(summary_query, conn)

# date range for the header badge, e.g. "Sep 2024 – Mar 2025"
first_day = pd.to_datetime(summary_stats["first_day"].iloc[0]).strftime("%b %Y")
last_day = pd.to_datetime(summary_stats["last_day"].iloc[0]).strftime("%b %Y")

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
fig4 = px.scatter(
    muscle_df,
    x="avg_volume",
    y="avg_reps",
    color="muscle_group",
    text="muscle_group",
    labels={"avg_volume": "Avg volume per set", "avg_reps": "Avg reps per set", "muscle_group": ""},
)
fig4.update_traces(marker=dict(size=18), textposition="top center", showlegend=False)
style_fig(fig4)

# ============================ CHART 5 (Sleep vs Resting Heart Rate)
trend_query = """
SELECT date, sleep_hours, resting_heart_rate, steps, month
FROM health
ORDER BY date
"""
trend_df = pd.read_sql_query(trend_query, conn)
print(trend_df)

fig5 = px.scatter(
    trend_df,
    x="sleep_hours",
    y="resting_heart_rate",
    color="month",
    category_orders={"month": MONTH_ORDER},
    labels={"sleep_hours": "Sleep (hrs)", "resting_heart_rate": "Resting HR (bpm)", "month": ""},
)
fig5.update_traces(marker=dict(size=9, opacity=0.8))
style_fig(fig5)

# ========================= CHART 6 (Total steps per month)
monthly_steps_query = """
SELECT month, SUM(steps) AS total_steps
FROM health
GROUP BY month
ORDER BY total_steps DESC
"""
monthly_steps_df = pd.read_sql_query(monthly_steps_query, conn)
print(monthly_steps_df)

fig6 = px.bar(
    monthly_steps_df,
    x="month",
    y="total_steps",
    text="total_steps",
    category_orders={"month": MONTH_ORDER},  # calendar order instead of highest-first
    labels={"total_steps": "Total steps", "month": ""},
)
#highlight the month wth the most steps , the rest grey
#best_month = monthly_steps_df.loc[monthly_steps_df["total_steps"].idxmax(), "month"]
#bar_colors6 = [GREEN if m == best_month else MUTED_BAR for m in monthly_steps_df["month"]]
fig6.update_traces(marker_color=TEAL, texttemplate="%{text:,.0f}", textposition="outside",
                   cliponaxis=False)
style_fig(fig6)


# ====================== SMALL LAYOUT HELPERS (so the layout below stays short)
def kpi_card(label, value, unit, note, color):
    """One summary card at the top of the page."""
    return html.Div(className=f"card card--{color}", children=[
        html.P(label, className="card-label"),
        html.H2([value, html.Span(unit, className="card-unit")], className="card-value"),
        html.P(note, className="card-note"),
    ])


def chart_card(title, caption, children, wide=False):
    """One chart in a rounded card, with a title and a short caption."""
    class_name = "chart-card chart-card--wide" if wide else "chart-card"
    return html.Div(className=class_name, children=[
        html.Div(className="chart-header", children=[
            html.H3(title, className="section-title"),
            html.P(caption, className="chart-caption"),
        ]),
        *children,
    ])


# ======= App Layout =============
app.layout = html.Div(className="page", children=[

    # ============== HEADER ==============
    html.Header(className="header", children=[
        html.Div(children=[
            html.P("Personal Health Data", className="eyebrow"),
            html.H1("Health Wealth", className="title"),
            html.P("Tracking lifting progress, daily activity, and recovery.", className="subtitle"),
        ]),
        html.Span(f"{first_day} – {last_day}", className="header-badge"),
    ]),

    # ============== KPI CARDS ==============
    html.Div(className="kpi-row", children=[
        kpi_card("Training", f"{sets_stats['total_sets'].iloc[0]}", "sets",
                 f"across {sets_stats['total_exercises'].iloc[0]} exercises", "blue"),
        kpi_card("Steps", f"{summary_stats['avg_steps'].iloc[0]:,.0f}", "/day",
                 "daily average", "green"),
        kpi_card("Sleep", f"{summary_stats['avg_sleep'].iloc[0]:.1f}", "hrs",
                 "nightly average", "purple"),
        kpi_card("Heart", f"{summary_stats['avg_rhr'].iloc[0]:.0f}", "bpm",
                 "resting average", "pink"),
    ]),

    # ============== LIFTING ==============
    html.H2("Lifting", className="section-heading"),
    html.Div(className="chart-grid", children=[
        chart_card("Total Volume by Exercise", "Total lbs × reps per exercise",
                   [dcc.Graph(figure=fig1, config={"displayModeBar": False})]),
        chart_card("Weekly Progression", "Average weight lifted per session", [
            dcc.Dropdown(
                id="exercise-dropdown",  # callback finds it by this id
                className="filter",
                options=[{"label": ex, "value": ex} for ex in progression_df["exercise"].unique()],
                value=None,
                placeholder="All exercises",
                multi=True,  # pick more than one exercise
            ),
            dcc.Graph(id="progression-chart", config={"displayModeBar": False}),
        ]),
        chart_card("Volume vs Reps by Muscle Group", "Average per set, by muscle group",
                   [dcc.Graph(figure=fig4, config={"displayModeBar": False})], wide=True),
    ]),

    # ============== ACTIVITY ==============
    html.H2("Activity", className="section-heading"),
    html.Div(className="chart-grid", children=[
        chart_card("Average Steps by Day of Week", "Filter by month to compare", [
            dcc.Dropdown(
                id="monthly-dropdown",
                className="filter",
                options=[{"label": m, "value": m} for m in MONTH_ORDER if m in set(monthly_df["month"])],
                value=None,
                placeholder="All months",
                multi=True,
            ),
            dcc.Graph(id="steps-chart", config={"displayModeBar": False}),
        ]),
        chart_card("Monthly Steps", "Total steps each month",
                   [dcc.Graph(figure=fig6, config={"displayModeBar": False})]),
    ]),

    # ============== RECOVERY ==============
    html.H2("Recovery", className="section-heading"),
    html.Div(className="chart-grid", children=[
        chart_card("Sleep vs Resting Heart Rate", "Each dot is one day",
                   [dcc.Graph(figure=fig5, config={"displayModeBar": False})], wide=True),
    ]),

    html.Footer("Data: personal training log and daily health metrics · SQLite · v1.2.0",
                className="footer"),
])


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
        markers=True,
        labels={"avg_weight": "Avg weight (lbs)", "date": "", "exercise": ""},
    )
    fig.update_traces(line=dict(width=3))
    return style_fig(fig)


# ============ CALLBACK FOR CHART 3 =============
@app.callback(
    Output("steps-chart", "figure"),
    Input("monthly-dropdown", "value"),
)
def update_steps(selected_months):
    if not selected_months:
        # no filter: one bar per day (average across all months)
        fig = px.bar(
            health_df,
            x="day_of_week",
            y="avg_steps",
            category_orders={"day_of_week": DAY_ORDER},
            labels={"avg_steps": "Avg steps", "day_of_week": ""},
        )
        fig.update_traces(marker_color=GREEN)
    else:
        filtered_df = monthly_df[monthly_df["month"].isin(selected_months)]
        fig = px.bar(
            filtered_df,
            x="day_of_week",
            y="avg_steps",
            color="month",
            barmode="group",  # months side by side to compare
            category_orders={"day_of_week": DAY_ORDER, "month": MONTH_ORDER},
            labels={"avg_steps": "Avg steps", "day_of_week": "", "month": ""},
        )
    return style_fig(fig)


# run app
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=8050)