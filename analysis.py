from time_display import format_duration, format_time_axis
# Loads database records into Pandas, calculates statistics and generates the eight Matplotlib charts.
#  It groups records by date for daily statistics.
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# Connect to the SQLite database
connection = sqlite3.connect("study_tracker.db")

# Load the study tracker table into a pandas DataFrame
df = pd.read_sql("select * from study_tracker", connection)

connection.close()

# Display the first five records
print(df.head())

# Returns the number of rows and columns
print("\nDataset shape:", df.shape)

# Display column names and data types
print("\nDataFrame information:")
df.info()

# Check missing values in each column
print("\nMissing values:")
print(df.isnull().sum())

# Display descriptive statistics
print("\nDescriptive statistics:")
print(df.describe())

# Convert date column to datetime
df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")

# Sort records chronologically
df = df.sort_values("date")

# Create a DataFrame containing only study sessions
study_df = df[df["study_status"] == "Yes"].copy()

# Create a daily DataFrame
# Group by date, add study hours, and average sleep/productivity.
daily_df = df.groupby("date").agg(
    study_hours=("study_hours", "sum"),
    sleep_hours=("sleep_hours", "mean"),
    productivity=("productivity", "mean")
)
# Turn the grouped date index back into a normal DataFrame column.
daily_df = daily_df.reset_index()

print("\nStudy sessions:")
print(study_df.head())

print("\nDaily records:")
print(daily_df.head())

# Display dataset summary
print("\nDataset Summary:")
print(f"Total records: {len(df)}")
print(f"Total unique days: {len(daily_df)}")
print(f"Total study sessions: {len(study_df)}")
print(f"Total study days: {study_df['date'].nunique()}")
print(f"Total non-study days: {(daily_df['study_hours'] == 0).sum()}")

# Question 1: Which subject do I spend the most time studying?
def study_hours_by_subject(data):
    # Calculate total study hours for each subject
    subject_hours = data.groupby("subject")["study_hours"].sum()

    # Sort subjects from highest to lowest study hours
    subject_hours = subject_hours.sort_values(ascending=False)

    print("\nTotal study hours by subject:")
    print(subject_hours.round(2))

    return subject_hours

# Create a bar chart showing total study hours by subject
def plot_study_hours_by_subject(subject_hours):
    plt.figure(figsize=(10, 6))

    subject_hours.plot(kind="bar", color="steelblue")

    plt.title("Total Study Hours by Subject")
    plt.xlabel("Subject")
    plt.ylabel("Total Study Hours")

    plt.xticks(rotation=45, ha="right") #Rotates subject names to prevent overlapping
    ax = plt.gca()
    if "Hours" in ax.get_xlabel():
        format_time_axis(ax, "x")
    if "Hours" in ax.get_ylabel():
        format_time_axis(ax, "y")
    plt.tight_layout() #Prevents labels from being cut off

    plt.savefig("charts/study_hours_by_subject.png", dpi=300)
    plt.show()
subject_hours = study_hours_by_subject(study_df)
plot_study_hours_by_subject(subject_hours)

# Question 2: Where am I most productive when studying?
def productivity_by_location(data):
    # Calculate average productivity for each location
    location_productivity = data.groupby("study_location")["productivity"].mean()

    # Sort locations from highest to lowest productivity
    location_productivity = location_productivity.sort_values(ascending=False)

    print("\nAverage productivity by study location:")
    print(location_productivity.round(2))

    # Count study sessions for each location
    print("\nNumber of study sessions by location:")
    print(data["study_location"].value_counts())

    return location_productivity

# Create a bar chart showing average productivity by location
def plot_productivity_by_location(location_productivity):
    plt.figure(figsize=(8, 5))

    location_productivity.plot(kind="bar", color="seagreen")

    plt.title("Average Productivity by Study Location")
    plt.xlabel("Study Location")
    plt.ylabel("Average Productivity")

    # Set the productivity scale from 0 to 5
    plt.ylim(0, 5)

    plt.xticks(rotation=0)
    ax = plt.gca()
    if "Hours" in ax.get_xlabel():
        format_time_axis(ax, "x")
    if "Hours" in ax.get_ylabel():
        format_time_axis(ax, "y")
    plt.tight_layout()

    # Save the chart
    plt.savefig("charts/productivity_by_location.png", dpi=300)
    plt.show()
location_productivity = productivity_by_location(study_df)
plot_productivity_by_location(location_productivity)

# Question 3: How does my study time change over time?
def daily_study_hours(data):
    # Select date and total daily study hours
    daily_hours = data[["date", "study_hours"]].copy()

    # Sort records chronologically
    daily_hours = daily_hours.sort_values("date")

    print("\nDaily study hours:")
    print(daily_hours)

    # Calculate average daily study hours
    average_hours = daily_hours["study_hours"].mean()

    print(f"\nAverage daily study hours: {format_duration(average_hours)}")

    # Find the day with the highest study hours
    max_day = daily_hours.loc[daily_hours["study_hours"].idxmax()]

    print(f"Most active study day: {max_day['date']:%d-%m-%Y}")
    print(f"Study hours on that day: {format_duration(max_day['study_hours'])}")

    return daily_hours

