# Data Centric Programming Assignment 2026
![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white) ![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat&logo=sqlite&logoColor=white) ![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat&logo=pandas&logoColor=white) ![Matplotlib](https://img.shields.io/badge/Matplotlib-11557C?style=flat) ![Tkinter](https://img.shields.io/badge/Tkinter-3776AB?style=flat&logo=python&logoColor=white)

**Project:** Personal Study Tracker


Name: Daria Osypova

Student Number: A00028295

[Assignment Brief](https://github.com/skooter500/dcp26-assignment/blob/main/dataset_assignment.md)

# Description of the project

This project tracks and analyses my personal study habits using manually recorded observations. Python validates the CSV and loads it into SQLite. Pandas analyses the database, Matplotlib produces charts, and a Tkinter application provides interactive exploration and entry of today's records.

All observations are based on my own daily activities. No downloaded, scraped, AI-generated or retrospectively estimated observations are used. Missing observations are not invented later.

# Application

## Video Demonstration

Watch the video demonstration to explore the main features and functionality of the Personal Study Tracker.

[![Watch on YouTube](https://img.shields.io/badge/Watch_on_YouTube-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://youtu.be/hDtat0rqWig)

The supplied screenshots show the five pages of the Tkinter application. They are interface snapshots captured on 11 December 2026 and may show earlier record counts than the latest dataset. The Findings section and saved analysis charts below use the updated dataset. The screenshots supplement the data collection evidence below.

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

The Analytics page shows weekly study patterns with study durations displayed in hours and minutes, alongside a statistical summary. Users can select from eight analyses.

![Analytics chart and summary](images/gui/analytics.png)

## Add Record

The entry form collects today's study status, subject, study hours, productivity, location and previous-night sleep. The application validates the inputs before saving to CSV and SQLite.

![Add today's study record form](images/gui/add_record.png)

# Questions

1. **Is there a relationship between sleep duration and study productivity?**
2. **Which subjects do I spend the most time studying?**
3. **Does study location relate to my productivity?**
4. **What is my average sleep duration?**
5. **Do I study more hours after getting more sleep?**
6. **How does my study duration vary across different days of the week?**
7. **How does my study time change over time?**
8. **How long do my study sessions usually last?**

# Data Dictionary

The original data is stored in `data/study_tracker.csv`. The current dataset contains **78 records and 7 columns**, checked on 11 December 2026. Each row represents one subject-specific study session, or one daily observation when no studying occurred. Numeric CSV values are stored as text and converted when loaded. Dates are stored as text in SQLite and converted to datetime values for analysis.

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
- The GUI also checks matching sleep and status for existing records on today's date, prevents duplicate non-study records and rejects total daily study hours above 24. The CSV loader also checks daily status, supplied sleep values and the 24-hour study limit, and rejects identical rows and duplicate non-study records. Rows are checked in CSV order: the first accepted record is kept, and a later conflicting row is skipped with a message. The loader does not modify the CSV.
- Subject and location must be present for study sessions. The loader does not enforce a fixed list of category names; keep names consistent when recording data.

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

`main.py` is an optional early summary script: it reads the CSV, converts dates and prints the number of unique recorded days. The application does not import or run it. Launch the application with `gui.py`; `main.py` is not required for setup or operation.

# How it works:

Time values on charts, Dashboard cards and result tables are displayed as hours and minutes (for example, `1.40` decimal hours becomes `1h 24m`). CSV storage, form inputs and calculations continue to use decimal hours; displayed durations are rounded to the nearest minute.


1. `database.py` reads and validates the CSV and inserts accepted rows into SQLite.
2. `queries.py` retrieves SQL summaries.
3. `analysis.py` loads SQLite data into Pandas and runs analysis and plotting functions.
4. `gui.py` creates the window and navigation. The five pages are implemented in `gui_pages/`, with each page's data/calculation functions and display code grouped in its own file:

| Section | Features |
|---|---|
| Dashboard | Summary statistics and subject study hours chart |
| Study Records | Browse records, filter by subject, location or date, and delete selected records from CSV and SQLite |
| SQL Queries | Select and execute predefined queries |
| Analytics | Select from eight analyses, with charts and written summaries |
| Add Record | Enter and validate today's observation and save it to CSV and SQLite |

# Findings

These findings were recalculated on **11 December 2026** from the current `data/study_tracker.csv`, validated using `database.py`. All **78 records** passed validation. The dataset has **7 columns** and covers **57 recorded days**, from **16 October 2026 to 11 December 2026**: **73 study sessions on 52 study days** and **5 non-study days**. Total study time is **116h 02m**.

Daily study hours are the sum of sessions on each date. Daily productivity is the unweighted mean of that day's session ratings. Sleep is counted once per date; repeated supplied values are consistent. Sleep is missing for **11 December 2026**, so sleep statistics use **56 recorded nights**; the missing value is not replaced with zero or estimated. Correlations use paired non-missing daily values. The eight saved charts were regenerated from this same validated dataset. Durations below are rounded to the nearest minute for display; calculations use the original decimal hours.

## 1. Study time by subject

**Math received the most time: 28h 20m across 16 sessions**, followed by Database at 27h 23m across 17 sessions. These are totals for the recorded period, rather than a measure of how difficult a subject is.

| Subject | Total study time | Study sessions |
|---|---|---|
| Math | 28h 20m | 16 |
| Database | 27h 23m | 17 |
| Analytics for Decision Making | 20h 32m | 8 |
| Data Centric Programming | 20h 32m | 16 |
| Human Centered Design | 11h 56m | 11 |
| Web Development | 7h 19m | 5 |

![Total study hours by subject](charts/study_hours_by_subject.png)

## 2. Study location and productivity

The Study Room has the highest average rating, **5.00/5**, but this comes from **only one session**. Library averages **4.00/5** across **10 sessions**, compared with **3.95/5** at Home across **62 sessions**. The Home and Library averages are close, and the sample sizes differ substantially; these data do not establish that one location improves productivity.

| Location | Mean productivity / 5 | Study sessions |
|---|---|---|
| Study Room | 5.00 | 1 |
| Library | 4.00 | 10 |
| Home | 3.95 | 62 |

![Average productivity by location](charts/productivity_by_location.png)

## 3. How does my study time change over time?

The line chart shows total study hours for each of the **57 recorded days**, adding together sessions on the same date. Daily study time ranges from **0h 00m to 5h 56m**, with an average of **2h 02m per recorded day**, including non-study days. The highest total occurs on **5 December 2026**, with **5h 56m** of studying.

There are **5 recorded non-study days**: 24 and 29 October, 15 and 16 November, and 10 December 2026. The chart shows day-to-day variation. These are recorded observations; an absent observation would not automatically count as a non-study day.

![Daily study hours over time](charts/daily_study_hours.png)

## 4. How long do my study sessions usually last?

The histogram groups the durations of **73 individual study sessions** into intervals. Taller bars represent intervals containing more sessions. Non-study days are excluded because they are not study sessions.

The average session lasts **1h 35m**, and the median is **1h 27m**. **37 of the 73 sessions** last between **1 and 2 hours**, inclusive. The shortest session is **0h 06m**, and the longest is **5h 56m**.

**5 sessions exceed 3 hours**. Longer sessions create a right-hand tail and raise the mean above the median. More than half of the sessions fall between one and two hours.

![Study session duration distribution](charts/study_duration_distribution.png)

## 5. Sleep duration and productivity

Across **51 study days** with both measurements, the correlation between previous-night sleep and average daily productivity is **r = -0.158**. This is a weak negative linear association: these observations provide little evidence that more sleep is associated with higher self-rated productivity. Non-study days have no productivity rating and are excluded; the study day with missing sleep is also excluded.

Productivity is self-rated, the observations concern one person, and other factors are not controlled. Correlation does not establish causation.

![Sleep duration versus average daily productivity](charts/sleep_vs_productivity.png)

## 6. Sleep duration and daily study hours

Across **56 recorded days with sleep measurements**, including the **5 non-study days**, the correlation between sleep and total daily study time is **r = 0.223**. This is a weak positive linear association. More sleep is associated with slightly more study time in these observations, but this does not establish that sleep causes longer studying. The date with missing sleep is excluded from this calculation.

![Sleep versus daily study hours](charts/sleep_vs_study_hours.png)

## 7. Study patterns by weekday

Monday has the highest mean daily study time, **2h 36m** across **8 recorded Mondays**. Thursday has the lowest, **1h 07m** across **8 recorded Thursdays**. These averages include recorded non-study days, and each date has equal weight. The ranking reflects the current observation period and may change as more data is collected.

| Weekday | Mean daily study time | Recorded days |
|---|---|---|
| Monday | 2h 36m | 8 |
| Tuesday | 1h 27m | 8 |
| Wednesday | 2h 28m | 8 |
| Thursday | 1h 07m | 8 |
| Friday | 1h 58m | 9 |
| Saturday | 2h 27m | 8 |
| Sunday | 2h 11m | 8 |

![Average study hours by weekday](charts/weekly_study_patterns.png)

## 8. Average sleep duration

Average sleep is **8h 02m per night**, based on **56 recorded nights**, each counted once. Median sleep is **7h 50m**, and recorded sleep ranges from **2h 43m to 12h 18m**. One date, **11 December 2026**, has no sleep measurement and is excluded.

Counting every session as a separate night would give more weight to days with multiple sessions, so daily aggregation is used instead. The minimum and maximum describe recorded observations; they are not removed merely because they are unusual.

![Daily sleep distribution](charts/daily_sleep_distribution.png)

# Data collection evidence

## Study-session photos

These two photos document study activities represented in the dataset.

| Mathematics study session | Database study session |
|:---:|:---:|
| <img src="images/data_collection/math_study.jpeg" alt="Mathematics exercises, handwritten notebook and calculator" width="260"> | <img src="images/data_collection/database_study.jpeg" alt="SQL study session showing queries and exercise instructions" width="260"> |

# List of files in the project

| Files | Source |
|---|---|
| `README.md` | Project documentation using the lecturer's README structure |
| `data_dictionary.md` | Project collection rules and measurement definitions |
| `data/study_tracker.csv` | Manually recorded personal study observations |
| `database.py` | Existing project Python implementation: CSV validation and SQLite loading|
| `queries.py` | Existing project Python implementation: SQL summaries |
| `analysis.py` | Existing project Python implementation: Pandas analysis and Matplotlib charts |
| `gui.py` | Application entry point: main window, sidebar and page navigation |
| `gui_pages/dashboard.py` | Dashboard SQL statistics, KPI cards and subject-hours chart |
| `gui_pages/records.py` | Study Records: SQL filters, table and deletion from SQLite and CSV |
| `gui_pages/sql_queries.py` | Six SQL report definitions and the query results page |
| `gui_pages/analytics.py` | Pandas DataFrames, eight analyses, Matplotlib charts and Analytics page |
| `gui_pages/add_record.py` | Input validation, daily consistency, saving and Add Record form |
| `gui_pages/widgets.py` | Shared table and embedded-chart display helpers |
| `gui_pages/storage.py` | Shared storage paths and SQLite connection |
| `gui_pages/__init__.py` | Marks the page modules as a Python package |
| `time_display.py` | Shared hours-and-minutes formatting for charts, cards and tables |
| `main.py` | Existing project Python implementation: unique-day count |
| `requirements.txt` | Project dependency list: Pandas and Matplotlib |
| `charts/*.png` | Eight charts generated by `analysis.py` from the collected dataset |
| `images/data_collection/*.jpeg` | Two original study-session photos supplied |
| `images/gui/*.png` | Five application screenshots supplied by the author |
| `.gitignore` | Project configuration excluding local database, cache and editor files |
| `study_tracker.db` | Local SQLite database rebuilt from the CSV by `database.py` |



# References

- Data Centric Programming Assignment 2026 – assignment brief and README template provided by the lecturer.
- [Pandas Documentation](https://pandas.pydata.org/docs/)
- [Python Documentation](https://docs.python.org/3/)
- [Python sqlite3 Documentation](https://docs.python.org/3/library/sqlite3.html)
- [Python Tkinter Documentation](https://docs.python.org/3/library/tkinter.html)
- [Matplotlib Documentation](https://matplotlib.org/stable/)
- Lecturer README template and supplied example README: used as structural references.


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

# Future Improvements

- **Continue daily data collection:** I plan to record my study sessions, sleep duration and non-study days every day until the end of my second year at university. This will allow me to analyse my habits across the academic year, including teaching weeks, exams and holidays. Missing observations will remain distinct from recorded non-study days.

- **Long-term analysis:** Add weekly and monthly summaries to compare total study hours, average sleep and the number of study and non-study days. Compare patterns across semesters and subjects.

- **Improve the interface design:** Develop a more consistent visual design with clearer navigation, readable fonts, improved spacing and chart colours. Adapt the layout to different window sizes.

- **Exam Score Prediction (Machine Learning):** Extend the Personal Study Tracker by creating an additional dataset (`exam_results.csv`) containing assessment dates, subjects, assessment types and actual grades. Integrate this dataset with the existing study records using SQLite and Pandas to investigate the relationship between study habits and academic performance.

  - **Data integration:** Combine study sessions and assessment results based on the subject and preparation period.
  - **Feature engineering:** Calculate total study hours, average productivity, average sleep duration, number of study days and previous assessment results.
  - **Predictive modelling:** Implement and compare machine learning regression models, such as Linear Regression and Random Forest, to predict future assessment scores.
  - **Model evaluation:** Evaluate prediction accuracy using MAE, RMSE and R² once sufficient assessment data has been collected.
  - **GUI integration:** Introduce an interactive Exam Score Predictor page where users can explore predicted grades based on their study habits.

  The long-term goal is to extend the project from descriptive analytics to predictive analytics, helping me better understand the relationship between my study habits and academic performance. All training data will be based on genuine personal observations and actual assessment results.

# AI-Powered Personal Learning Assistant

A major future improvement is to transform the Personal Study Tracker into an intelligent learning analytics platform by integrating Large Language Models (LLMs), AI agents and predictive machine learning models.

- **Conversational AI Assistant:** Integrate an AI-powered chat panel into the existing dashboard, allowing users to ask questions about their study habits, productivity, sleep patterns and academic performance using natural language.

<details>
<summary><b>AI-Powered Dashboard - Future UI Concept</b></summary>

The following mockup illustrates a potential future version of the Personal Study Tracker, featuring an integrated AI assistant alongside the existing analytics dashboard.

![AI-Powered Dashboard Concept](images/future_improvements/ai_dashboard_concept.png)

*Conceptual UI mockup illustrating planned functionality. This feature has not yet been implemented.*

</details>

- **AI Agent and Tool Calling:** Develop an AI agent capable of selecting and executing dedicated Python functions for statistical analysis, database queries, data filtering and dynamic chart generation.

- **Dynamic Dashboard Interaction:** Allow the AI assistant to interact with the application by displaying relevant visualisations, applying filters and navigating between analytical views in response to user requests.

- **Personalised Study Recommendations:** Analyse historical study patterns to provide data-driven recommendations regarding study duration, location, subject prioritisation and productivity.

- **Intelligent Study Planner:** Generate personalised study schedules based on upcoming assessments, academic deadlines, available time and historical learning patterns.

- **Machine Learning Integration:** Connect the AI assistant to predictive models so that users can request exam score predictions, explore contributing factors and receive explanations of model results and limitations.

- **Automated Performance Reports:** Generate weekly and monthly reports summarising study activity, productivity trends, progress towards goals and significant changes in learning habits.

- **Natural Language Data Entry:** Enable users to describe their study sessions in natural language, automatically extract structured information and validate it before saving confirmed observations to the database.

- **Retrieval-Augmented Generation (RAG):** Extend the assistant with the ability to process lecture notes, past examination papers and other academic materials to support personalised revision and question answering.

- **Privacy and Responsible AI:** Ensure that calculations are based on genuine recorded observations, restrict database access to authorised operations, protect API credentials and require user confirmation before modifying stored records.

The long-term vision is to develop the Personal Study Tracker from a descriptive analytics application into a comprehensive AI-powered learning platform combining data analytics, predictive modelling, conversational intelligence and personalised academic support.