# Create the window and switch between pages.
#
# Shared display helpers -> gui_pages/widgets.py
# Database connection   -> gui_pages/storage.py
import sqlite3
import tkinter as tk
from tkinter import messagebox
import pandas as pd

from gui_pages.dashboard import show_dashboard
from gui_pages.records import show_study_records
from gui_pages.sql_queries import show_sql_queries
from gui_pages.analytics import show_analytics
from gui_pages.add_record import show_add_record

def show_page(page_name):
    # Switch the selected sidebar item and rebuild the requested page.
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
    try:
        if page_name == "Dashboard":
            show_dashboard(page_content)
        elif page_name == "Study Records":
            show_study_records(page_content, show_page)
        elif page_name == "SQL Queries":
            show_sql_queries(page_content)
        elif page_name == "Analytics":
            show_analytics(page_content)
        elif page_name == "Add Record":
            show_add_record(page_content, show_page)
    except (sqlite3.Error, OSError, ValueError, pd.errors.DatabaseError) as error:
        messagebox.showerror("Page Error", str(error))


def create_nav_button(text):
    # Create a sidebar label and bind its mouse events to navigation and colours.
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
    def on_click(event):
        show_page(text)

    button.bind("<Button-1>", on_click)
    # Change colour when the mouse enters
    def on_enter(event):
        button.config(bg="#34557D")

    button.bind("<Enter>", on_enter)
    # Restore colour when the mouse leaves
    def on_leave(event):
        if page_title.cget("text") == text:
            button.config(bg="#34557D")
        else:
            button.config(bg="#17263D")
    button.bind("<Leave>", on_leave)


def main():
    # Create the main window and sidebar, then start the Tkinter event loop.
    global root, sidebar, page_title, page_content, nav_buttons
    # Create the main application window
    root = tk.Tk()
    # Window settings
    root.title("Personal Study Tracker")
    root.geometry("1100x700")
    root.minsize(900, 600)
    root.configure(bg="#F5F7FB")
    # Create the sidebar
    sidebar = tk.Frame(root, bg="#17263D", width=220)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)
    # Create the main content area
    main_content = tk.Frame(root, bg="#F5F7FB")
    main_content.pack(side="right", fill="both", expand=True)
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
    page_content = tk.Frame(main_content, bg="#F5F7FB")
    page_content.pack(fill="both", expand=True, padx=30, pady=(0, 30))
    # Store navigation buttons
    nav_buttons = {}
    # Create one sidebar control for each page.
    for name in ["Dashboard", "Study Records", "SQL Queries", "Analytics", "Add Record"]:
        create_nav_button(name)
    tk.Label(sidebar, text="Personal Study Tracker\nPython & SQLite",
             font=("Arial", 10), bg="#17263D", fg="#A9BBD2").pack(side="bottom", pady=20)
    show_page("Dashboard")
    root.mainloop()


if __name__ == "__main__":
    main()
