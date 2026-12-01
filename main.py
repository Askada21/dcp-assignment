import pandas as pd

# Load the collected observations.
df = pd.read_csv("data/study_tracker.csv")

# Convert dates from DD-MM-YYYY to datetime.
df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")

# Count each date once, including dates with multiple sessions.
total_days = df["date"].nunique()

print(f"Total days recorded: {total_days}")