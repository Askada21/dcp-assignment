from time_display import format_duration
# Shared Tkinter display code: tables and embedded charts, no calculations.
import tkinter as tk
from tkinter import ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

def create_table(parent, columns):
    frame = tk.Frame(parent, bg="white")
    frame.pack(fill="both", expand=True)
    table = ttk.Treeview(frame, columns=columns, show="headings")
    vertical = ttk.Scrollbar(frame, orient="vertical", command=table.yview)
    horizontal = ttk.Scrollbar(frame, orient="horizontal", command=table.xview)
    table.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
    table.grid(row=0, column=0, sticky="nsew")
    vertical.grid(row=0, column=1, sticky="ns")
    horizontal.grid(row=1, column=0, sticky="ew")
    frame.grid_rowconfigure(0, weight=1)
    frame.grid_columnconfigure(0, weight=1)
    return table


def fill_table(table, columns, records):
    # Refresh the display; this does not change the stored database records.
    for item in table.get_children():
        table.delete(item)
    table["columns"] = columns
    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=160, anchor="center")
    for record in records:
        values = []
        for index, value in enumerate(record):
            if value is None:
                values.append("-")
            elif "hours" in columns[index].lower():
                values.append(format_duration(value))
            else:
                values.append(value)
        table.insert("", "end", values=values)


def display_chart(parent, figure):
    # FigureCanvasTkAgg connects a Matplotlib figure to a Tkinter widget.
    for widget in parent.winfo_children():
        widget.destroy()
    canvas = FigureCanvasTkAgg(figure, master=parent)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)
    parent.chart_canvas = canvas