# Create a line chart showing daily study hours over time
def plot_daily_study_hours(daily_hours):
    plt.figure(figsize=(12, 6))

    plt.plot(
        daily_hours["date"],
        daily_hours["study_hours"],
        color="steelblue",
        marker="o",
        linestyle="-"
    )

    plt.title("Daily Study Hours Over Time")
    plt.xlabel("Date")
    plt.ylabel("Study Hours")

    plt.xticks(rotation=45, ha="right")
    plt.ylim(bottom=0)
    plt.grid(True, alpha=0.3)

    ax = plt.gca()
    if "Hours" in ax.get_xlabel():
        format_time_axis(ax, "x")
    if "Hours" in ax.get_ylabel():
        format_time_axis(ax, "y")
    plt.tight_layout()

    plt.savefig("charts/daily_study_hours.png", dpi=300)
    plt.show()
daily_hours = daily_study_hours(daily_df)
plot_daily_study_hours(daily_hours)

# Question 4: How long do my study sessions usually last?
def study_duration_distribution(data):
    # Select study session durations
    durations = data["study_hours"]

    print("\nStudy session duration statistics:")

    # Calculate descriptive statistics
    print(durations.describe().round(2))

    print(f"\nAverage session duration: {format_duration(durations.mean())}")
    print(f"Median session duration: {format_duration(durations.median())}")
    print(f"Shortest session: {format_duration(durations.min())}")
    print(f"Longest session: {format_duration(durations.max())}")

    return durations

# Create a histogram showing study session duration distribution
def plot_study_duration_distribution(durations):
    plt.figure(figsize=(10, 6))

    plt.hist(
        durations,
        bins=10,
        color="mediumpurple",
        edgecolor="black"
    )

    plt.title("Distribution of Study Session Durations")
    plt.xlabel("Study Session Duration (Hours)")
    plt.ylabel("Number of Study Sessions")

    plt.grid(axis="y", alpha=0.3)
    ax = plt.gca()
    if "Hours" in ax.get_xlabel():
        format_time_axis(ax, "x")
    if "Hours" in ax.get_ylabel():
        format_time_axis(ax, "y")
    plt.tight_layout()

    # Save the chart
    plt.savefig("charts/study_duration_distribution.png", dpi=300)
    plt.show()
durations = study_duration_distribution(study_df)
plot_study_duration_distribution(durations)

# Question 5: Is there a relationship between sleep and productivity?
def sleep_vs_productivity(data):
    # Select relevant columns and remove missing values
    sleep_productivity = data[
        ["sleep_hours", "productivity"]
    ].dropna()

    # Calculate correlation between sleep and productivity
    correlation = sleep_productivity["sleep_hours"].corr(
        sleep_productivity["productivity"]
    )

    print("\nSleep and productivity analysis:")
    print(f"Number of days analysed: {len(sleep_productivity)}")
    print(f"Correlation coefficient: {correlation:.3f}")

    return sleep_productivity

# Create a scatter plot showing sleep and productivity
def plot_sleep_vs_productivity(sleep_productivity):
    plt.figure(figsize=(10, 6))

    plt.scatter(
        sleep_productivity["sleep_hours"],
        sleep_productivity["productivity"],
        color="steelblue",
        alpha=0.7,
        edgecolors="black"
    )

    plt.title("Relationship Between Sleep and Productivity")
    plt.xlabel("Sleep Hours")
    plt.ylabel("Average Daily Productivity")

    plt.ylim(0, 5.5)
    plt.grid(True, alpha=0.3)
    ax = plt.gca()
    if "Hours" in ax.get_xlabel():
        format_time_axis(ax, "x")
    if "Hours" in ax.get_ylabel():
        format_time_axis(ax, "y")
    plt.tight_layout()

    # Save the chart
    plt.savefig("charts/sleep_vs_productivity.png", dpi=300)
    plt.show()
sleep_productivity = sleep_vs_productivity(daily_df)
plot_sleep_vs_productivity(sleep_productivity)

# Question 6: Is there a relationship between sleep and study hours?
def sleep_vs_study_hours(data):
    # Select relevant columns and remove missing values
    sleep_study = data[["sleep_hours", "study_hours"]].dropna()

    # Calculate correlation between sleep and study hours
    correlation = sleep_study["sleep_hours"].corr(
        sleep_study["study_hours"]
    )

    print("\nSleep and study hours analysis:")
    print(f"Number of days analysed: {len(sleep_study)}")
    print(f"Correlation coefficient: {correlation:.3f}")

    return sleep_study

