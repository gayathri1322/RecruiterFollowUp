# Recruiter Follow-Up Automation

## Live Demo

[Try the Live Application](https://recruiterfollowup-jkwct6gw5jdlmzqcciqrqv.streamlit.app/)

A local-first recruiting workspace for organizing candidate profiles, tracking hiring progress, and remembering the next candidate touchpoint. It pairs a focused Streamlit interface with a small SQLite database and analytics for a clear view of the pipeline.

## Problem statement

Recruiters often manage candidate details and follow-up dates across spreadsheets, inboxes, and personal reminders. That makes it easy to lose track of a candidate's current stage or miss a promised check-in. This project brings those records and reminders into one simple workspace and provides a consistent starting point for candidate messages.

## Key features

- Create, edit, delete, search, and stage-filter candidate profiles.
- Track candidates through Applied, Screened, Interviewed, Offered, Hired, and Rejected.
- Schedule follow-ups, review upcoming and overdue reminders, and mark reminders complete.
- Generate and edit personalized, stage-aware message drafts with copy-ready text.
- View candidate KPIs, stage counts, a hiring funnel, and the next scheduled follow-ups.
- Save candidate and reminder information locally in SQLite across application restarts.
- Start with clearly synthetic demo candidates on the first launch of a fresh database.

**Email delivery and background notifications are not implemented.** Message drafts must be reviewed and sent manually. Reminders are shown in the app; they do not trigger scheduled alerts.

## Technology stack

- **Python 3.13** — application and business logic
- **Streamlit 1.50** — interactive web interface
- **SQLite** — local persistence
- **Pandas 2.3** — chart and table data preparation
- **Plotly 6.3** — pipeline charts

`requirements.txt` contains only the three third-party packages imported by the application. SQLite and the remaining modules come from Python's standard library.

## Application architecture

```text
app.py                         Streamlit navigation, pages, forms, tables, and charts
recruiter_followup/database.py SQLite schema setup, demo seed, and repository operations
recruiter_followup/logic.py    Validation, reminder status, and message draft rules
tests/test_core.py             Core behavior tests with temporary SQLite databases
requirements.txt               Pinned third-party runtime dependencies
```

The Streamlit pages call repository functions in `database.py`. `logic.py` holds reusable validation and business rules. The database uses a local file created on first launch; candidate deletion cascades to that candidate's reminders. Tests use temporary databases and do not touch the local app database.

## Application Screenshots

### Dashboard

![Recruiting dashboard with candidate KPIs, hiring funnel, stage chart, and upcoming follow-ups](screenshots/dashboard.png)

### Candidate Management

![Candidate directory with search, stage filtering, and candidate management controls](screenshots/candidates.png)

### Follow-up Management

![Follow-up page showing scheduled reminders grouped by status](screenshots/followups.png)

### Message Drafts

![Message draft page with candidate selection, editable message, and copy-ready preview](screenshots/message-drafts.png)

## Local installation

Python 3.13 is recommended for the pinned dependencies. From the project directory on macOS or Linux:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install --only-binary=:all: -r requirements.txt
streamlit run app.py
```

On Windows PowerShell:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install --only-binary=:all: -r requirements.txt
streamlit run app.py
```

Streamlit prints the local URL, usually <http://localhost:8501>. A fresh launch creates `recruiter_followup.db` in the project folder and inserts synthetic demo records. The `.gitignore` excludes local databases and their SQLite sidecar files; never add a database containing user data to a public repository.

Run the tests with:

```bash
python -m unittest discover -s tests -v
```

## Limitations and future improvements

- **Email delivery is not implemented.** Drafts are generated for manual review and sending.
- **Background notifications are not implemented.** Follow-up status is shown when a user opens the app.
- **Hosted SQLite persistence must be verified for the target deployment.** Some hosted filesystems are ephemeral and can discard the database on restart or redeploy. Confirm the platform provides durable storage at the configured database path and test persistence across restarts and redeployments before relying on hosted data.
- The default database file lives in the project directory. A hosted deployment needs a durable volume or a database service configured for that environment.

Possible future improvements include an optional email-provider integration, scheduled reminders, team accounts and access controls, and a managed database option for hosted deployments.
