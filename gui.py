import tkinter as tk
import pandas as pd
import sqlite3
import math
import csv

from tkinter import ttk, messagebox
from pathlib import Path
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime

# Database and CSV file location
DB_PATH = Path(__file__).resolve().parent / "study_tracker.db"
CSV_PATH = Path(__file__).resolve().parent / "data" / "study_tracker.csv"

# Connect to SQLite database
# Open the existing SQLite database used by all GUI pages.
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


# Retrieve dashboard statistics from SQLite
# Dashboard data: run SQL queries and return totals and averages in a dictionary.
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
# Dashboard display: build one KPI (Key Performance Indicator) card with a title and value.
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

# Retrieve total study hours by subject
# Dashboard chart data: use SQL to calculate total study hours for each subject.
def get_subject_hours():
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

# Create a chart inside the dashboard
# Dashboard chart: draw subject totals with Matplotlib and embed the figure in Tkinter.
def create_dashboard_chart(parent):

    try:
        results = get_subject_hours()

    except (sqlite3.Error, FileNotFoundError) as error:
        messagebox.showerror("Database Error", str(error))
        return

    if not results:
        tk.Label(
            parent,
            text="No study data available.",
            bg="#F5F7FB"
        ).pack()
        return

    # Separate subjects and study hours
    subjects = [row[0] for row in results]
    hours = [row[1] for row in results]

    # Create chart container
    chart_frame = tk.Frame(parent, bg="white")

    chart_frame.pack(
        fill="both",
        expand=True,
        padx=8,
        pady=(15, 0)
    )

    # Create Matplotlib figure
    figure = Figure(
        figsize=(8, 3.2),
        dpi=100,
        facecolor="white"
    )

    ax = figure.add_subplot(111)

    # Create horizontal bar chart
    bars = ax.barh(
        subjects,
        hours,
        color="#527FB5"
    )

    ax.set_title(
        "Total Study Hours by Subject",
        fontsize=13,
        fontweight="bold"
    )

    ax.set_xlabel("Study Hours")

    # Display the highest value at the top
    ax.invert_yaxis()

    # Display values next to the bars
    ax.bar_label(
        bars,
        fmt="%.2f",
        padding=5,
        fontsize=9
    )

    ax.set_xlim(0, max(hours) * 1.2 if max(hours) > 0 else 1)

    ax.grid(axis="x", alpha=0.2)
    ax.set_axisbelow(True)

    # Remove unnecessary borders
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    figure.tight_layout()

    # Embed the chart inside Tkinter
    canvas = FigureCanvasTkAgg(
        figure,
        master=chart_frame
    )

    canvas.draw()

    canvas.get_tk_widget().pack(
        fill="both",
        expand=True
    )

