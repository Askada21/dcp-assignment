import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from pathlib import Path
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime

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

# Retrieve total study hours by subject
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
def show_sql_queries():

    # Page subtitle
    subtitle = tk.Label(
        page_content,
        text="Explore your study habits using database queries",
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

# Display the Study Records page
def show_study_records():

    try:
        records = get_study_records()

    except (sqlite3.Error, FileNotFoundError) as error:
        messagebox.showerror("Database Error", str(error))
        return

    # Page subtitle
    subtitle = tk.Label(
        page_content,
        text="Explore your recorded study activity",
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

    elif page_name == "Study Records":
        show_study_records()

    elif page_name == "SQL Queries":
        show_sql_queries()

# Display Dashboard by default
show_page("Dashboard")

# Start the application
root.mainloop()