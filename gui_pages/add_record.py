# ADD RECORD: validation, daily consistency, saving, and today's form.

# Where are numbers and ranges checked? -> validate_record()
# Where are today's other records checked? -> validate_daily_consistency()
# Where is the record saved to CSV and SQLite? -> save_record_to_storage()
# Where are fields/buttons created? -> show_add_record()
import csv
import math
import sqlite3
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk
from .storage import CSV_PATH, get_connection
from .records import get_study_records


# ====================================================================
# 1. VALIDATION — Python input checks and SQL daily consistency
# ====================================================================

def validate_record(date, status, subject, hours, productivity, location, sleep):
    # Validate today's date
    # Convert form strings to numbers and reject invalid or inconsistent inputs.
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
        raise ValueError("Sleep hours must be between 0 and 24.")
    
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
            raise ValueError("Study hours must be greater than 0 " "and no more than 24.")
        
        # Validate productivity
        try:
            productivity = int(productivity)
        except ValueError:
            raise ValueError("Please select a productivity rating.")
        if not 1 <= productivity <= 5:
            raise ValueError("Productivity must be between 1 and 5.")
        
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
    return (date, hours, subject, productivity, location, status, sleep)


def validate_daily_consistency(record):
    # Compare against today's stored records before allowing a new record.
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
        if existing_sleep is None or not math.isclose(
            existing_sleep, sleep, rel_tol=0, abs_tol=0.000001
        ):
            raise ValueError(
                f"Today's sleep hours must match "
                f"the existing value: {existing_sleep}."
            )
        
    # Prevent duplicate non-study days
    if status == "No":
        raise ValueError("A non-study record already exists for today.")
    
    # Calculate total daily study hours
    total_hours = 0
    for existing_record in existing_records:
        total_hours += existing_record[0]
    if total_hours + hours > 24:
        raise ValueError("Total study hours for one day " "cannot exceed 24 hours.")


# ====================================================================
# 2. STORAGE — save to SQLite and CSV with error recovery
# ====================================================================

def save_record_to_storage(record):
    # Check that the CSV file exists
    # Insert into SQLite and append to CSV, with recovery on normal exceptions.
    if not CSV_PATH.is_file():
        raise FileNotFoundError("Study tracker CSV file not found.")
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
    with open(CSV_PATH, "r", newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.reader(csv_file)
        header = next(reader, [])
        if header != expected_header:
            raise ValueError("CSV column names or order do not match.")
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
        with open(CSV_PATH, "a+", newline="", encoding="utf-8") as csv_file:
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


# ====================================================================
# 3. PAGE — form widgets and Save/Clear callbacks
# ====================================================================

def show_add_record(page_content, on_navigate):
    # Retrieve existing subjects and locations
    # Build today's form; callbacks control fields, clear inputs, and save records.
    try:
        records = get_study_records()
    except (sqlite3.Error, FileNotFoundError) as error:
        messagebox.showerror("Database Error", str(error))
        return
    # Collect each subject and location once, then sort the dropdown options.
    subjects = []
    locations = []
    for record in records:
        subject = record[2]
        location = record[4]
        if subject and subject not in subjects:
            subjects.append(subject)
        if location and location not in locations:
            locations.append(location)
    subjects.sort()
    locations.sort()

    # INPUTS: StringVars connect each widget to the value read by Save Record.
    # Form variables
    date_var = tk.StringVar(value=datetime.now().strftime("%d-%m-%Y"))
    status_var = tk.StringVar(value="Yes")
    subject_var = tk.StringVar()
    hours_var = tk.StringVar()
    productivity_var = tk.StringVar()
    location_var = tk.StringVar()
    sleep_var = tk.StringVar()

    # FORM WIDGETS: these labels and entries are the fields visible on screen.
    # Create form container
    form_frame = tk.Frame(page_content, bg="white", padx=25, pady=20)
    form_frame.pack(fill="both", expand=True)
    form_frame.grid_columnconfigure(1, weight=1)

    # Function to create field labels
    def create_label(text, row):
        tk.Label(form_frame, text=text, font=("Arial", 12), bg="white", fg="#17263D").grid(row=row, column=0, sticky="w", padx=(0, 20), pady=10)

    # Date
    create_label("Date", 0)
    date_entry = ttk.Entry(form_frame, textvariable=date_var, state="readonly")
    date_entry.grid(row=0, column=1, sticky="ew", pady=10)

    # Study status
    create_label("Did you study today?", 1)
    status_frame = tk.Frame(form_frame, bg="white")
    status_frame.grid(row=1, column=1, sticky="w")
    ttk.Radiobutton(status_frame, text="Yes", variable=status_var, value="Yes").pack(side="left", padx=(0, 20))
    ttk.Radiobutton(status_frame, text="No", variable=status_var, value="No").pack(side="left")

    # Subject
    create_label("Subject", 2)
    subject_dropdown = ttk.Combobox(
        form_frame,
        textvariable=subject_var,
        values=subjects,
        state="readonly"
    )
    subject_dropdown.grid(row=2, column=1, sticky="ew", pady=10)

    # Study hours
    create_label("Study Hours", 3)
    hours_entry = ttk.Entry(form_frame, textvariable=hours_var)
    hours_entry.grid(row=3, column=1, sticky="ew", pady=10)

    # Productivity
    create_label("Productivity (1-5)", 4)
    productivity_dropdown = ttk.Combobox(
        form_frame,
        textvariable=productivity_var,
        values=[1, 2, 3, 4, 5],
        state="readonly"
    )
    productivity_dropdown.grid(row=4, column=1, sticky="ew", pady=10)

    # Study location
    create_label("Study Location", 5)
    location_dropdown = ttk.Combobox(
        form_frame,
        textvariable=location_var,
        values=locations,
        state="readonly"
    )
    location_dropdown.grid(row=5, column=1, sticky="ew", pady=10)

    # Sleep hours
    create_label("Sleep Hours", 6)
    sleep_entry = ttk.Entry(form_frame, textvariable=sleep_var)
    sleep_entry.grid(row=6, column=1, sticky="ew", pady=10)
    
    # STATUS CALLBACK: choosing No disables the study fields.
    # Enable or disable study-related fields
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
    def clear_form():
        status_var.set("Yes")
        subject_var.set("")
        hours_var.set("")
        productivity_var.set("")
        location_var.set("")
        sleep_var.set("")
        date_var.set(datetime.now().strftime("%d-%m-%Y"))
    # SAVE CALLBACK: inputs -> validation -> daily checks -> storage -> Dashboard.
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
            messagebox.showwarning("Invalid Record", str(error))
            return
        except (sqlite3.Error, OSError, csv.Error) as error:
            messagebox.showerror("Saving Error", str(error))
            return
        # Display successful confirmation
        messagebox.showinfo(
            "Record Saved",
            "The record has been successfully saved "
            "to SQLite and CSV."
        )
        # Automatically display updated Dashboard
        on_navigate("Dashboard")
    # Button container
    button_frame = tk.Frame(form_frame, bg="white")
    button_frame.grid(row=7, column=1, sticky="w", pady=(20, 0))
    # Save Record button
    ttk.Button(button_frame, text="Save Record", command=save_record).pack(side="left", padx=(0, 15))
    # Clear Form button
    ttk.Button(button_frame, text="Clear Form", command=clear_form).pack(side="left")
