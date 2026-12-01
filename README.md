# Data Centric Programming Assignment 2026

**Project:** Personal Study Tracker

Name: Daria Osypova

Student Number: A00028295

[Assignment Brief](https://github.com/skooter500/dcp26-assignment/blob/main/dataset_assignment.md)

This project tracks and analyses my personal study habits using manually recorded observations. Python validates the CSV and loads it into SQLite. Pandas analyses the database, Matplotlib produces charts, and a Tkinter application provides interactive exploration and entry of today's records.

All observations are based on my own daily activities. No downloaded, scraped, AI-generated or retrospectively estimated observations are used. Missing observations are not invented later.

# Screenshots

The supplied screenshots show the five pages of the Tkinter application. They supplement the data collection evidence below.

## Dashboard

Summary cards display total study hours, session and record counts, average productivity, study days and average nightly sleep. A bar chart compares total hours by subject.

![Personal Study Tracker dashboard](images/gui/dashboard.png)

## Study Records

The records table includes subject, location and date filters, plus a control for deleting a selected record.

![Study records and filters](images/gui/study_records.png)

## SQL Queries

A predefined query compares total study hours by subject and displays its results in a table.

![SQL query selection and results](images/gui/sql_queries.png)

## Analytics

The Analytics page shows the study-hours-by-subject chart and its statistical summary. Users can select from eight analyses.

![Analytics chart and summary](images/gui/analytics.png)

## Add Record

The entry form collects today's study status, subject, study hours, productivity, location and previous-night sleep. The application validates the inputs before saving to CSV and SQLite.

![Add today's study record form](images/gui/add_record.png)

# Questions

1. Is there a relationship between sleep duration and study productivity?
2. Which subjects do I spend the most time studying?
3. Does study location relate to my productivity?

Additional questions:

- What is my average sleep duration?
- Do I study more hours after getting more sleep?
- How does my study duration vary across different days of the week?

# Data Dictionary

The original data is stored in `data/study_tracker.csv`. Each row represents one subject-specific study session, or one daily observation when no studying occurred. Numeric CSV values are stored as text and converted when loaded. Dates are stored as text in SQLite and converted to datetime values for analysis.

| Exact CSV column | Logical type | Units / allowed values | Meaning and measurement method |
|---|---|---|---|
| `date` | Date | DD-MM-YYYY | Date of the session or non-study day, entered manually for the observation. The GUI accepts today's date only; the CSV loader accepts valid historical dates. |
| `study_hours` | Float | Decimal hours, 0–24 per row | Session duration recorded in minutes and divided by 60. Must be greater than 0 for `Yes`, and 0 for `No`. |
| `subject` | String / nominal category | Subject name; blank for `No` | Subject recorded manually for each session; required for `Yes`. |
| `productivity(1-5)` | Integer / ordinal category | 1–5; blank for `No` | Productivity rated manually after the session: 1 = very low, 5 = very high; required for `Yes`. |
| `study_location` | String / nominal category | For example Home, Library, University, Study Room, Cafe; blank for `No` | Actual location recorded manually; required for `Yes`. |
| `study_status` | Binary category | `Yes` or `No` | Recorded manually according to whether studying occurred that day. `No` requires zero hours and blank subject, productivity and location. |
| `sleep_hours` | Float | Decimal hours, 0–24 | Previous night's sleep duration recorded manually and converted to decimal hours. The loader permits missing sleep as SQL `NULL`; the GUI requires a numeric value. |

The CSV field `productivity(1-5)` maps to SQLite column `productivity`. All other column names remain the same. See [data_dictionary.md](data_dictionary.md) for the full rating scale and measurement details.

## Collection and validation rules

- Record durations in decimal hours, normally rounded to a maximum of two decimal places. For example, 90 minutes is 1.50 hours. This is a recording rule; the code does not enforce decimal precision.
- Record each subject session separately. Multiple sessions can share a date.
- Repeat the same previous-night sleep duration for every session on that date. Sleep statistics count each date once.
- A `No` observation represents a whole non-study day, with zero hours and blank session fields. It does not mean an unfinished planned session.
- The loader converts empty fields to SQL `NULL`, checks dates, types, numeric ranges and row-level study-status consistency, and prints a message for rejected rows.
- The GUI also checks matching sleep and status for existing records on today's date, prevents duplicate non-study records and rejects total daily study hours above 24. The CSV loader does not perform those cross-row checks.
- Subject and location must be present for study sessions. The loader does not enforce a fixed list of category names; keep names consistent when recording data.

# Description of the project

The application explores how much time I spend studying, which subjects receive the most attention, and whether sleep and location are associated with productivity.

It uses Python, CSV, SQLite, Pandas, Matplotlib and Tkinter. Git and GitHub provide version control and a record of data collection.

# Instructions for use

## Requirements and installation

Use Python 3 with Tkinter support. SQLite is included in Python through `sqlite3`. Pandas and Matplotlib are listed in `requirements.txt`.

Clone or download the repository, open a terminal in the project folder and run:

```bash
python3 -m pip install -r requirements.txt
python3 database.py
python3 gui.py
```

Tkinter must be available in the Python installation; it is not installed by `requirements.txt`. You can check it with `python3 -m tkinter`.

## Database loading and updates

`database.py` creates `study_tracker.db` if needed and **rebuilds the table from the CSV**, deleting existing database rows before importing validated records. The database is excluded from Git, so run this script before launching a fresh clone.

After editing the CSV manually, close the GUI, run `python3 database.py`, then reopen the GUI. Records saved through the GUI update both CSV and SQLite immediately. Do not rely on records stored only in SQLite: reloading replaces them with the CSV contents.

Adding a record does not commit or push to GitHub. Review the CSV changes and commit and push genuine observations on each day of collection.

## Standalone queries and analysis

After loading the database, run:

```bash
python3 queries.py
python3 analysis.py
```

`queries.py` prints SQL summaries using `GROUP BY`, `ORDER BY`, `WHERE`, `AVG` and `COUNT`. `analysis.py` loads the SQLite table into Pandas, prints statistics and saves eight PNG charts in `charts/`. Close each chart window to continue through the analysis when using an interactive Matplotlib backend. Rerun analysis after changing the data to refresh the saved charts; update the written findings when the dataset changes.

`main.py` is an earlier summary script that prints the number of unique recorded days. It is not an interactive command-line application. Use `gui.py` for interactive exploration.

# How it works:

1. `database.py` reads and validates the CSV and inserts accepted rows into SQLite.
2. `queries.py` retrieves SQL summaries.
3. `analysis.py` loads SQLite data into Pandas and runs analysis and plotting functions.
4. `gui.py` provides five sections:

| Section | Features |
|---|---|
| Dashboard | Summary statistics and subject study hours chart |
| Study Records | Browse records, filter by subject, location or date, and delete selected records from CSV and SQLite |
| SQL Queries | Select and execute predefined queries |
| Analytics | Select from eight analyses, with charts and written summaries |
| Add Record | Enter and validate today's observation and save it to CSV and SQLite |

# Findings

These findings use the current CSV and its SQLite table, checked on **1 December 2026**. The dataset contains **65 records over 46 recorded days**, from **16 October to 30 November 2026**: **61 study sessions on 42 study days** and **4 non-study days**. Total study time is **89.39 hours**.

Daily study hours are the sum of sessions on each date. Daily productivity is the unweighted mean of that day's session ratings. Sleep is counted once per date; the repeated values are consistent in this dataset. Correlations use paired non-missing daily values. The saved charts use these same analysis definitions.

## 1. Sleep duration and productivity

Across **42 study days** with both measurements, the Pearson correlation between previous-night sleep and average daily productivity is **r = -0.104**. This indicates a very weak negative linear association: these observations show little evidence of a linear relationship between more sleep and higher productivity. Non-study days have no productivity rating and are excluded from this calculation.

![Sleep duration versus average daily productivity](charts/sleep_vs_productivity.png)

## 2. Study time by subject

**Math received the most time: 28.33 hours across 16 sessions**, followed closely by Database at 27.38 hours across 17 sessions. These are totals for the recorded period, rather than a measure of how difficult a subject is.

| Subject | Total hours | Study sessions |
|---|---|---|
| Math | 28.33 | 16 |
| Database | 27.38 | 17 |
| Data Centric Programming | 13.46 | 12 |
| Human Centered Design | 8.74 | 9 |
| Analytics for Decision Making | 7.58 | 4 |
| Web Development | 3.90 | 3 |

![Total study hours by subject](charts/study_hours_by_subject.png)

## 3. Study location and productivity

The Study Room has the highest average rating, **5.00/5**, but this comes from **only one session**. Library averages **4.11/5** across 9 sessions, compared with **4.06/5** at Home across 51 sessions. The Home and Library averages are close; these data do not establish that one location improves productivity.

| Location | Mean productivity / 5 | Study sessions |
|---|---|---|
| Study Room | 5.00 | 1 |
| Library | 4.11 | 9 |
| Home | 4.06 | 51 |

![Average productivity by location](charts/productivity_by_location.png)

## 4. Average sleep duration

Average sleep is **7.93 hours per night** (about 7 hours 56 minutes), based on **46 recorded nights**, each counted once. Recorded sleep ranges from **2.72 to 12.18 hours**. Counting every session as a separate night would give more weight to days with multiple sessions, so daily aggregation is used instead.

![Daily sleep distribution](charts/daily_sleep_distribution.png)

## 5. Sleep duration and daily study hours

Across **46 recorded days**, including the four non-study days, the Pearson correlation between sleep and total daily study time is **r = 0.232**. This is a weak positive linear association. More sleep is associated with slightly more study time in these observations, but it does not reliably predict how much studying occurs.

![Sleep versus daily study hours](charts/sleep_vs_study_hours.png)

## 6. Study patterns by weekday

Wednesday has the highest mean daily study time, **2.60 hours** across 6 recorded Wednesdays. Tuesday has the lowest, **0.90 hours** across 6 recorded Tuesdays. These averages include recorded non-study days, and each date has equal weight.

| Weekday | Mean daily study hours | Recorded days |
|---|---|---|
| Monday | 2.43 | 7 |
| Tuesday | 0.90 | 6 |
| Wednesday | 2.60 | 6 |
| Thursday | 1.26 | 6 |
| Friday | 2.32 | 7 |
| Saturday | 1.96 | 7 |
| Sunday | 1.98 | 7 |

![Average study hours by weekday](charts/weekly_study_patterns.png)

The remaining charts show changes in total daily study time and the distribution of individual session durations:

![Daily study hours over time](charts/daily_study_hours.png)

![Study session duration distribution](charts/study_duration_distribution.png)

## Limitations

The observations come from one person over a short period, so the results cannot be generalised to other students. Productivity is a subjective, self-reported ordinal rating; means and Pearson correlations are descriptive summaries of that scale. Daily productivity gives each session equal weight, regardless of duration.

Locations have very unequal sample sizes, especially the single Study Room session. Subject, workload, deadlines and other unmeasured factors may also affect productivity and study duration. Correlation does not prove causation, and a weak linear correlation does not rule out other patterns. The collection history below also has gaps in same-day commit evidence.

# Data collection evidence

## Study-session photos

These two photos document study activities represented in the dataset. Captions describe the visible materials; collection dates and links to individual CSV rows have not been inferred from the images.

| Mathematics study session | Database study session |
|:---:|:---:|
| <img src="images/data_collection/math_study.jpeg" alt="Mathematics exercises, handwritten notebook and calculator" width="260"> | <img src="images/data_collection/database_study.jpeg" alt="SQL study session showing queries and exercise instructions" width="260"> |

## Git history

The local Git history was checked on 1 December 2026 using:

```bash
git log --follow --format='%h %ad %s' --date=short -- data/study_tracker.csv
```

The first dataset commit, `4c2423e` on **19 October 2026**, includes observations dated **16–19 October**. Later commits show regular additions, and `d2cdea8` moved the dataset into `data/` on **7 November**. The sleep column was added on **20 October** (`8070863`), and the dictionary was revised during October; history does not establish that the final rules were all fixed before collection began.

Some dates were committed together: `0e4db07`, committed on **17 November**, adds observations dated **14, 15 and 16 November**. Also, `5ea57ae` on **1 December** adds the **30 November** sessions. Observation dates and commit dates therefore do not always match. The history supports ongoing work, but does **not fully satisfy the requirement to commit on every collection day**. It does not establish when those observations were originally written down.

This describes the locally available history, including the CSV's earlier filename. The live GitHub repository and push dates have not been independently verified. Existing history has not been rewritten or backdated.

# Verification

The current files were checked in a temporary copy without a pre-existing database. The loader accepted all **65 CSV records**, standalone queries ran successfully, and analysis generated all **eight charts**. The original local database also contains 65 records over 46 dates with 89.39 total study hours.

Checks of the actual GUI functions passed for record retrieval and filters, all predefined SQL queries, all eight analytics options, dashboard statistics, invalid study-hour rejection, inconsistent-sleep rejection, and saving a test row to temporary CSV and SQLite files. The test row also survived rebuilding the temporary database from its CSV. No test observations were added to the original dataset.

The five supplied GUI screenshots have also been reviewed and included above. They show the application pages and displayed results, but do not verify every button or validation path. A native Tkinter window could not launch in the automated execution environment, so direct button interaction remains to be checked manually. Dependencies were already available for these checks; a clean dependency installation was not tested.

# List of files in the project

| Files | Source |
|---|---|
| `README.md` | Project documentation using the lecturer's README structure; wording and calculated findings prepared with AI assistance |
| `data_dictionary.md` | Project collection rules and measurement definitions; wording prepared with AI assistance |
| `data/study_tracker.csv` | Manually recorded personal study observations |
| `database.py` | Existing project Python implementation: CSV validation and SQLite loading; code sources are not recorded in this README |
| `queries.py` | Existing project Python implementation: SQL summaries; code sources are not recorded in this README |
| `analysis.py` | Existing project Python implementation: Pandas analysis and Matplotlib charts; code sources are not recorded in this README |
| `gui.py` | Existing project Python implementation: Tkinter interface, exploration and record entry; code sources are not recorded in this README |
| `main.py` | Existing project Python implementation: unique-day count; code sources are not recorded in this README |
| `requirements.txt` | Project dependency list: Pandas and Matplotlib |
| `charts/*.png` | Eight charts generated by `analysis.py` from the collected dataset |
| `images/data_collection/*.jpeg` | Two original study-session photos supplied by the author |
| `images/gui/*.png` | Five application screenshots supplied by the author |
| `.gitignore` | Project configuration excluding local database, cache and editor files |
| `study_tracker.db` (generated, not committed) | Local SQLite database rebuilt from the CSV by `database.py` |

The Python-file entries describe their role without claiming that all code was independently written. Any AI help, copied code or adapted tutorials used during development should be attributed accurately before submission.

# References

- Data Centric Programming Assignment 2026 – assignment brief and README template provided by the lecturer.
- [Pandas Documentation](https://pandas.pydata.org/docs/)
- [Python Documentation](https://docs.python.org/3/)
- [Python sqlite3 Documentation](https://docs.python.org/3/library/sqlite3.html)
- [Python Tkinter Documentation](https://docs.python.org/3/library/tkinter.html)
- [Matplotlib Documentation](https://matplotlib.org/stable/)
- Lecturer README template and supplied example README: used as structural references.
- README and data dictionary wording were prepared with AI writing assistance. Findings were calculated from the existing observations; no observations were generated.

# What I am most proud of in the assignment

The main achievement of this project is bringing the full workflow together: personal observations become a CSV dataset, validated SQLite records, useful analyses and an interactive application. The dashboard makes the results easy to explore, while the Add Record form supports continuing the collection process without manually editing CSV rows.

The analysis also shows why the amount of evidence matters. For example, the Study Room has the highest average productivity, but its single session is not enough to conclude that it is the best study location.

# What I learned

This project brought together several practical skills:

- Designing a data dictionary and keeping the meaning of each field consistent.
- Converting recorded durations into decimal hours and handling missing values.
- Validating CSV records before inserting them into SQLite.
- Using SQL filtering, grouping, ordering and aggregate functions to answer questions.
- Loading database records into Pandas and writing analysis functions.
- Aggregating by date so repeated sleep measurements are counted once per night.
- Choosing line charts, bar charts, histograms and scatter plots for different questions.
- Building a Tkinter interface that reads and updates both CSV and SQLite.
- Interpreting correlations cautiously and reporting small or unequal sample sizes.
- Using Git history and genuine photos to document the collection process, including being clear about gaps in same-day commits.
