from time_display import format_duration, format_time_axis
# DASHBOARD: SQL statistics, KPI cards, and subject-hours chart.

# Where does a card's value come from? -> get_dashboard_statistics()
# Where are hours per subject calculated? -> get_subject_hours()
# Where are cards and charts drawn? -> create_kpi_card(), create_dashboard_chart()
# Where is the page assembled? -> show_dashboard()
import sqlite3
import tkinter as tk
from tkinter import messagebox
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from .storage import get_connection


# ====================================================================
# 1. DATA — get values from SQLite
# ====================================================================

def get_dashboard_statistics():
    # SQL calculates the six values displayed on the Dashboard.
    connection = get_connection()
    cursor = connection.cursor()
    try:
        # One result row: total records, study hours, and average productivity.
        cursor.execute("""
            select count(*), sum(study_hours), avg(productivity)
            from study_tracker
        """)
        totals = cursor.fetchone()
        total_records = totals[0]
        total_hours = totals[1]
        average_productivity = totals[2]

        # Count session rows and unique study dates separately from all records.
        cursor.execute("""
            select count(*), count(distinct date)
            from study_tracker
            where study_status = 'Yes'
        """)
        study_counts = cursor.fetchone()
        study_sessions = study_counts[0]
        study_days = study_counts[1]

        # First get one sleep value per date, then average the recorded nights.
        cursor.execute("""
            select avg(daily_sleep)
            from (
                select date, avg(sleep_hours) as daily_sleep
                from study_tracker
                group by date
            )
        """)
        sleep_result = cursor.fetchone()
        average_sleep = sleep_result[0]

        # SUM and AVG can return None when there are no values to calculate.
        if total_hours is None:
            total_hours = 0
        if average_productivity is None:
            average_productivity = 0
        if average_sleep is None:
            average_sleep = 0

        # Return six values in the same order used by show_dashboard().
        return (total_records, total_hours, study_sessions,
                average_productivity, study_days, average_sleep)
    finally:
        connection.close()


def get_subject_hours():
    # SQL groups study sessions by subject and adds their study hours.
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute("""
            select subject, sum(study_hours) as total_hours
            from study_tracker
            where study_status = 'Yes'
            group by subject
            order by total_hours desc
        """)
        return cursor.fetchall()
    finally:
        connection.close()


# ====================================================================
# 2. DISPLAY — create cards and draw the chart
# ====================================================================

def create_kpi_card(parent, title, value, row, column):
    # Create one statistics card: title above, large value below.
    card = tk.Frame(parent, bg="white", padx=20, pady=20)
    card.grid(row=row, column=column, padx=8, pady=8, sticky="nsew")
    title_label = tk.Label(card, text=title, font=("Arial", 12), bg="white", fg="#64748B")
    title_label.pack(anchor="w")
    value_label = tk.Label(card, text=value, font=("Arial", 28, "bold"), bg="white", fg="#17263D")
    value_label.pack(anchor="w", pady=(10, 0))


def create_dashboard_chart(parent):
    # Display total hours by subject as a horizontal bar chart.
    try:
        results = get_subject_hours()
    except (sqlite3.Error, FileNotFoundError) as error:
        messagebox.showerror("Database Error", str(error))
        return
    if not results:
        tk.Label(parent, text="No study data available.", bg="#F5F7FB").pack()
        return
    # Separate subjects and study hours
    subjects = []
    hours = []
    for row in results:
        subjects.append(row[0])
        hours.append(row[1])
    # Create chart container
    chart_frame = tk.Frame(parent, bg="white")
    chart_frame.pack(fill="both", expand=True, padx=8, pady=(15, 0))
    # Create Matplotlib figure
    figure = Figure(figsize=(8, 3.2), dpi=100, facecolor="white")
    ax = figure.add_subplot(111)
    # Create horizontal bar chart
    bars = ax.barh(subjects, hours, color="#527FB5")
    ax.set_title("Total Study Hours by Subject", fontsize=13, fontweight="bold")
    ax.set_xlabel("Study Hours")
    # Display the highest value at the top
    ax.invert_yaxis()
    # Display values next to the bars
    ax.bar_label(bars, labels=[format_duration(value) for value in hours], padding=5, fontsize=9)
    maximum_hours = max(hours)
    if maximum_hours > 0:
        axis_end = maximum_hours * 1.2
    else:
        axis_end = 1
    ax.set_xlim(0, axis_end)
    ax.grid(axis="x", alpha=0.2)
    ax.set_axisbelow(True)
    # Remove unnecessary borders
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    format_time_axis(ax, "x")
    figure.tight_layout()
    # Embed the chart inside Tkinter
    canvas = FigureCanvasTkAgg(figure, master=chart_frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)


# ====================================================================
# 3. PAGE — put everything together
# ====================================================================

def show_dashboard(page_content):
    # Build the Dashboard: read SQL statistics, create cards, and draw the chart.
    try:
        # Receive the six results in the order returned by the function.
        (total_records, total_hours, study_sessions,
         average_productivity, study_days, average_sleep) = get_dashboard_statistics()
    except (sqlite3.Error, FileNotFoundError) as error:
        messagebox.showerror("Database Error", str(error))
        return
    subtitle = tk.Label(page_content, font=("Arial", 13), bg="#F5F7FB", fg="#64748B")
    subtitle.pack(anchor="w", pady=(0, 15))
    cards_frame = tk.Frame(page_content, bg="#F5F7FB")
    cards_frame.pack(fill="x")
    # Configure three equally sized columns
    for column in range(3):
        cards_frame.grid_columnconfigure(column, weight=1)
    create_kpi_card(cards_frame, "Total Study Hours", f"{format_duration(total_hours)}", 0, 0)
    create_kpi_card(cards_frame, "Study Sessions", study_sessions, 0, 1)
    create_kpi_card(
        cards_frame,
        "Average Productivity",
        f"{average_productivity:.2f}/5",
        0, 2
    )
    create_kpi_card(cards_frame, "Total Records", total_records, 1, 0)
    create_kpi_card(cards_frame, "Study Days", study_days, 1, 1)
    create_kpi_card(cards_frame, "Average Daily Sleep", f"{format_duration(average_sleep)}", 1, 2)
    # Display the dashboard chart
    create_dashboard_chart(page_content)