# Display dashboard content
# Dashboard page: read database statistics, create six KPI cards, and display the subject-hours chart.
def show_dashboard():
    try:
        stats = get_dashboard_statistics()

    except (sqlite3.Error, FileNotFoundError) as error:
        messagebox.showerror("Database Error", str(error))
        return

    subtitle = tk.Label(
        page_content,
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
    # Display the dashboard chart
    create_dashboard_chart(page_content)

# Available SQL queries
SQL_QUERIES = {

    "Total study hours by subject": """
        select subject as "Subject",
               round(sum(study_hours), 2) as "Total Hours"
        from study_tracker
        where study_status = 'Yes'
        group by subject
        order by sum(study_hours) desc
    """,

    "Average productivity by location": """
        select study_location as "Location",
               round(avg(productivity), 2) as "Average Productivity",
               count(*) as "Sessions"
        from study_tracker
        where study_status = 'Yes'
        group by study_location
        order by avg(productivity) desc
    """,

    "Number of study sessions by subject": """
        select subject as "Subject",
               count(*) as "Study Sessions"
        from study_tracker
        where study_status = 'Yes'
        group by subject
        order by count(*) desc
    """,

    "Study sessions longer than 2 hours": """
        select date as "Date",
               subject as "Subject",
               study_hours as "Study Hours",
               productivity as "Productivity"
        from study_tracker
        where study_status = 'Yes'
        and study_hours > 2
        order by study_hours desc
    """,

    "Average daily sleep": """
        select round(avg(daily_sleep), 2) as "Average Sleep Hours"
        from (
            select date,
                   avg(sleep_hours) as daily_sleep
            from study_tracker
            group by date
        )
    """,

    "Study days vs non-study days": """
        select study_status as "Study Status",
               count(distinct date) as "Number of Days"
        from study_tracker
        group by study_status
        order by study_status desc
    """
}

# Execute the selected SQL query
# SQL Queries data: run a predefined SQL report and return its column names and result rows.
def execute_sql_query(query_name):

    query = SQL_QUERIES[query_name]

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(query)

        # Retrieve column names
        columns = [
            description[0]
            for description in cursor.description
        ]

        # Retrieve query results
        records = cursor.fetchall()

        return columns, records

    finally:
        connection.close()

# Display the SQL Queries page
# SQL Queries page: let the user select a predefined report and display its results in a table.
def show_sql_queries():

    # Page subtitle
    subtitle = tk.Label(
        page_content,
        font=("Arial", 13),
        bg="#F5F7FB",
        fg="#64748B"
    )

    subtitle.pack(anchor="w", pady=(0, 15))

    # Create query selection container
    query_frame = tk.Frame(
        page_content,
        bg="white",
        padx=20,
        pady=20
    )

    query_frame.pack(fill="x", pady=(0, 15))

    # Query selection label
    tk.Label(
        query_frame,
        text="Select a query",
        font=("Arial", 12, "bold"),
        bg="white",
        fg="#17263D"
    ).pack(anchor="w")

    # Store selected query
    query_var = tk.StringVar(
        value=list(SQL_QUERIES.keys())[0]
    )

    # Query dropdown menu
    query_dropdown = ttk.Combobox(
        query_frame,
        textvariable=query_var,
        values=list(SQL_QUERIES.keys()),
        state="readonly"
    )

    query_dropdown.pack(
        fill="x",
        pady=(10, 15)
    )

    # Results title
    results_title = tk.Label(
        page_content,
        text="Query Results",
        font=("Arial", 16, "bold"),
        bg="#F5F7FB",
        fg="#17263D"
    )

    results_title.pack(anchor="w", pady=(0, 10))

    # Result counter
    result_count = tk.Label(
        page_content,
        text="Select a query and click Run Query",
        font=("Arial", 12),
        bg="#F5F7FB",
        fg="#64748B"
    )

    result_count.pack(anchor="w", pady=(0, 10))

    # Create results table container
    table_frame = tk.Frame(
        page_content,
        bg="white"
    )

    table_frame.pack(fill="both", expand=True)

    # Create empty table
    tree = ttk.Treeview(
        table_frame,
        show="headings"
    )

    # Run selected query
    # Run Query button callback: retrieve the selected report and replace the table contents.
    def run_query():

        query_name = query_var.get()

        try:
            columns, records = execute_sql_query(
                query_name
            )

        except (sqlite3.Error, FileNotFoundError) as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

            return

        # Remove previous results
        for item in tree.get_children():
            tree.delete(item)

        # Configure new columns
        tree["columns"] = columns

        # Create column headings
        for column in columns:

            tree.heading(
                column,
                text=column
            )

            tree.column(
                column,
                width=180,
                anchor="center"
            )

        # Insert query results
        for record in records:

            values = [
                "-" if value is None else value
                for value in record
            ]

            tree.insert(
                "",
                "end",
                values=values
            )

        # Update results title
        results_title.config(
            text=query_name
        )

        # Update result counter
        result_count.config(
            text=f"{len(records)} results returned"
        )

    # Run Query button
    run_button = ttk.Button(
        query_frame,
        text="Run Query",
        command=run_query
    )

    run_button.pack(anchor="w")

    # Create vertical scrollbar
    vertical_scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=tree.yview
    )

    # Create horizontal scrollbar
    horizontal_scrollbar = ttk.Scrollbar(
        table_frame,
        orient="horizontal",
        command=tree.xview
    )

    # Connect scrollbars
    tree.configure(
        yscrollcommand=vertical_scrollbar.set,
        xscrollcommand=horizontal_scrollbar.set
    )

    # Position table and scrollbars
    tree.grid(
        row=0,
        column=0,
        sticky="nsew"
    )

    vertical_scrollbar.grid(
        row=0,
        column=1,
        sticky="ns"
    )

    horizontal_scrollbar.grid(
        row=1,
        column=0,
        sticky="ew"
    )

    # Allow table to resize
    table_frame.grid_rowconfigure(0, weight=1)
    table_frame.grid_columnconfigure(0, weight=1)

# Change the current page
# Earlier navigation definition: a later show_page() definition below replaces this version before the event loop starts.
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


# Create sidebar navigation buttons
# Navigation: connect a sidebar click to show_page() for the selected page.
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

