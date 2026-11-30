import tkinter as tk
from tkinter import ttk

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

# Start the application
root.mainloop()