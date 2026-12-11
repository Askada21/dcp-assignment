# Display durations without changing the decimal hours used in calculations.
import math
from matplotlib.ticker import FuncFormatter


def format_duration(hours):
    if hours is None or not math.isfinite(float(hours)):
        return "-"
    total_minutes = round(float(hours) * 60)
    sign = ""
    if total_minutes < 0:
        sign = "-"
    total_minutes = abs(total_minutes)
    whole_hours = total_minutes // 60
    minutes = total_minutes % 60
    return f"{sign}{whole_hours}h {minutes:02d}m"


def format_time_axis(ax, axis):
    # Tick positions stay numeric hours; only their visible text changes.
    def tick_label(value, position):
        return format_duration(value)
    formatter = FuncFormatter(tick_label)
    if axis == "x":
        ax.xaxis.set_major_formatter(formatter)
    else:
        ax.yaxis.set_major_formatter(formatter)
