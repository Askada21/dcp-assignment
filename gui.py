import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from pathlib import Path

# Database file location
DB_PATH = Path(__file__).resolve().parent / "study_tracker.db"

# Connect to SQLite database
def get_connection():
    if not DB_PATH.is_file():
        raise FileNotFoundError("Study tracker database not found.")

    return sqlite3.connect(DB_PATH)

# Create the main application window
root = tk.Tk()

# Window settings
root.title("Personal Study Tracker")
root.geometry("1100x700")
root.minsize(900, 600)
root.configure(bg="#F5F7FB")

# Create the sidebar
sidebar = tk.Frame(
    root,
    bg="#17263D",
    width=220
)

sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

# Create the main content area
main_content = tk.Frame(
    root,
    bg="#F5F7FB"
)

main_content.pack(
    side="right",
    fill="both",
    expand=True
)

# Sidebar title
sidebar_title = tk.Label(
    sidebar,
    text="Study Tracker",
    font=("Arial", 20, "bold"),
    bg="#17263D",
    fg="white"
)

sidebar_title.pack(pady=30)

# Main content title
page_title = tk.Label(
    main_content,
    text="Dashboard",
    font=("Arial", 28, "bold"),
    bg="#F5F7FB",
    fg="#17263D"
)

page_title.pack(anchor="w", padx=30, pady=30)

# Container for individual page content
page_content = tk.Frame(
    main_content,
    bg="#F5F7FB"
)

page_content.pack(
    fill="both",
    expand=True,
    padx=30,
    pady=(0, 30)
)

# Store navigation buttons
nav_buttons = {}

# Change the current page
def show_page(page_name):
    page_title.config(text=page_name)

    # Update the selected button colour
    for name, button in nav_buttons.items():
        if name == page_name:
            button.config(bg="#34557D")
        else:
            button.config(bg="#17263D")


# Create sidebar navigation buttons
def create_nav_button(text):
    button = tk.Label(
        sidebar,
        text=text,
        font=("Arial", 13),
        bg="#17263D",
        fg="white",
        cursor="hand2",
        anchor="w",
        padx=20,
        pady=12
    )

    button.pack(fill="x", padx=10, pady=4)

    # Store the button
    nav_buttons[text] = button

    # Handle mouse clicks
    button.bind(
        "<Button-1>",
        lambda event: show_page(text)
    )

    # Change colour when the mouse enters
    button.bind(
        "<Enter>",
        lambda event: button.config(bg="#34557D")
    )

    # Restore colour when the mouse leaves
    def on_leave(event):
        if page_title.cget("text") == text:
            button.config(bg="#34557D")
        else:
            button.config(bg="#17263D")

    button.bind("<Leave>", on_leave)


# Navigation pages
pages = [
    "Dashboard",
    "Study Records",
    "SQL Queries",
    "Analytics",
    "Add Record"
]

# Generate navigation buttons
for page in pages:
    create_nav_button(page)

# Sidebar footer
footer = tk.Label(
    sidebar,
    text="Personal Study Tracker\nPython & SQLite",
    font=("Arial", 10),
    bg="#17263D",
    fg="#A9BBD2"
)

footer.pack(side="bottom", pady=20)

# Retrieve dashboard statistics from SQLite
def get_dashboard_statistics():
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

# Create a dashboard statistics card
def create_kpi_card(parent, title, value, row, column):
    card = tk.Frame(
        parent,
        bg="white",
        padx=20,
        pady=20
    )

    card.grid(
        row=row,
        column=column,
        padx=8,
        pady=8,
        sticky="nsew"
    )

    title_label = tk.Label(
        card,
        text=title,
        font=("Arial", 12),
        bg="white",
        fg="#64748B"
    )

    title_label.pack(anchor="w")

    value_label = tk.Label(
        card,
        text=value,
        font=("Arial", 28, "bold"),
        bg="white",
        fg="#17263D"
    )

    value_label.pack(anchor="w", pady=(10, 0))

# Display dashboard content
def show_dashboard():
    try:
        stats = get_dashboard_statistics()

    except (sqlite3.Error, FileNotFoundError) as error:
        messagebox.showerror("Database Error", str(error))
        return

    subtitle = tk.Label(
        page_content,
        text="Overview of your study activity",
        font=("Arial", 13),
        bg="#F5F7FB",
        fg="#64748B"
    )

    subtitle.pack(anchor="w", pady=(0, 15))

    cards_frame = tk.Frame(
        page_content,
        bg="#F5F7FB"
    )

    cards_frame.pack(fill="x")

    # Configure three equally sized columns
    for column in range(3):
        cards_frame.grid_columnconfigure(column, weight=1)

    create_kpi_card(
        cards_frame,
        "Total Study Hours",
        f"{stats['total_hours']:.2f} h",
        0, 0
    )

    create_kpi_card(
        cards_frame,
        "Study Sessions",
        stats["study_sessions"],
        0, 1
    )

    create_kpi_card(
        cards_frame,
        "Average Productivity",
        f"{stats['average_productivity']:.2f}/5",
        0, 2
    )

    create_kpi_card(
        cards_frame,
        "Total Records",
        stats["total_records"],
        1, 0
    )

    create_kpi_card(
        cards_frame,
        "Study Days",
        stats["study_days"],
        1, 1
    )

    create_kpi_card(
        cards_frame,
        "Average Daily Sleep",
        f"{stats['average_sleep']:.2f} h",
        1, 2
    )

# Change the current page
def show_page(page_name):
    page_title.config(text=page_name)

    # Update selected navigation button
    for name, button in nav_buttons.items():
        if name == page_name:
            button.config(bg="#34557D")
        else:
            button.config(bg="#17263D")

    # Remove previous page content
    for widget in page_content.winfo_children():
        widget.destroy()

    # Display the selected page
    if page_name == "Dashboard":
        show_dashboard()

# Start the application
root.mainloop()