# Retrieve study records with optional filters
# Study Records data: retrieve SQLite rows using optional subject, location, and date filters.
def get_study_records(subject="All", location="All", date=""):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            select date,
                   study_hours,
                   subject,
                   productivity,
                   study_location,
                   study_status,
                   sleep_hours
            from study_tracker
            where 1 = 1
        """

        parameters = []

        # Filter by subject
        if subject != "All":
            query += " and subject = ?"
            parameters.append(subject)

        # Filter by location
        if location != "All":
            query += " and study_location = ?"
            parameters.append(location)

        # Filter by date
        if date:
            query += " and date = ?"
            parameters.append(date)

        # Sort records chronologically
        query += """
            order by substr(date, 7, 4),
                     substr(date, 4, 2),
                     substr(date, 1, 2)
        """

        cursor.execute(query, parameters)

        return cursor.fetchall()

    finally:
        connection.close()

# Delete a selected record from SQLite and CSV
# Study Records storage: delete one matching record from SQLite and CSV, attempting recovery on failure.
def delete_record_from_storage(record):

    if not CSV_PATH.is_file():
        raise FileNotFoundError("CSV file not found.")

    # Read and back up the original CSV content
    original_content = CSV_PATH.read_bytes()

    # Read CSV records
    with open(
        CSV_PATH,
        "r",
        newline="",
        encoding="utf-8-sig"
    ) as csv_file:

        reader = csv.reader(csv_file)
        header = next(reader)
        rows = list(reader)

    # Convert CSV values into database data types
    def normalise_row(row):

        return (
            row[0],
            float(row[1]),
            row[2] or None,
            int(row[3]) if row[3] else None,
            row[4] or None,
            row[5],
            float(row[6])
        )

    # Find the matching CSV record
    matching_index = None

    for index, row in enumerate(rows):

        if normalise_row(row) == record:
            matching_index = index
            break

    if matching_index is None:
        raise ValueError(
            "The selected record was not found in CSV."
        )

    # Remove only one matching record
    rows.pop(matching_index)

    connection = get_connection()
    csv_modified = False

    try:

        cursor = connection.cursor()

        # Find the matching database record
        cursor.execute("""
            select rowid
            from study_tracker
            where date is ?
              and study_hours is ?
              and subject is ?
              and productivity is ?
              and study_location is ?
              and study_status is ?
              and sleep_hours is ?
            limit 1
        """, record)

        result = cursor.fetchone()

        if result is None:
            raise ValueError(
                "The selected record was not found in SQLite."
            )

        # Delete only the selected database row
        cursor.execute("""
            delete from study_tracker
            where rowid = ?
        """, (result[0],))

        # Update the CSV file
        csv_modified = True

        with open(
            CSV_PATH,
            "w",
            newline="",
            encoding="utf-8"
        ) as csv_file:

            writer = csv.writer(csv_file)

            writer.writerow(header)
            writer.writerows(rows)

        # Permanently save database changes
        connection.commit()

    except Exception:

        connection.rollback()

        # Restore CSV if deletion failed
        if csv_modified:
            CSV_PATH.write_bytes(original_content)

        raise

    finally:
        connection.close()

# Display the Study Records page
# Study Records page: display database records in a table with search filters and a delete control.
def show_study_records():

    try:
        records = get_study_records()

    except (sqlite3.Error, FileNotFoundError) as error:
        messagebox.showerror("Database Error", str(error))
        return

    # Page subtitle
    subtitle = tk.Label(
        page_content,
        font=("Arial", 13),
        bg="#F5F7FB",
        fg="#64748B"
    )

    subtitle.pack(anchor="w", pady=(0, 15))

    # Retrieve unique subjects and locations
    subjects = sorted({
        record[2] for record in records
        if record[2]
    })

    locations = sorted({
        record[4] for record in records
        if record[4]
    })

    # Filter variables
    subject_var = tk.StringVar(value="All")
    location_var = tk.StringVar(value="All")
    date_var = tk.StringVar()

    # Create filter container
    filter_frame = tk.Frame(
        page_content,
        bg="white",
        padx=15,
        pady=15
    )

    filter_frame.pack(fill="x", pady=(0, 15))

    # Subject filter
    tk.Label(
        filter_frame,
        text="Subject",
        bg="white",
        fg="#17263D"
    ).grid(row=0, column=0, sticky="w")

    subject_dropdown = ttk.Combobox(
        filter_frame,
        textvariable=subject_var,
        values=["All"] + subjects,
        state="readonly",
        width=25
    )

    subject_dropdown.grid(
        row=1, column=0,
        padx=(0, 10),
        sticky="ew"
    )

    # Location filter
    tk.Label(
        filter_frame,
        text="Location",
        bg="white",
        fg="#17263D"
    ).grid(row=0, column=1, sticky="w")

    location_dropdown = ttk.Combobox(
        filter_frame,
        textvariable=location_var,
        values=["All"] + locations,
        state="readonly",
        width=15
    )

    location_dropdown.grid(
        row=1, column=1,
        padx=(0, 10),
        sticky="ew"
    )

    # Date filter
    tk.Label(
        filter_frame,
        text="Date (DD-MM-YYYY)",
        bg="white",
        fg="#17263D"
    ).grid(row=0, column=2, sticky="w")

    date_entry = ttk.Entry(
        filter_frame,
        textvariable=date_var,
        width=18
    )

    date_entry.grid(
        row=1, column=2,
        sticky="ew"
    )

    for column in range(3):
        filter_frame.grid_columnconfigure(column, weight=1)

    # Record counter
    record_count = tk.Label(
        page_content,
        font=("Arial", 12),
        bg="#F5F7FB",
        fg="#64748B"
    )

    record_count.pack(anchor="w", pady=(0, 10))

    # Create table container
    table_frame = tk.Frame(
        page_content,
        bg="white"
    )

    table_frame.pack(fill="both", expand=True)

    # Define table columns
    columns = (
        "date",
        "study_hours",
        "subject",
        "productivity",
        "study_location",
        "study_status",
        "sleep_hours"
    )

    # Create the table
    tree = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings"
    )

    # Configure column headings
    tree.heading("date", text="Date")
    tree.heading("study_hours", text="Study Hours")
    tree.heading("subject", text="Subject")
    tree.heading("productivity", text="Productivity")
    tree.heading("study_location", text="Location")
    tree.heading("study_status", text="Status")
    tree.heading("sleep_hours", text="Sleep Hours")

    # Configure column widths
    tree.column("date", width=100, anchor="center")
    tree.column("study_hours", width=90, anchor="center")
    tree.column("subject", width=220, anchor="w")
    tree.column("productivity", width=100, anchor="center")
    tree.column("study_location", width=100, anchor="center")
    tree.column("study_status", width=70, anchor="center")
    tree.column("sleep_hours", width=90, anchor="center")

    # Update the records displayed in the table
    # Study Records display: replace table rows with the supplied records and update the record count.
    def update_table(new_records):

        # Remove existing rows
        for item in tree.get_children():
            tree.delete(item)

        # Insert matching records
        for record in new_records:

            values = [
                "-" if value is None else value
                for value in record
            ]

            tree.insert("", "end", values=values)

        # Update record counter
        record_count.config(
            text=f"Showing {len(new_records)} of {len(records)} records"
        )

    # Apply selected filters
    # Search callback: validate the date, retrieve matching database records, and refresh the table.
    def apply_filters():

        subject = subject_var.get()
        location = location_var.get()
        date = date_var.get().strip()

        # Validate date format
        if date:
            try:
                parsed_date = datetime.strptime(date, "%d-%m-%Y")
                date = parsed_date.strftime("%d-%m-%Y")

            except ValueError:
                messagebox.showwarning(
                    "Invalid Date",
                    "Please enter a valid date in DD-MM-YYYY format."
                )
                return

        try:
            filtered_records = get_study_records(
                subject,
                location,
                date
            )

            update_table(filtered_records)

        except (sqlite3.Error, FileNotFoundError) as error:
            messagebox.showerror("Database Error", str(error))

    # Reset all filters
    # Reset callback: clear the selected filters and display all records again.
    def reset_filters():

        subject_var.set("All")
        location_var.set("All")
        date_var.set("")

        apply_filters()

    # Search button
    search_button = ttk.Button(
        filter_frame,
        text="Search",
        command=apply_filters
    )

    search_button.grid(
        row=2, column=0,
        sticky="w",
        pady=(15, 0)
    )

    # Reset button
    reset_button = ttk.Button(
        filter_frame,
        text="Reset Filters",
        command=reset_filters
    )

    reset_button.grid(
        row=2, column=1,
        sticky="w",
        pady=(15, 0)
    )

    # Allow searching by pressing Enter
    date_entry.bind(
        "<Return>",
        lambda event: apply_filters()
    )

    # Create scrollbars
    vertical_scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=tree.yview
    )

    horizontal_scrollbar = ttk.Scrollbar(
        table_frame,
        orient="horizontal",
        command=tree.xview
    )

    tree.configure(
        yscrollcommand=vertical_scrollbar.set,
        xscrollcommand=horizontal_scrollbar.set
    )

    # Position table and scrollbars
    tree.grid(row=0, column=0, sticky="nsew")

    vertical_scrollbar.grid(
        row=0, column=1, sticky="ns"
    )

    horizontal_scrollbar.grid(
        row=1, column=0, sticky="ew"
    )

    table_frame.grid_rowconfigure(0, weight=1)
    table_frame.grid_columnconfigure(0, weight=1)

    # Display all records initially
    update_table(records)

    # Delete the selected study record
    # Delete callback: confirm the selection, remove it from both storage files, and refresh this page.
    def delete_selected_record():

        selected_items = tree.selection()

        # Check that a record is selected
        if not selected_items:
            messagebox.showwarning(
                "No Selection",
                "Please select a record to delete."
            )
            return

        # Allow only one record at a time
        if len(selected_items) != 1:
            messagebox.showwarning(
                "Multiple Records",
                "Please select only one record."
            )
            return

        # Retrieve selected record values
        values = tree.item(
            selected_items[0],
            "values"
        )

        # Ask the user to confirm deletion
        confirmed = messagebox.askyesno(
            "Confirm Deletion",
            "Are you sure you want to delete "
            "this record from both SQLite and CSV?"
        )

        if not confirmed:
            return

        try:

            # Convert displayed values to original types
            record = (
                values[0],
                float(values[1]),
                None if values[2] in ("", "-", "None") else values[2],
                None if values[3] in ("", "-", "None") else int(values[3]),
                None if values[4] in ("", "-", "None") else values[4],
                values[5],
                float(values[6])
            )

            # Delete record from both files
            delete_record_from_storage(record)

        except (ValueError, sqlite3.Error, OSError, csv.Error) as error:

            messagebox.showerror(
                "Deletion Error",
                str(error)
            )

            return

        # Display successful confirmation
        messagebox.showinfo(
            "Record Deleted",
            "The selected record has been successfully "
            "deleted from SQLite and CSV."
        )

        # Refresh the Study Records page
        show_page("Study Records")

    # Delete Record button
    delete_button = ttk.Button(
        page_content,
        text="Delete Selected Record",
        command=delete_selected_record
    )

    delete_button.pack(
        anchor="e",
        pady=(10, 0)
    )

# Change the current page
# Earlier navigation definition: a later show_page() definition below replaces this version before the event loop starts.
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

    elif page_name == "Study Records":
        show_study_records()

    elif page_name == "SQL Queries":
        show_sql_queries()

# Load and prepare data for analytics
# Analytics data: load SQLite records into Pandas DataFrames for all records, study sessions, and daily summaries.
def load_analytics_data():

    connection = get_connection()

    try:
        df = pd.read_sql_query(
            "select * from study_tracker",
            connection
        )

    finally:
        connection.close()

    # Convert dates to datetime
    df["date"] = pd.to_datetime(
        df["date"],
        format="%d-%m-%Y"
    )

    # Keep only actual study sessions
    study_df = df[
        df["study_status"] == "Yes"
    ].copy()

    # Group records by date
    daily_df = df.groupby("date").agg(
        study_hours=("study_hours", "sum"),
        sleep_hours=("sleep_hours", "mean"),
        productivity=("productivity", "mean")
    ).reset_index()

    return df, study_df, daily_df

# Available analytics options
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

# Generate the selected analysis
# Analytics calculation: use DataFrames to build the selected Matplotlib chart and its written summary.
def generate_analysis(analysis_name):

    df, study_df, daily_df = load_analytics_data()

    figure = Figure(
        figsize=(8, 3.5),
        dpi=100,
        facecolor="white"
    )

    ax = figure.add_subplot(111)

    chart_color = "#527FB5"

    summary = ""

    # Handle an empty dataset
    if df.empty:
        ax.text(
            0.5, 0.5,
            "No data available",
            ha="center",
            va="center"
        )

        return figure, "No records available for analysis."

    # Analyses that require study sessions
    study_analyses = [
        "Study Hours by Subject",
        "Productivity by Location",
        "Study Duration Distribution",
        "Sleep vs Productivity"
    ]

    if study_df.empty and analysis_name in study_analyses:
        ax.text(
            0.5, 0.5,
            "No study sessions available",
            ha="center",
            va="center"
        )

        return figure, "No study sessions available."

    # 1. Study Hours by Subject
    if analysis_name == "Study Hours by Subject":

        result = study_df.groupby(
            "subject"
        )["study_hours"].sum().sort_values(
            ascending=False
        )

        ax.barh(
            result.index,
            result.values,
            color=chart_color
        )

        ax.invert_yaxis()
        ax.set_xlabel("Study Hours")

        summary = (
            f"Total study hours: {result.sum():.2f}\n"
            f"Most studied subject: {result.idxmax()}\n"
            f"Highest total: {result.max():.2f} hours"
        )

    # 2. Productivity by Location
    elif analysis_name == "Productivity by Location":

        result = study_df.groupby(
            "study_location"
        )["productivity"].mean().sort_values(
            ascending=False
        )

        counts = study_df.groupby(
            "study_location"
        ).size()

        ax.bar(
            result.index,
            result.values,
            color=chart_color
        )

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

        ax.plot(
            result["date"],
            result["study_hours"],
            marker="o",
            markersize=3,
            color=chart_color
        )

        ax.set_xlabel("Date")
        ax.set_ylabel("Study Hours")

        figure.autofmt_xdate()

        summary = (
            f"Recorded days: {len(result)}\n"
            f"Average daily study hours: "
            f"{result['study_hours'].mean():.2f}\n"
            f"Maximum daily study hours: "
            f"{result['study_hours'].max():.2f}"
        )

    # 4. Study Duration Distribution
    elif analysis_name == "Study Duration Distribution":

        result = study_df["study_hours"]

        ax.hist(
            result,
            bins=10,
            color=chart_color,
            edgecolor="white"
        )

        ax.set_xlabel("Session Duration (Hours)")
        ax.set_ylabel("Frequency")

        summary = (
            f"Average session duration: {result.mean():.2f} hours\n"
            f"Median duration: {result.median():.2f} hours\n"
            f"Shortest session: {result.min():.2f} hours\n"
            f"Longest session: {result.max():.2f} hours"
        )

    # 5. Sleep vs Productivity
    elif analysis_name == "Sleep vs Productivity":

        result = daily_df.dropna(
            subset=["sleep_hours", "productivity"]
        )

        correlation = result["sleep_hours"].corr(
            result["productivity"]
        )

        ax.scatter(
            result["sleep_hours"],
            result["productivity"],
            color=chart_color,
            alpha=0.7
        )

        ax.set_xlabel("Sleep Hours")
        ax.set_ylabel("Average Daily Productivity")

        correlation_text = (
            f"{correlation:.3f}"
            if pd.notna(correlation)
            else "Not available"
        )

        summary = (
            f"Pearson correlation: {correlation_text}\n"
            f"Recorded study days: {len(result)}\n"
            "Correlation does not imply causation."
        )

    # 6. Sleep vs Study Hours
    elif analysis_name == "Sleep vs Study Hours":

        result = daily_df.dropna(
            subset=["sleep_hours", "study_hours"]
        )

        correlation = result["sleep_hours"].corr(
            result["study_hours"]
        )

        ax.scatter(
            result["sleep_hours"],
            result["study_hours"],
            color=chart_color,
            alpha=0.7
        )

        ax.set_xlabel("Sleep Hours")
        ax.set_ylabel("Daily Study Hours")

        correlation_text = (
            f"{correlation:.3f}"
            if pd.notna(correlation)
            else "Not available"
        )

        summary = (
            f"Pearson correlation: {correlation_text}\n"
            f"Recorded days: {len(result)}\n"
            "Includes recorded non-study days."
        )

    # 7. Weekly Study Patterns
    elif analysis_name == "Weekly Study Patterns":

        daily_df["weekday"] = daily_df["date"].dt.day_name()

        weekdays = [
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
            "Saturday",
            "Sunday"
        ]

        result = daily_df.groupby(
            "weekday"
        )["study_hours"].mean().reindex(weekdays)

        ax.bar(
            result.index,
            result.values,
            color=chart_color
        )

        ax.tick_params(
            axis="x",
            rotation=30
        )

        ax.set_ylabel("Average Study Hours")

        summary = (
            f"Most studied weekday: {result.idxmax()}\n"
            f"Highest daily average: {result.max():.2f} hours\n"
            "Calculated using recorded days."
        )

    # 8. Daily Sleep Distribution
    elif analysis_name == "Daily Sleep Distribution":

        result = daily_df["sleep_hours"].dropna()

        ax.hist(
            result,
            bins=10,
            color=chart_color,
            edgecolor="white"
        )

        ax.axvline(
            result.mean(),
            color="red",
            linestyle="--",
            label=f"Mean: {result.mean():.2f} h"
        )

        ax.legend()

        ax.set_xlabel("Sleep Hours")
        ax.set_ylabel("Frequency")

        summary = (
            f"Average daily sleep: {result.mean():.2f} hours\n"
            f"Median sleep: {result.median():.2f} hours\n"
            f"Minimum sleep: {result.min():.2f} hours\n"
            f"Maximum sleep: {result.max():.2f} hours"
        )

    # General chart styling
    ax.set_title(
        analysis_name,
        fontsize=14,
        fontweight="bold"
    )

    ax.grid(alpha=0.2)
    ax.set_axisbelow(True)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    figure.tight_layout()

    return figure, summary

# Display the Analytics page
# Analytics page: provide an analysis selector, an embedded chart, and a statistical summary.
def show_analytics():

    # Page subtitle
    subtitle = tk.Label(
        page_content,
        font=("Arial", 13),
        bg="#F5F7FB",
        fg="#64748B"
    )

    subtitle.pack(anchor="w", pady=(0, 15))

    # Analysis selection container
    selection_frame = tk.Frame(
        page_content,
        bg="white",
        padx=15,
        pady=15
    )

    selection_frame.pack(
        fill="x",
        pady=(0, 15)
    )

    # Selection label
    tk.Label(
        selection_frame,
        text="Select an analysis",
        font=("Arial", 12, "bold"),
        bg="white",
        fg="#17263D"
    ).pack(anchor="w")

    # Store selected analysis
    analysis_var = tk.StringVar(
        value=ANALYSIS_OPTIONS[0]
    )

    # Analysis dropdown
    analysis_dropdown = ttk.Combobox(
        selection_frame,
        textvariable=analysis_var,
        values=ANALYSIS_OPTIONS,
        state="readonly"
    )

    analysis_dropdown.pack(
        fill="x",
        pady=(10, 10)
    )

    # Statistical summary container
    summary_frame = tk.Frame(
        page_content,
        bg="white",
        padx=15,
        pady=10
    )

    summary_frame.pack(
        side="bottom",
        fill="x",
        pady=(10, 0)
    )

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

    summary_label.pack(
        anchor="w",
        pady=(8, 0)
    )

    # Chart container
    chart_frame = tk.Frame(
        page_content,
        bg="white"
    )

    chart_frame.pack(
        fill="both",
        expand=True
    )

    # Display the selected analysis
    # Generate Chart callback: calculate the selected analysis and replace the chart and summary in the GUI.
    def display_analysis():

        try:
            figure, summary = generate_analysis(
                analysis_var.get()
            )

        except (
            sqlite3.Error,
            FileNotFoundError,
            ValueError,
            pd.errors.DatabaseError
        ) as error:

            messagebox.showerror(
                "Analysis Error",
                str(error)
            )

            return

        # Remove previous chart
        for widget in chart_frame.winfo_children():
            widget.destroy()

        # Embed new chart
        canvas = FigureCanvasTkAgg(
            figure,
            master=chart_frame
        )

        canvas.draw()

        canvas.get_tk_widget().pack(
            fill="both",
            expand=True
        )

        # Update statistical summary
        summary_label.config(text=summary)

    # Generate Chart button
    generate_button = ttk.Button(
        selection_frame,
        text="Generate Chart",
        command=display_analysis
    )

    generate_button.pack(anchor="w")

    # Display first analysis automatically
    display_analysis()

# Change the current page
# Earlier navigation definition: a later show_page() definition below replaces this version before the event loop starts.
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

    elif page_name == "Study Records":
        show_study_records()

    elif page_name == "SQL Queries":
        show_sql_queries()

    elif page_name == "Analytics":
        show_analytics()

# Validate a new study record
# Add Record validation: check today's form inputs and return a record with the correct Python data types.
def validate_record(
    date,
    status,
    subject,
    hours,
    productivity,
    location,
    sleep
):

    # Validate today's date
    today = datetime.now().strftime("%d-%m-%Y")

    if date != today:
        raise ValueError("The record must be for today's date.")

    # Validate study status
    if status not in ["Yes", "No"]:
        raise ValueError("Study status must be Yes or No.")

    # Validate sleep hours
    try:
        sleep = float(sleep)

    except ValueError:
        raise ValueError("Sleep hours must be a number.")

    if not math.isfinite(sleep) or not 0 <= sleep <= 24:
        raise ValueError(
            "Sleep hours must be between 0 and 24."
        )

    # Validate actual study sessions
    if status == "Yes":

        # Validate subject
        if not subject.strip():
            raise ValueError("Please select a subject.")

        # Validate study hours
        try:
            hours = float(hours)

        except ValueError:
            raise ValueError("Study hours must be a number.")

        if not math.isfinite(hours) or not 0 < hours <= 24:
            raise ValueError(
                "Study hours must be greater than 0 "
                "and no more than 24."
            )

        # Validate productivity
        try:
            productivity = int(productivity)

        except ValueError:
            raise ValueError(
                "Please select a productivity rating."
            )

        if not 1 <= productivity <= 5:
            raise ValueError(
                "Productivity must be between 1 and 5."
            )

        # Validate study location
        if not location.strip():
            raise ValueError("Please select a study location.")

    else:

        # Non-study day
        hours = 0.0
        subject = None
        productivity = None
        location = None

    # Return validated record
    return (
        date,
        hours,
        subject,
        productivity,
        location,
        status,
        sleep
    )

# Check consistency with existing database records
# Add Record validation: compare with today's existing records to keep sleep, status, and total hours consistent.
def validate_daily_consistency(record):

    date, hours, subject, productivity, location, status, sleep = record

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            select study_hours,
                   study_status,
                   sleep_hours
            from study_tracker
            where date = ?
        """, (date,))

        existing_records = cursor.fetchall()

    finally:
        connection.close()

    # No existing records for today
    if not existing_records:
        return

    # Check study status consistency
    for existing_hours, existing_status, existing_sleep in existing_records:

        if existing_status != status:
            raise ValueError(
                "This date already contains a record "
                "with a different study status."
            )

        # Check sleep consistency
        if not math.isclose(
            existing_sleep,
            sleep,
            rel_tol=0,
            abs_tol=0.000001
        ):
            raise ValueError(
                f"Today's sleep hours must match "
                f"the existing value: {existing_sleep}."
            )

    # Prevent duplicate non-study days
    if status == "No":
        raise ValueError(
            "A non-study record already exists for today."
        )

    # Calculate total daily study hours
    total_hours = sum(
        row[0] for row in existing_records
    )

    if total_hours + hours > 24:
        raise ValueError(
            "Total study hours for one day "
            "cannot exceed 24 hours."
        )