# Create a scatter plot showing sleep and daily study hours
def plot_sleep_vs_study_hours(sleep_study):
    plt.figure(figsize=(10, 6))

    plt.scatter(
        sleep_study["sleep_hours"],
        sleep_study["study_hours"],
        color="darkorange",
        alpha=0.7,
        edgecolors="black"
    )

    plt.title("Relationship Between Sleep and Daily Study Hours")
    plt.xlabel("Sleep Hours")
    plt.ylabel("Daily Study Hours")

    plt.ylim(bottom=0)
    plt.grid(True, alpha=0.3)
    ax = plt.gca()
    if "Hours" in ax.get_xlabel():
        format_time_axis(ax, "x")
    if "Hours" in ax.get_ylabel():
        format_time_axis(ax, "y")
    plt.tight_layout()

    # Save the chart
    plt.savefig("charts/sleep_vs_study_hours.png", dpi=300)
    plt.show()
sleep_study = sleep_vs_study_hours(daily_df)
plot_sleep_vs_study_hours(sleep_study)

# Question 7: Which day of the week do I usually study the most?
def weekly_study_patterns(data):
    # Create a copy of the daily DataFrame
    weekly_data = data.copy()

    # Extract the day of the week from each date
    weekly_data["day_of_week"] = weekly_data["date"].dt.day_name()

    # Calculate average study hours for each weekday
    weekly_hours = weekly_data.groupby("day_of_week")["study_hours"].mean()

    # Set the correct order of weekdays
    days = [
        "Monday", "Tuesday", "Wednesday", "Thursday",
        "Friday", "Saturday", "Sunday"
    ]

    weekly_hours = weekly_hours.reindex(days)

    print("\nAverage study hours by day of the week:")
    print(weekly_hours.round(2))

    # Find the most and least active weekdays
    print(f"\nMost active weekday: {weekly_hours.idxmax()}")
    print(f"Least active weekday: {weekly_hours.idxmin()}")

    return weekly_hours

# Create a bar chart showing weekly study patterns
def plot_weekly_study_patterns(weekly_hours):
    plt.figure(figsize=(10, 6))

    weekly_hours.plot(kind="bar", color="teal")

    plt.title("Average Study Hours by Day of the Week")
    plt.xlabel("Day of the Week")
    plt.ylabel("Average Study Hours")

    plt.xticks(rotation=45, ha="right")
    plt.ylim(bottom=0)
    plt.grid(axis="y", alpha=0.3)

    ax = plt.gca()
    if "Hours" in ax.get_xlabel():
        format_time_axis(ax, "x")
    if "Hours" in ax.get_ylabel():
        format_time_axis(ax, "y")
    plt.tight_layout()

    # Save the chart
    plt.savefig("charts/weekly_study_patterns.png", dpi=300)
    plt.show()
weekly_hours = weekly_study_patterns(daily_df)
plot_weekly_study_patterns(weekly_hours)

# Question 8: How many hours do I sleep on average?
def daily_sleep_analysis(data):
    # Select sleep hours and exclude missing values
    sleep_hours = data["sleep_hours"].dropna()

    print("\nDaily sleep statistics:")
    print(sleep_hours.describe().round(2))

    print(f"\nNumber of nights recorded: {len(sleep_hours)}")
    print(f"Average sleep duration: {format_duration(sleep_hours.mean())}")
    print(f"Median sleep duration: {format_duration(sleep_hours.median())}")
    print(f"Minimum sleep duration: {format_duration(sleep_hours.min())}")
    print(f"Maximum sleep duration: {format_duration(sleep_hours.max())}")
    print(f"Standard deviation: {format_duration(sleep_hours.std())}")

    return sleep_hours

# Create a histogram showing sleep duration distribution
def plot_daily_sleep_analysis(sleep_hours):
    plt.figure(figsize=(10, 6))

    plt.hist(
        sleep_hours,
        bins=10,
        color="cornflowerblue",
        edgecolor="black"
    )

    # Add a vertical line showing average sleep duration
    plt.axvline(
        sleep_hours.mean(),
        color="red",
        linestyle="--",
        label=f"Average: {format_duration(sleep_hours.mean())}"
    )

    plt.title("Distribution of Daily Sleep Hours")
    plt.xlabel("Sleep Hours")
    plt.ylabel("Number of Nights")

    plt.legend()
    plt.grid(axis="y", alpha=0.3)
    ax = plt.gca()
    if "Hours" in ax.get_xlabel():
        format_time_axis(ax, "x")
    if "Hours" in ax.get_ylabel():
        format_time_axis(ax, "y")
    plt.tight_layout()

    # Save the chart
    plt.savefig("charts/daily_sleep_distribution.png", dpi=300)
    plt.show()
sleep_hours = daily_sleep_analysis(daily_df)
plot_daily_sleep_analysis(sleep_hours)