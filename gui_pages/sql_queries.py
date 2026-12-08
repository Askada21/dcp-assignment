# SQL QUERIES: six report definitions, execution, and results table.

# Where are reports calculated? -> SQL_QUERIES contains the SQL statements
# How does Python run SQL? -> execute_sql_query()
# Where is the Run Query button? -> show_sql_queries(), nested run_query()
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk
from .storage import get_connection
from .widgets import create_table, fill_table


# 1. DATA — the six SQL reports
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


# ====================================================================
# 2. EXECUTION — Python sends SQL and receives result rows
# ====================================================================

def execute_sql_query(query_name):
    # Run the chosen predefined report and return its column names and rows.
    query = SQL_QUERIES[query_name]
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(query)
        # Retrieve column names
        columns = []
        for description in cursor.description:
            columns.append(description[0])
        # Retrieve query results
        records = cursor.fetchall()
        return columns, records
    finally:
        connection.close()


# ====================================================================
# 3. PAGE — query selector, button, and table
# ====================================================================

def show_sql_queries(page_content):
    # CONTROLS: the dropdown selects a key in the SQL_QUERIES dictionary.
    controls = tk.Frame(page_content, bg="white", padx=20, pady=20)
    controls.pack(fill="x", pady=(0, 15))
    tk.Label(controls, text="Select a query", bg="white").pack(anchor="w")
    query_var = tk.StringVar(value=list(SQL_QUERIES)[0])
    ttk.Combobox(controls, textvariable=query_var, values=list(SQL_QUERIES),
                 state="readonly").pack(fill="x", pady=10)
    title = tk.Label(page_content, text="Query Results", bg="#F5F7FB", font=("Arial", 16, "bold"))
    title.pack(anchor="w")
    counter = tk.Label(page_content, text="Select a query and click Run Query", bg="#F5F7FB")
    counter.pack(anchor="w", pady=10)
    table = create_table(page_content, [])

    # RUN QUERY: execute SQL, then use its column names and rows to fill the table.
    def run_query():
        try:
            columns, rows = execute_sql_query(query_var.get())
        except (sqlite3.Error, OSError) as error:
            messagebox.showerror("Database Error", str(error))
            return
        fill_table(table, columns, rows)
        title.config(text=query_var.get())
        counter.config(text=f"{len(rows)} results returned")

    ttk.Button(controls, text="Run Query", command=run_query).pack(anchor="w")