# Save a validated record to SQLite and CSV
# Add Record storage: insert into SQLite and append to CSV, attempting to undo both changes if saving fails.
def save_record_to_storage(record):

    # Check that the CSV file exists
    if not CSV_PATH.is_file():
        raise FileNotFoundError(
            "Study tracker CSV file not found."
        )

    # Check the CSV column order
    expected_header = [
        "date",
        "study_hours",
        "subject",
        "productivity(1-5)",
        "study_location",
        "study_status",
        "sleep_hours"
    ]

    with open(
        CSV_PATH,
        "r",
        newline="",
        encoding="utf-8-sig"
    ) as csv_file:

        reader = csv.reader(csv_file)
        header = next(reader, [])

        if header != expected_header:
            raise ValueError(
                "CSV column names or order do not match."
            )

    # Remember the original CSV file size
    original_size = CSV_PATH.stat().st_size

    # Connect to SQLite
    connection = get_connection()

    csv_modified = False

    try:

        cursor = connection.cursor()

        # Insert the record into SQLite
        cursor.execute("""
            insert into study_tracker (
                date,
                study_hours,
                subject,
                productivity,
                study_location,
                study_status,
                sleep_hours
            )
            values (?, ?, ?, ?, ?, ?, ?)
        """, record)

        # Append the record to the CSV file
        with open(
            CSV_PATH,
            "a+",
            newline="",
            encoding="utf-8"
        ) as csv_file:

            csv_modified = True

            # Ensure the new record starts on a new line
            if original_size > 0:

                with open(CSV_PATH, "rb") as binary_file:
                    binary_file.seek(-1, 2)
                    last_character = binary_file.read(1)

                if last_character not in (b"\n", b"\r"):
                    csv_file.write("\n")

            writer = csv.writer(csv_file)
            writer.writerow(record)

        # Permanently save database changes
        connection.commit()

    except Exception:

        # Cancel database changes
        connection.rollback()

        # Restore CSV if saving failed
        if csv_modified:
            with open(CSV_PATH, "r+b") as csv_file:
                csv_file.truncate(original_size)

        raise

    finally:
        connection.close()

