from time_display import format_duration, format_time_axis
# ANALYTICS: Pandas DataFrames, eight analyses, and charts.

# Where are DataFrames created? -> load_analytics_data()
# Where are groupby/sum/mean/correlation calculated? -> generate_analysis()
# Where is each chart drawn? -> the numbered branches in generate_analysis()
# Where are the dropdown and chart area created? -> show_analytics()
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk
import pandas as pd
from matplotlib.figure import Figure
from .storage import get_connection
from .widgets import display_chart


# Available analyses, in the same order as the dropdown
ANALYSIS_OPTIONS = [
    "Study Hours by Subject",
    "Productivity by Location",
    "Daily Study Hours",
    "Study Duration Distribution",
    "Sleep vs Productivity",
    "Sleep vs Study Hours",
    "Weekly Study Patterns",
    "Daily Sleep Distribution"
]


# ====================================================================
# 1. DATA — read SQL into Pandas and prepare session/daily tables
# ====================================================================

def load_analytics_data():
    # Create all-record, study-session, and daily-summary Pandas DataFrames.
    connection = get_connection()
    try:
        df = pd.read_sql_query("select * from study_tracker", connection)
    finally:
        connection.close()
    # Convert dates to datetime
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")
    # Keep only actual study sessions
    study_df = df[df["study_status"] == "Yes"].copy()
    # Group records by date
    # Group by date, add study hours, and average sleep/productivity.
    daily_df = df.groupby("date").agg(
        study_hours=("study_hours", "sum"),
        sleep_hours=("sleep_hours", "mean"),
        productivity=("productivity", "mean")
    )
    # Turn the grouped date index back into a normal DataFrame column.
    daily_df = daily_df.reset_index()
    return df, study_df, daily_df


# ====================================================================
# 2. CALCULATIONS AND CHARTS — eight numbered analyses
# ====================================================================

def generate_analysis(analysis_name):
    # Choose one of eight analyses and return its chart and written statistics.
    df, study_df, daily_df = load_analytics_data()
    figure = Figure(figsize=(8, 3.5), dpi=100, facecolor="white")
    ax = figure.add_subplot(111)
    chart_color = "#527FB5"
    summary = ""
    # Handle an empty dataset
    if df.empty:
        ax.text(0.5, 0.5, "No data available", ha="center", va="center")
        return figure, "No records available for analysis."
    # Analyses that require study sessions
    study_analyses = [
        "Study Hours by Subject",
        "Productivity by Location",
        "Study Duration Distribution",
        "Sleep vs Productivity"
    ]
    if study_df.empty and analysis_name in study_analyses:
        ax.text(0.5, 0.5, "No study sessions available", ha="center", va="center")
        return figure, "No study sessions available."
    # 1. Study Hours by Subject
    if analysis_name == "Study Hours by Subject":
        result = study_df.groupby("subject")["study_hours"].sum()
        result = result.sort_values(ascending=False)
        ax.barh(result.index, result.values, color=chart_color)
        ax.invert_yaxis()
        ax.set_xlabel("Study Hours")
        summary = (
            f"Total study hours: {format_duration(result.sum())}\n"
            f"Most studied subject: {result.idxmax()}\n"
            f"Highest total: {format_duration(result.max())}"
        )
    # 2. Productivity by Location
    elif analysis_name == "Productivity by Location":
        result = study_df.groupby("study_location")["productivity"].mean()
        result = result.sort_values(ascending=False)
        counts = study_df.groupby("study_location").size()
        ax.bar(result.index, result.values, color=chart_color)
        ax.set_ylabel("Average Productivity")
        ax.set_ylim(0, 5.5)
        best_location = result.idxmax()
        summary = (
            f"Highest average productivity: {best_location}\n"
            f"Average productivity: {result.max():.2f}/5\n"
            f"Sessions at this location: {counts[best_location]}"
        )
    # 3. Daily Study Hours
    elif analysis_name == "Daily Study Hours":
        result = daily_df.sort_values("date")
        ax.plot(result["date"], result["study_hours"], marker="o", markersize=3, color=chart_color)
        ax.set_xlabel("Date")
        ax.set_ylabel("Study Hours")
        figure.autofmt_xdate()
        summary = (
            f"Recorded days: {len(result)}\n"
            f"Average daily study hours: "
            f"{format_duration(result['study_hours'].mean())}\n"
            f"Maximum daily study hours: "
            f"{format_duration(result['study_hours'].max())}"
        )
    # 4. Study Duration Distribution
    elif analysis_name == "Study Duration Distribution":
        result = study_df["study_hours"]
        ax.hist(result, bins=10, color=chart_color, edgecolor="white")
        ax.set_xlabel("Session Duration (Hours)")
        ax.set_ylabel("Frequency")
        summary = (
            f"Average session duration: {format_duration(result.mean())}\n"
            f"Median duration: {format_duration(result.median())}\n"
            f"Shortest session: {format_duration(result.min())}\n"
            f"Longest session: {format_duration(result.max())}"
        )
    # 5. Sleep vs Productivity
    elif analysis_name == "Sleep vs Productivity":
        result = daily_df.dropna(subset=["sleep_hours", "productivity"])
        correlation = result["sleep_hours"].corr(result["productivity"])
        ax.scatter(result["sleep_hours"], result["productivity"], color=chart_color, alpha=0.7)
        ax.set_xlabel("Sleep Hours")
        ax.set_ylabel("Average Daily Productivity")
        if pd.notna(correlation):
            correlation_text = f"{correlation:.3f}"
        else:
            correlation_text = "Not available"
        summary = (
            f"Pearson correlation: {correlation_text}\n"
            f"Recorded study days: {len(result)}\n"
            "Correlation does not imply causation."
        )
    # 6. Sleep vs Study Hours
    elif analysis_name == "Sleep vs Study Hours":
        result = daily_df.dropna(subset=["sleep_hours", "study_hours"])
        correlation = result["sleep_hours"].corr(result["study_hours"])
        ax.scatter(result["sleep_hours"], result["study_hours"], color=chart_color, alpha=0.7)
        ax.set_xlabel("Sleep Hours")
        ax.set_ylabel("Daily Study Hours")
        if pd.notna(correlation):
            correlation_text = f"{correlation:.3f}"
        else:
            correlation_text = "Not available"
        summary = (
            f"Pearson correlation: {correlation_text}\n"
            f"Recorded days: {len(result)}\n"
            "Includes recorded non-study days."
        )
    # 7. Weekly Study Patterns
    elif analysis_name == "Weekly Study Patterns":
        daily_df["weekday"] = daily_df["date"].dt.day_name()
        weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        result = daily_df.groupby("weekday")["study_hours"].mean()
        result = result.reindex(weekdays)
        ax.bar(result.index, result.values, color=chart_color)
        ax.tick_params(axis="x", rotation=30)
        ax.set_ylabel("Average Study Hours")
        summary = (
            f"Most studied weekday: {result.idxmax()}\n"
            f"Highest daily average: {format_duration(result.max())}\n"
            "Calculated using recorded days."
        )
    # 8. Daily Sleep Distribution
    elif analysis_name == "Daily Sleep Distribution":
        result = daily_df["sleep_hours"].dropna()
        ax.hist(result, bins=10, color=chart_color, edgecolor="white")
        ax.axvline(result.mean(), color="red", linestyle="--", label=f"Mean: {format_duration(result.mean())}")
        ax.legend()
        ax.set_xlabel("Sleep Hours")
        ax.set_ylabel("Frequency")
        summary = (
            f"Average daily sleep: {format_duration(result.mean())}\n"
            f"Median sleep: {format_duration(result.median())}\n"
            f"Minimum sleep: {format_duration(result.min())}\n"
            f"Maximum sleep: {format_duration(result.max())}"
        )
    # General chart styling
    ax.set_title(analysis_name, fontsize=14, fontweight="bold")
    ax.grid(alpha=0.2)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    # Apply duration labels only to axes that represent time, not dates or ratings.
    if "Hours" in ax.get_xlabel():
        format_time_axis(ax, "x")
    if "Hours" in ax.get_ylabel():
        format_time_axis(ax, "y")
    figure.tight_layout()
    return figure, summary


