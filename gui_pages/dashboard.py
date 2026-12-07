"""DASHBOARD: SQL statistics, KPI cards, and subject-hours chart.

Where does a card's value come from? -> get_dashboard_statistics()
Where are hours per subject calculated? -> get_subject_hours()
Where are cards and charts drawn? -> create_kpi_card(), create_dashboard_chart()
Where is the page assembled? -> show_dashboard()
"""
import sqlite3
import tkinter as tk
from tkinter import messagebox
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from .storage import get_connection


# ====================================================================
# 1. DATA — SQL calculates values; no Tkinter here
# ====================================================================

def get_dashboard_statistics():
    """SQL calculates the six values displayed on the Dashboard."""
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute("""
            select
                count(*),
                sum(study_hours),
                count(case when study_status = 'Yes' then 1 end),
                avg(productivity),
                count(distinct case
                    when study_status = 'Yes' then date
                end)
            from study_tracker
        """)
        statistics = cursor.fetchone()
        # Calculate average sleep per unique date
        cursor.execute("""
            select avg(daily_sleep)
            from (
                select date, avg(sleep_hours) as daily_sleep
                from study_tracker
                group by date
            )
        """)
        average_sleep = cursor.fetchone()[0]
        return {
            "total_records": statistics[0],
            "total_hours": statistics[1] or 0,
            "study_sessions": statistics[2],
            "average_productivity": statistics[3] or 0,
            "study_days": statistics[4],
            "average_sleep": average_sleep or 0
        }
    finally:
        connection.close()


def get_subject_hours():
    """SQL groups study sessions by subject and adds their study hours."""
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
# 2. DISPLAY — cards and chart
# ====================================================================

def create_kpi_card(parent, title, value, row, column):
    """Create one statistics card: title above, large value below."""
    card = tk.Frame(parent, bg="white", padx=20, pady=20)
    card.grid(row=row, column=column, padx=8, pady=8, sticky="nsew")
    title_label = tk.Label(card, text=title, font=("Arial", 12), bg="white", fg="#64748B")
    title_label.pack(anchor="w")
    value_label = tk.Label(card, text=value, font=("Arial", 28, "bold"), bg="white", fg="#17263D")
    value_label.pack(anchor="w", pady=(10, 0))


def create_dashboard_chart(parent):
    """Display total hours by subject as a horizontal bar chart."""
    try:
        results = get_subject_hours()
    except (sqlite3.Error, FileNotFoundError) as error:
        messagebox.showerror("Database Error", str(error))
        return
    if not results:
        tk.Label(parent, text="No study data available.", bg="#F5F7FB").pack()
        return
    # Separate subjects and study hours
    subjects = [row[0] for row in results]
    hours = [row[1] for row in results]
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
    ax.bar_label(bars, fmt="%.2f", padding=5, fontsize=9)
    ax.set_xlim(0, max(hours) * 1.2 if max(hours) > 0 else 1)
    ax.grid(axis="x", alpha=0.2)
    ax.set_axisbelow(True)
    # Remove unnecessary borders
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    figure.tight_layout()
    # Embed the chart inside Tkinter
    canvas = FigureCanvasTkAgg(figure, master=chart_frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)


# ====================================================================
# 3. PAGE — assemble the visible Dashboard
# ====================================================================

def show_dashboard(page_content):
    """Build the Dashboard: read SQL statistics, create cards, and draw the chart."""
    try:
        stats = get_dashboard_statistics()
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
    create_kpi_card(cards_frame, "Total Study Hours", f"{stats['total_hours']:.2f} h", 0, 0)
    create_kpi_card(cards_frame, "Study Sessions", stats["study_sessions"], 0, 1)
    create_kpi_card(
        cards_frame,
        "Average Productivity",
        f"{stats['average_productivity']:.2f}/5",
        0, 2
    )
    create_kpi_card(cards_frame, "Total Records", stats["total_records"], 1, 0)
    create_kpi_card(cards_frame, "Study Days", stats["study_days"], 1, 1)
    create_kpi_card(cards_frame, "Average Daily Sleep", f"{stats['average_sleep']:.2f} h", 1, 2)
    # Display the dashboard chart
    create_dashboard_chart(page_content)