# Display the Add Record page
# Add Record page: display today's entry form and connect its controls to validation and saving.
def show_add_record():

    # Page subtitle
    subtitle = tk.Label(
        page_content,
        font=("Arial", 13),
        bg="#F5F7FB",
        fg="#64748B"
    )

    subtitle.pack(anchor="w", pady=(0, 15))

    # Retrieve existing subjects and locations
    try:
        records = get_study_records()

    except (sqlite3.Error, FileNotFoundError) as error:
        messagebox.showerror("Database Error", str(error))
        return

    subjects = sorted({
        record[2] for record in records
        if record[2]
    })

    locations = sorted({
        record[4] for record in records
        if record[4]
    })

    # Form variables
    date_var = tk.StringVar(
        value=datetime.now().strftime("%d-%m-%Y")
    )

    status_var = tk.StringVar(value="Yes")
    subject_var = tk.StringVar()
    hours_var = tk.StringVar()
    productivity_var = tk.StringVar()
    location_var = tk.StringVar()
    sleep_var = tk.StringVar()

    # Create form container
    form_frame = tk.Frame(
        page_content,
        bg="white",
        padx=25,
        pady=20
    )

    form_frame.pack(fill="both", expand=True)

    form_frame.grid_columnconfigure(1, weight=1)

    # Function to create field labels
    def create_label(text, row):

        tk.Label(
            form_frame,
            text=text,
            font=("Arial", 12),
            bg="white",
            fg="#17263D"
        ).grid(
            row=row,
            column=0,
            sticky="w",
            padx=(0, 20),
            pady=10
        )

    # Date
    create_label("Date", 0)

    date_entry = ttk.Entry(
        form_frame,
        textvariable=date_var,
        state="readonly"
    )

    date_entry.grid(
        row=0,
        column=1,
        sticky="ew",
        pady=10
    )

    # Study status
    create_label("Did you study today?", 1)

    status_frame = tk.Frame(
        form_frame,
        bg="white"
    )

    status_frame.grid(
        row=1,
        column=1,
        sticky="w"
    )

    ttk.Radiobutton(
        status_frame,
        text="Yes",
        variable=status_var,
        value="Yes"
    ).pack(side="left", padx=(0, 20))

    ttk.Radiobutton(
        status_frame,
        text="No",
        variable=status_var,
        value="No"
    ).pack(side="left")

    # Subject
    create_label("Subject", 2)

    subject_dropdown = ttk.Combobox(
        form_frame,
        textvariable=subject_var,
        values=subjects,
        state="readonly"
    )

    subject_dropdown.grid(
        row=2,
        column=1,
        sticky="ew",
        pady=10
    )

    # Study hours
    create_label("Study Hours", 3)

    hours_entry = ttk.Entry(
        form_frame,
        textvariable=hours_var
    )

    hours_entry.grid(
        row=3,
        column=1,
        sticky="ew",
        pady=10
    )

    # Productivity
    create_label("Productivity (1-5)", 4)

    productivity_dropdown = ttk.Combobox(
        form_frame,
        textvariable=productivity_var,
        values=[1, 2, 3, 4, 5],
        state="readonly"
    )

    productivity_dropdown.grid(
        row=4,
        column=1,
        sticky="ew",
        pady=10
    )

    # Study location
    create_label("Study Location", 5)

    location_dropdown = ttk.Combobox(
        form_frame,
        textvariable=location_var,
        values=locations,
        state="readonly"
    )

    location_dropdown.grid(
        row=5,
        column=1,
        sticky="ew",
        pady=10
    )

    # Sleep hours
    create_label("Sleep Hours", 6)

    sleep_entry = ttk.Entry(
        form_frame,
        textvariable=sleep_var
    )

    sleep_entry.grid(
        row=6,
        column=1,
        sticky="ew",
        pady=10
    )

    # Enable or disable study-related fields
    # Add Record interaction: disable study fields for a non-study day and enable them for a study session.
    def update_form(*args):

        if status_var.get() == "No":

            subject_var.set("")
            hours_var.set("0")
            productivity_var.set("")
            location_var.set("")

            subject_dropdown.config(state="disabled")
            hours_entry.config(state="disabled")
            productivity_dropdown.config(state="disabled")
            location_dropdown.config(state="disabled")

        else:

            subject_dropdown.config(state="readonly")
            hours_entry.config(state="normal")
            productivity_dropdown.config(state="readonly")
            location_dropdown.config(state="readonly")

            if hours_var.get() == "0":
                hours_var.set("")

    # Detect changes in study status
    status_var.trace_add("write", update_form)

    # Clear all form fields
    # Clear Form callback: reset the input fields and restore today's date.
    def clear_form():

        status_var.set("Yes")
        subject_var.set("")
        hours_var.set("")
        productivity_var.set("")
        location_var.set("")
        sleep_var.set("")

        date_var.set(
            datetime.now().strftime("%d-%m-%Y")
        )

    
        # Validate and permanently save the record
    # Save Record callback: validate inputs, check daily consistency, save to SQLite and CSV, then open the Dashboard.
    def save_record():

        try:

            # Validate form values
            record = validate_record(
                date_var.get(),
                status_var.get(),
                subject_var.get(),
                hours_var.get(),
                productivity_var.get(),
                location_var.get(),
                sleep_var.get()
            )

            # Check daily consistency
            validate_daily_consistency(record)

            # Save to SQLite and CSV
            save_record_to_storage(record)

        except ValueError as error:

            messagebox.showwarning(
                "Invalid Record",
                str(error)
            )

            return

        except (sqlite3.Error, OSError, csv.Error) as error:

            messagebox.showerror(
                "Saving Error",
                str(error)
            )

            return

        # Display successful confirmation
        messagebox.showinfo(
            "Record Saved",
            "The record has been successfully saved "
            "to SQLite and CSV."
        )

        # Automatically display updated Dashboard
        show_page("Dashboard")

    # Button container
    button_frame = tk.Frame(
        form_frame,
        bg="white"
    )

    button_frame.grid(
        row=7,
        column=1,
        sticky="w",
        pady=(20, 0)
    )

    # Save Record button
    ttk.Button(
        button_frame,
        text="Save Record",
        command=save_record
    ).pack(side="left", padx=(0, 15))

    # Clear Form button
    ttk.Button(
        button_frame,
        text="Clear Form",
        command=clear_form
    ).pack(side="left")

# Change the current page
# Page navigation: clear the previous widgets and display the selected page; this final definition is used by the running GUI.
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

    elif page_name == "Study Records":
        show_study_records()

    elif page_name == "SQL Queries":
        show_sql_queries()

    elif page_name == "Analytics":
        show_analytics()

    elif page_name == "Add Record":
        show_add_record()

# Display Dashboard by default
show_page("Dashboard")

# Start the application
root.mainloop()