# ====================================================================
# 3. PAGE — Tkinter selector, Generate Chart button, and summary
# ====================================================================

def show_analytics(page_content):
    # Analysis selection container
    # Build the Analytics dropdown, Generate Chart button, chart, and summary.
    selection_frame = tk.Frame(page_content, bg="white", padx=15, pady=15)
    selection_frame.pack(fill="x", pady=(0, 15))
    # Selection label
    tk.Label(
        selection_frame,
        text="Select an analysis",
        font=("Arial", 12, "bold"),
        bg="white",
        fg="#17263D"
    ).pack(anchor="w")
    # Store selected analysis
    analysis_var = tk.StringVar(value=ANALYSIS_OPTIONS[0])
    # Analysis dropdown
    analysis_dropdown = ttk.Combobox(
        selection_frame,
        textvariable=analysis_var,
        values=ANALYSIS_OPTIONS,
        state="readonly"
    )
    analysis_dropdown.pack(fill="x", pady=(10, 10))
    # Statistical summary container
    summary_frame = tk.Frame(page_content, bg="white", padx=15, pady=10)
    summary_frame.pack(side="bottom", fill="x", pady=(10, 0))
    # Summary title
    tk.Label(
        summary_frame,
        text="Statistical Summary",
        font=("Arial", 14, "bold"),
        bg="white",
        fg="#17263D"
    ).pack(anchor="w")
    # Summary text
    summary_label = tk.Label(
        summary_frame,
        text="Select an analysis to view statistics.",
        font=("Arial", 12),
        bg="white",
        fg="#64748B",
        justify="left"
    )
    summary_label.pack(anchor="w", pady=(8, 0))
    # Chart container
    chart_frame = tk.Frame(page_content, bg="white")
    chart_frame.pack(fill="both", expand=True)
    
    # Display the selected analysis
    def display_analysis():
        try:
            figure, summary = generate_analysis(analysis_var.get())
        except (sqlite3.Error, FileNotFoundError, ValueError, pd.errors.DatabaseError) as error:
            messagebox.showerror("Analysis Error", str(error))
            return
        display_chart(chart_frame, figure)
        # Update statistical summary
        summary_label.config(text=summary)
    # Generate Chart button
    generate_button = ttk.Button(selection_frame, text="Generate Chart", command=display_analysis)
    generate_button.pack(anchor="w")
    # Display first analysis automatically
    display_analysis()
