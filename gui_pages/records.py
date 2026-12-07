"""STUDY RECORDS: SQL retrieval, table, Search, Reset, and Delete.

Where do rows come from? -> get_study_records()
Where are filters and the table created? -> show_study_records()
What runs when Search/Reset/Delete is clicked? -> nested callback functions
Where is a record deleted from both files? -> delete_record_from_storage()
"""
import csv
import sqlite3
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk
from .storage import CSV_PATH, get_connection
from .widgets import create_table, fill_table


# ====================================================================
# 1. DATA — SQL filters and storage operations
# ====================================================================

def get_study_records(subject="All", location="All", date=""):
    """Build optional SQL filters and return chronologically sorted record tuples."""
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


def delete_record_from_storage(record):
    """Delete one matching SQLite/CSV record; restore CSV if saving fails."""
    if not CSV_PATH.is_file():
        raise FileNotFoundError("CSV file not found.")
    # Read and back up the original CSV content
    original_content = CSV_PATH.read_bytes()
    # Read CSV records
    with open(CSV_PATH, "r", newline="", encoding="utf-8-sig") as csv_file:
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
            float(row[6]) if row[6] else None
        )
    # Find the matching CSV record
    matching_index = None
    for index, row in enumerate(rows):
        if normalise_row(row) == record:
            matching_index = index
            break
    if matching_index is None:
        raise ValueError("The selected record was not found in CSV.")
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
            raise ValueError("The selected record was not found in SQLite.")
        # Delete only the selected database row
        cursor.execute("""
            delete from study_tracker
            where rowid = ?
        """, (result[0],))
        # Update the CSV file
        csv_modified = True
        with open(CSV_PATH, "w", newline="", encoding="utf-8") as csv_file:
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


# ====================================================================
# 2. PAGE AND BUTTONS — table, filters, and callbacks
# ====================================================================

def show_study_records(page_content, on_navigate):
    # DATA: SQLite rows provide both the table and dropdown options.
    records = get_study_records()
    subjects = sorted({row[2] for row in records if row[2]})
    locations = sorted({row[4] for row in records if row[4]})
    subject_var = tk.StringVar(value="All")
    location_var = tk.StringVar(value="All")
    date_var = tk.StringVar()

    # FILTERS: StringVars hold the current choices.
    filters = tk.Frame(page_content, bg="white", padx=15, pady=15)
    filters.pack(fill="x", pady=(0, 15))
    for column, title in enumerate(["Subject", "Location", "Date (DD-MM-YYYY)"]):
        tk.Label(filters, text=title, bg="white").grid(row=0, column=column, sticky="w")
        filters.grid_columnconfigure(column, weight=1)
    ttk.Combobox(filters, textvariable=subject_var, values=["All"] + subjects,
                 state="readonly").grid(row=1, column=0, sticky="ew", padx=(0, 10))
    ttk.Combobox(filters, textvariable=location_var, values=["All"] + locations,
                 state="readonly").grid(row=1, column=1, sticky="ew", padx=(0, 10))
    date_entry = ttk.Entry(filters, textvariable=date_var)
    date_entry.grid(row=1, column=2, sticky="ew")

    # TABLE: a Treeview displays tuples from SQLite (not a DataFrame).
    counter = tk.Label(page_content, bg="#F5F7FB", fg="#64748B")
    counter.pack(anchor="w", pady=(0, 10))
    columns = ("Date", "Study Hours", "Subject", "Productivity", "Location", "Status", "Sleep Hours")
    table = create_table(page_content, columns)

    displayed_records = []

    def update_table(rows):
        displayed_records[:] = rows
        fill_table(table, columns, rows)
        table.column("Subject", width=220, anchor="w")
        counter.config(text=f"Showing {len(rows)} of {len(records)} records")

    # SEARCH: inputs -> validation -> SQL filters -> refreshed table.
    def apply_filters():
        try:
            date = date_var.get().strip()
            if date:
                date = datetime.strptime(date, "%d-%m-%Y").strftime("%d-%m-%Y")
            rows = get_study_records(subject_var.get(), location_var.get(), date)
            update_table(rows)
        except ValueError:
            messagebox.showwarning("Invalid Date", "Please enter a valid date in DD-MM-YYYY format.")
        except (sqlite3.Error, OSError) as error:
            messagebox.showerror("Database Error", str(error))

    # RESET: remove restrictions and run the same search again.
    def reset_filters():
        subject_var.set("All")
        location_var.set("All")
        date_var.set("")
        apply_filters()

    # DELETE: use the original tuple, so missing values are not lost in display conversion.
    def delete_selected_record():
        selected = table.selection()
        if len(selected) != 1:
            messagebox.showwarning("Selection", "Please select exactly one record to delete.")
            return
        if not messagebox.askyesno("Confirm Deletion", "Delete this record from SQLite and CSV?"):
            return
        index = table.index(selected[0])
        record = displayed_records[index]
        try:
            delete_record_from_storage(record)
        except (ValueError, sqlite3.Error, OSError, csv.Error) as error:
            messagebox.showerror("Deletion Error", str(error))
            return
        messagebox.showinfo("Record Deleted", "The record was deleted from SQLite and CSV.")
        on_navigate("Study Records")

    # BUTTON CONNECTIONS: no parentheses after callback names.
    ttk.Button(filters, text="Search", command=apply_filters).grid(row=2, column=0, sticky="w", pady=15)
    ttk.Button(filters, text="Reset Filters", command=reset_filters).grid(row=2, column=1, sticky="w")
    date_entry.bind("<Return>", lambda event: apply_filters())
    ttk.Button(page_content, text="Delete Selected Record",
               command=delete_selected_record).pack(anchor="e", pady=(10, 0))
    update_table(records)
