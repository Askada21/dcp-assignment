# Data Dictionary

## Dataset Description

This dataset records my daily study sessions, including subjects studied, study hours, productivity ratings, study locations, study status, and sleep duration.

Each row represents either a study session or a day without studying. Multiple study sessions can be recorded on the same date as separate entries.

Days without studying may be recorded as daily observations with zero study hours and missing session-related values.

The dataset also aims to explore potential relationships between sleep duration, study hours, and productivity.

All observations are collected and recorded manually.

## Storage and validation

The CSV field `productivity(1-5)` maps to SQLite column `productivity`. All other names are unchanged. CSV numeric text is converted to numbers on loading, blank fields become SQL `NULL`, and SQLite stores dates as text in DD-MM-YYYY format.

The loader accepts valid historical dates. The GUI accepts today's date only. Sleep may be missing in imported CSV rows, but the GUI requires a finite number from 0 to 24. Productivity is required for study sessions and blank for non-study days. Subject and location are required for study sessions; the loader does not enforce a fixed category list.

The GUI also checks consistent sleep and status across today's records, prevents duplicate non-study observations and limits total daily study hours to 24. The loader also checks daily status, supplied sleep values and the 24-hour study limit, and rejects identical rows and duplicate non-study records. Rows are checked in CSV order: earlier accepted rows are kept and later conflicting rows are skipped with a message. Missing sleep remains allowed. The loader does not modify the CSV. Recording to two decimal places is a collection convention, not a precision restriction enforced by the code.

## Variables

### 1. date

- **Data Type:** Date
- **Format:** DD-MM-YYYY
- **Description:** The date on which the study session or daily observation took place.
- **Example:** 16-10-2026
- **Measurement Method:** Recorded manually on the day of observation.

### 2. study_hours

- **Data Type:** Float / Numerical (Continuous)
- **Description:** Number of hours spent studying during a session.
- **Example:** 2.5
- **Unit:** Hours
- **Allowed Values:** 0–24 hours per row; greater than 0 for `Yes`, exactly 0 for `No`. The GUI also rejects daily totals above 24; the CSV loader checks both row-level and daily study-hour limits.
- **Measurement Method:** Study duration is recorded in minutes and converted to decimal hours.

**Examples:**

| Duration | Decimal Hours |
|---|---|
| 30 minutes | 0.50 |
| 1 hour | 1.00 |
| 1 hour 30 minutes | 1.50 |
| 2 hours 15 minutes | 2.25 |

### 3. subject

- **Data Type:** String / Categorical (Nominal)
- **Description:** Name of the subject studied during the session.
- **Examples:** Math, Database, Data Centric Programming, Analytics for Decision Making
- **Unit:** Not applicable
- **Measurement Method:** Recorded manually based on the subject studied.

### 4. productivity(1-5)

- **Data Type:** Integer / Categorical (Ordinal)
- **Description:** Self-reported productivity rating for each study session.
- **Allowed Values:** 1–5
- **Unit:** Rating scale
- **Measurement Method:** Rated manually after each study session.

**Productivity Scale:**

| Rating | Level | Description |
|---|---|---|
| 1 | Very Low | Very little progress and frequent distractions |
| 2 | Low | Limited progress and several distractions |
| 3 | Moderate | Some useful progress and occasional distractions |
| 4 | High | Good progress and mostly focused |
| 5 | Very High | Excellent progress and highly focused |

### 5. study_location

- **Data Type:** String / Categorical (Nominal)
- **Description:** Location where the study session took place.
- **Examples:** Home, Library, University, Study Room, Cafe
- **Unit:** Not applicable
- **Measurement Method:** Recorded manually based on where studying took place.

### 6. study_status

- **Data Type:** Categorical (Binary)
- **Description:** Indicates whether I studied on a particular day.
- **Allowed Values:**
  - Yes – I studied that day.
  - No – I did not study that day.
- **Unit:** Not applicable
- **Measurement Method:** Recorded manually based on whether any studying took place that day.

A `No` observation is a non-study day: `study_hours` must be 0, and subject, productivity and location must be blank. It does not mean an unfinished planned session. A `Yes` session requires positive study hours and all three session fields.

### 7. sleep_hours

- **Data Type:** Float / Numerical (Continuous)
- **Description:** Number of hours slept during the night before the study session. This variable is used to investigate potential relationships between sleep duration, study hours, and productivity.
- **Example:** 7.5
- **Unit:** Hours
- **Allowed Values:** 0–24
- **Measurement Method:** Sleep duration is recorded manually and converted to decimal hours.

## Data Collection Notes

- Dates are recorded in DD-MM-YYYY format.
- Study hours and sleep hours are recorded in decimal hours and rounded to a maximum of two decimal places. Whole numbers are recorded without decimal places.
- Productivity is measured on a scale from 1 to 5.
- Each study-session row represents one subject.
- Multiple study sessions can have the same date.
- Sleep hours refer to the previous night's sleep.
- If multiple study sessions occur on the same date, the same sleep duration is recorded for each session.
- Study status indicates whether I studied on that day: `Yes` means studying occurred; `No` requires zero study hours and blank session fields.
- Days without studying may be recorded with `study_hours = 0`, blank subject, productivity and location fields, and `study_status = No`.
- Column names and categorical values should remain consistent throughout the dataset.
- Missing observations are not invented or estimated later.
- All observations are collected and recorded manually.

## Research Questions Related to Sleep

- Is there a relationship between sleep duration and study productivity?
- Do I study more hours after getting more sleep?
- What is my average sleep duration?
- Does my productivity differ depending on how many hours I sleep?
- Is there a correlation between sleep duration and study hours?

## Additional Research Questions

- Which subjects do I spend the most time studying?
- Does study location relate to my productivity?
- How does my study duration vary across different days of the week?

## Data Analysis

The dataset is analysed using Python, Pandas, and SQLite.

The implemented analysis includes:

- Calculating total and average study hours.
- Grouping study hours by subject.
- Comparing productivity ratings across study locations.
- Calculating average sleep duration.
- Investigating relationships between sleep duration and productivity.
- Comparing study duration across days of the week.

Because multiple sessions can occur on the same date, sleep duration is counted once per date when calculating daily sleep statistics.

## Data Integrity

All observations are based on my own daily activities.

- Data is collected manually.
- No downloaded or scraped datasets are used.
- No AI-generated or synthetic data is included.
- Missing historical observations are not invented.
- Local Git history documents regular additions, with some observations committed together or after their observation date. See the README for evidence and limitations; live GitHub push dates have not been verified.