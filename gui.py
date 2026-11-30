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

# Display the default page
show_page("Dashboard")

# Start the application
root.mainloop()