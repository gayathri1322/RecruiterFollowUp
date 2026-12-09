"""Streamlit interface for Recruiter Follow-Up Automation."""
from datetime import date, timedelta
from html import escape
import sqlite3

import pandas as pd
import plotly.express as px
import streamlit as st

from recruiter_followup import database as db
from recruiter_followup.logic import STAGES, follow_up_draft, reminder_status

st.set_page_config(
    page_title="Recruiter Follow-Up",
    page_icon="R",
    layout="wide",
    initial_sidebar_state="expanded",
)
db.initialize_db()

st.markdown("""
<style>
    :root {
        --canvas: #F7F8FA;
        --surface: #FFFFFF;
        --ink: #172033;
        --muted: #667085;
        --blue: #3659D9;
        --accent: #E9EEFF;
        --border: #E6E9EF;
        --green: #16794C;
        --red: #B42318;
    }
    .stApp { background: var(--canvas); color: var(--ink); }
    .block-container { max-width: 1420px; padding: 2.1rem 2.6rem 3.3rem; }

    /* Sidebar and navigation */
    [data-testid="stSidebar"] {
        background: var(--surface);
        border-right: 1px solid var(--border);
    }
    [data-testid="stSidebar"] > div:first-child { padding: 1.4rem 1rem 1rem; }
    .brand-lockup { display:flex; align-items:center; gap:11px; padding:4px 5px 17px; }
    .brand-symbol {
        display:flex; width:38px; height:38px; align-items:center; justify-content:center;
        background:var(--blue); color:#fff; border-radius:11px; font-weight:800;
        font-size:16px; letter-spacing:-.05em; box-shadow:0 4px 10px #3659D933;
    }
    .brand-name { color:var(--ink); font-size:14px; font-weight:750; letter-spacing:-.02em; }
    .brand-subtitle { color:var(--muted); font-size:10px; font-weight:650; letter-spacing:.1em; margin-top:2px; }
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
        color:var(--muted) !important; font-size:12px;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] > label {
        color:#667085; font-size:10px; font-weight:750; letter-spacing:.12em;
        text-transform:uppercase; margin:10px 0 7px 8px;
    }
    [data-testid="stSidebar"] [role="radiogroup"] { gap:5px; }
    [data-testid="stSidebar"] label[data-baseweb="radio"] {
        background:transparent; border:1px solid transparent; border-radius:9px;
        padding:8px 10px; transition:background .15s ease, border-color .15s ease;
    }
    [data-testid="stSidebar"] label[data-baseweb="radio"] p {
        color:#475467 !important; font-size:13px; font-weight:580; letter-spacing:0;
    }
    [data-testid="stSidebar"] label[data-baseweb="radio"]:hover {
        background:#F5F6F8; border-color:#EAECF0;
    }
    [data-testid="stSidebar"] label[data-baseweb="radio"]:has(input:checked) {
        background:var(--accent); border-color:#D7DFFF;
    }
    [data-testid="stSidebar"] label[data-baseweb="radio"]:has(input:checked) p {
        color:#2948B6 !important; font-weight:720;
    }
    .sidebar-status {
        display:flex; align-items:center; gap:8px; color:#475467;
        font-size:11px; padding:10px 8px 0;
    }
    .online-dot { width:7px; height:7px; background:#12B76A; border-radius:50%; }

    /* Type and page hierarchy */
    h1,h2,h3 { color:var(--ink); letter-spacing:-.035em; }
    h1 { font-size:clamp(1.8rem, 3vw, 2.35rem) !important; line-height:1.12 !important; font-weight:730 !important; }
    h2 { font-size:1.16rem; font-weight:700; letter-spacing:-.02em; }
    h3 { font-size:1rem; font-weight:680; }
    .page-eyebrow { color:#475467; font-size:10px; font-weight:780; letter-spacing:.13em; text-transform:uppercase; margin:0 0 8px; }
    .page-description { color:var(--muted); font-size:14px; line-height:1.55; margin:-5px 0 0; }
    .section-kicker { color:#667085; font-size:11px; font-weight:700; letter-spacing:.08em; text-transform:uppercase; }
    [data-testid="stVerticalBlock"] { gap:1rem; }

    /* KPI cards */
    .kpi-card {
        position:relative; min-height:139px; padding:17px 18px 15px;
        background:var(--surface); border:1px solid var(--border); border-radius:12px;
        box-shadow:0 2px 5px #10182808; overflow:hidden;
    }
    .kpi-top { display:flex; align-items:center; justify-content:space-between; gap:10px; }
    .kpi-label { color:#667085; font-size:12px; font-weight:650; }
    .kpi-icon { display:flex; width:30px; height:30px; border-radius:9px; align-items:center; justify-content:center; font-size:15px; font-weight:700; }
    .kpi-icon.blue { color:#2948B6; background:#E9EEFF; }
    .kpi-icon.amber { color:#9A6700; background:#FFF4D6; }
    .kpi-icon.red { color:#B42318; background:#FEE4E2; }
    .kpi-icon.green { color:#16794C; background:#DDF5E9; }
    .kpi-value { color:var(--ink); font-size:31px; font-weight:740; line-height:1.12; letter-spacing:-.05em; margin-top:13px; }
    .kpi-foot { display:flex; align-items:center; gap:6px; color:#667085; font-size:11px; margin-top:7px; }

    /* Cards, controls, tables, and empty states */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background:var(--surface); border:1px solid var(--border); border-radius:13px;
        box-shadow:0 2px 5px #10182808; padding:2px;
    }
    [data-testid="stExpander"] { background:var(--surface); border:1px solid var(--border); border-radius:11px; }
    [data-testid="stExpander"] summary p { color:#344054; font-weight:650; }
    [data-testid="stWidgetLabel"] p, label { color:#344054; font-weight:600; font-size:12px; }
    div[data-baseweb="input"] > div, div[data-baseweb="select"] > div, textarea {
        background:#fff !important; border-color:#D0D5DD !important; border-radius:8px !important;
    }
    div[data-baseweb="input"] > div:focus-within, div[data-baseweb="select"] > div:focus-within, textarea:focus {
        border-color:var(--blue) !important; box-shadow:0 0 0 3px #3659D91A !important;
    }
    .stButton > button, [data-testid="stFormSubmitButton"] button {
        min-height:39px; border-radius:8px; font-weight:660; transition:all .15s ease;
    }
    [data-testid="stPopover"]:has([data-testid="stIconMaterial"]) button {
        background:var(--blue) !important; border-color:var(--blue) !important;
        color:#fff !important; font-weight:700 !important;
        box-shadow:0 3px 8px #3659D926;
    }
    [data-testid="stPopover"]:has([data-testid="stIconMaterial"]) button:hover {
        background:#2948B6 !important; border-color:#2948B6 !important;
    }
    button[kind="primary"], [data-testid="stFormSubmitButton"] button[kind="primary"] {
        background:var(--blue); border-color:var(--blue); color:#fff;
    }
    button[kind="primary"]:hover { background:#2948B6; border-color:#2948B6; color:#fff; }
    [data-testid="stDataFrame"] { border:1px solid var(--border); border-radius:9px; overflow:hidden; }
    .data-table-wrap { width:100%; overflow-x:auto; border:1px solid var(--border); border-radius:10px; }
    table.data-table { border-collapse:collapse; width:100%; min-width:570px; background:#fff; }
    .data-table th {
        color:#475467; background:#F8F9FB; font-size:10px; font-weight:750;
        letter-spacing:.07em; text-align:left; text-transform:uppercase;
        padding:12px 15px; border-bottom:1px solid var(--border);
    }
    .data-table td { color:#344054; font-size:12px; padding:13px 15px; border-bottom:1px solid #EEF0F3; }
    .data-table tbody tr:last-child td { border-bottom:0; }
    .table-primary { color:#172033; font-weight:670; }
    .table-secondary { color:#667085; font-size:11px; margin-top:3px; }
    .stage-pill, .status-pill {
        display:inline-flex; align-items:center; border-radius:999px; padding:4px 9px;
        font-size:10px; line-height:1.2; font-weight:700; white-space:nowrap;
    }
    .stage-pill { color:#344054; background:#F2F4F7; }
    .status-pill.today { color:#2948B6; background:#E9EEFF; }
    .status-pill.upcoming { color:#475467; background:#F2F4F7; }
    .status-pill.overdue { color:#B42318; background:#FEE4E2; }
    .status-pill.completed { color:#16794C; background:#DDF5E9; }
    .empty-state {
        text-align:center; background:#fff; border:1px dashed #D0D5DD; border-radius:12px;
        padding:28px 20px; color:#667085;
    }
    .empty-icon { color:#3659D9; background:#E9EEFF; border-radius:11px; display:inline-flex; width:38px; height:38px; justify-content:center; align-items:center; font-size:17px; margin-bottom:10px; }
    .empty-title { color:#344054; font-size:14px; font-weight:700; margin-bottom:4px; }
    .empty-copy { color:#667085; font-size:12px; }
    .reminder-title { color:#172033; font-size:13px; font-weight:700; }
    .reminder-meta { color:#667085; font-size:11px; line-height:1.55; margin-top:4px; }

    @media (max-width: 900px) {
        .block-container { padding:1.5rem 1.35rem 2.4rem; }
        .kpi-card { min-height:130px; padding:15px; }
        .kpi-value { font-size:27px; }
    }
    @media (max-width: 600px) {
        .block-container { padding:1.1rem .8rem 2rem; }
        h1 { font-size:1.75rem !important; }
        .page-description { font-size:13px; }
        .kpi-card { min-height:116px; padding:12px; }
        .kpi-label { font-size:10px; }
        .kpi-value { font-size:23px; margin-top:10px; }
        .kpi-foot { font-size:10px; }
        .data-table td { padding:11px 12px; }
    }
</style>
""", unsafe_allow_html=True)


NAV_ITEMS = {
    "Overview": "▦   Overview",
    "Candidates": "◉   Candidates",
    "Follow-ups": "◷   Follow-ups",
    "Message drafts": "✉   Message drafts",
}

with st.sidebar:
    st.markdown(
        '<div class="brand-lockup"><div class="brand-symbol">RF</div>'
        '<div><div class="brand-name">Recruiter Follow-Up</div>'
        '<div class="brand-subtitle">TALENT WORKSPACE</div></div></div>',
        unsafe_allow_html=True,
    )
    selection = st.radio(
        "Workspace",
        list(NAV_ITEMS.values()),
        index=0,
        label_visibility="visible",
        key="workspace_navigation",
    )
    page = next(label for label, item in NAV_ITEMS.items() if item == selection)
    st.divider()
    st.markdown(
        '<div class="sidebar-status"><span class="online-dot"></span>'
        'Local workspace · SQLite</div>',
        unsafe_allow_html=True,
    )


def page_header(title, description, eyebrow="RECRUITER WORKSPACE"):
    st.markdown(f'<div class="page-eyebrow">{escape(eyebrow)}</div>', unsafe_allow_html=True)
    st.title(title)
    st.markdown(f'<p class="page-description">{escape(description)}</p>', unsafe_allow_html=True)


def show_action_error(action, exc):
    if isinstance(exc, ValueError):
        st.error(str(exc))
    else:
        st.error(f"Unable to {action}. Please try again.")


def empty_state(title, message, icon="＋"):
    st.markdown(
        '<div class="empty-state">'
        f'<div class="empty-icon">{escape(icon)}</div>'
        f'<div class="empty-title">{escape(title)}</div>'
        f'<div class="empty-copy">{escape(message)}</div>'
        '</div>',
        unsafe_allow_html=True,
    )


def show_candidate_form(candidate=None):
    edit = candidate is not None
    with st.form("candidate_form_edit" if edit else "candidate_form_add", clear_on_submit=not edit):
        st.markdown("#### Update candidate" if edit else "#### Add a candidate")
        c1, c2 = st.columns(2, gap="medium")
        name = c1.text_input("Full name *", value=candidate["name"] if edit else "")
        email = c2.text_input("Email", value=candidate["email"] if edit else "")
        role = c1.text_input("Job role *", value=candidate["role"] if edit else "")
        stage = c2.selectbox("Pipeline stage", STAGES, index=STAGES.index(candidate["stage"]) if edit else 0)
        submitted = st.form_submit_button("Save changes" if edit else "Add candidate", type="primary", use_container_width=True)
        if submitted:
            try:
                if edit:
                    db.update_candidate(candidate["id"], name, email, role, stage)
                    st.success("Candidate updated.")
                else:
                    db.add_candidate(name, email, role, stage)
                    st.success("Candidate added.")
                st.rerun()
            except (ValueError, sqlite3.Error) as exc:
                show_action_error("save the candidate", exc)


def page_header_with_add(title, description, eyebrow):
    title_col, action_col = st.columns([4, 1.25], gap="medium", vertical_alignment="center")
    with title_col:
        st.markdown(f'<div class="page-eyebrow">{escape(eyebrow)}</div>', unsafe_allow_html=True)
        st.title(title)
        st.markdown(f'<p class="page-description">{escape(description)}</p>', unsafe_allow_html=True)
    with action_col:
        with st.popover("Add candidate", icon=":material/person_add:", width="stretch"):
            show_candidate_form()


def kpi_card(label, value, detail, icon, tone):
    st.markdown(
        '<div class="kpi-card">'
        '<div class="kpi-top">'
        f'<div class="kpi-label">{escape(label)}</div>'
        f'<div class="kpi-icon {escape(tone)}">{escape(icon)}</div>'
        '</div>'
        f'<div class="kpi-value">{escape(str(value))}</div>'
        f'<div class="kpi-foot">{escape(detail)}</div>'
        '</div>',
        unsafe_allow_html=True,
    )


def render_next_up_table(items, today):
    rows = []
    for reminder in items:
        due = date.fromisoformat(reminder["due_date"])
        status = reminder_status(reminder["due_date"], False, today)
        status_class = "today" if status == "Today" else "upcoming"
        rows.append(
            "<tr>"
            f'<td><div class="table-primary">{escape(reminder["name"])}</div>'
            f'<div class="table-secondary">{escape(reminder["email"] or "Candidate")}</div></td>'
            f'<td>{escape(reminder["role"])}</td>'
            f'<td>{due.strftime("%b %d, %Y")}</td>'
            f'<td>{escape(reminder["note"] or "—")}</td>'
            f'<td><span class="status-pill {status_class}">{status}</span></td>'
            "</tr>"
        )
    st.markdown(
        '<div class="data-table-wrap"><table class="data-table">'
        '<thead><tr><th>Candidate</th><th>Role</th><th>Due date</th>'
        '<th>Follow-up</th><th>Status</th></tr></thead><tbody>'
        + "".join(rows)
        + "</tbody></table></div>",
        unsafe_allow_html=True,
    )


def render_overview():
    page_header_with_add(
        "Recruiting overview",
        "A clear view of your pipeline and the conversations that need attention.",
        "RECRUITER WORKSPACE",
    )
    candidates = db.list_candidates()
    reminders = db.list_reminders()
    today = date.today()
    active = [reminder for reminder in reminders if not reminder["completed"]]
    overdue = [reminder for reminder in active if reminder_status(reminder["due_date"], False, today) == "Overdue"]
    upcoming = [reminder for reminder in active if reminder_status(reminder["due_date"], False, today) in ("Today", "Upcoming")]

    metrics = st.columns(4, gap="medium")
    cards = (
        ("Total candidates", len(candidates), "Active talent records", "◉", "blue"),
        ("Upcoming follow-ups", len(upcoming), "Due today or later", "◷", "blue"),
        ("Overdue follow-ups", len(overdue), "Needs your attention", "!", "red"),
        ("Hired", sum(candidate["stage"] == "Hired" for candidate in candidates), "Successful hires", "✓", "green"),
    )
    for column, values in zip(metrics, cards):
        with column:
            kpi_card(*values)

    st.markdown('<div class="section-kicker">Pipeline health</div>', unsafe_allow_html=True)
    left_chart, right_chart = st.columns([1, 1], gap="medium")
    stage_counts = pd.DataFrame({"Stage": STAGES, "Candidates": [sum(candidate["stage"] == stage for candidate in candidates) for stage in STAGES]})
    with left_chart:
        with st.container(border=True):
            st.subheader("Hiring funnel")
            st.caption("Candidate volume across each recruitment stage")
            if candidates:
                funnel = px.funnel(
                    stage_counts,
                    x="Candidates",
                    y="Stage",
                    category_orders={"Stage": STAGES},
                    color_discrete_sequence=["#3659D9"],
                )
                funnel.update_traces(
                    textinfo="value",
                    textfont={"color": "#FFFFFF", "size": 13},
                    marker={"line": {"color": "#FFFFFF", "width": 1}},
                    hovertemplate="<b>%{y}</b><br>Candidates: %{x}<extra></extra>",
                )
                funnel.update_layout(
                    height=350,
                    margin={"l": 10, "r": 10, "t": 10, "b": 8},
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font={"family": "Inter, sans-serif", "color": "#475467", "size": 12},
                    xaxis={"title": None, "showgrid": False, "zeroline": False, "showticklabels": False},
                    yaxis={"title": None, "tickfont": {"color": "#344054", "size": 12}},
                    hoverlabel={"bgcolor": "#172033", "font": {"color": "#FFFFFF", "size": 12}},
                )
                st.plotly_chart(funnel, use_container_width=True, config={"displayModeBar": False})
            else:
                empty_state("Your funnel is ready", "Add candidates to see pipeline volume by stage.", "▱")
    with right_chart:
        with st.container(border=True):
            st.subheader("Candidates by stage")
            st.caption("A stage-by-stage view of the current pipeline")
            if candidates:
                stage_colors = {
                    "Applied": "#91A7F0",
                    "Screened": "#718CE6",
                    "Interviewed": "#526FD2",
                    "Offered": "#3F5FC1",
                    "Hired": "#198754",
                    "Rejected": "#717F95",
                }
                bar = px.bar(
                    stage_counts,
                    x="Candidates",
                    y="Stage",
                    orientation="h",
                    color="Stage",
                    color_discrete_map=stage_colors,
                    category_orders={"Stage": list(reversed(STAGES))},
                    text="Candidates",
                )
                bar.update_traces(
                    textposition="outside",
                    textfont={"color": "#344054", "size": 11},
                    cliponaxis=False,
                    hovertemplate="<b>%{y}</b><br>Candidates: %{x}<extra></extra>",
                )
                bar.update_layout(
                    height=350,
                    margin={"l": 8, "r": 22, "t": 8, "b": 8},
                    showlegend=False,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font={"family": "Inter, sans-serif", "color": "#475467", "size": 12},
                    xaxis={"title": None, "showgrid": True, "gridcolor": "#E6E9EF", "dtick": 1, "rangemode": "tozero", "tickfont": {"color": "#667085"}},
                    yaxis={"title": None, "showgrid": False, "tickfont": {"color": "#344054", "size": 12}},
                    hoverlabel={"bgcolor": "#172033", "font": {"color": "#FFFFFF", "size": 12}},
                )
                st.plotly_chart(bar, use_container_width=True, config={"displayModeBar": False})
            else:
                empty_state("No stage data yet", "Your candidate counts will appear here.", "▤")

    with st.container(border=True):
        table_title, table_link = st.columns([4, 1], vertical_alignment="center")
        with table_title:
            st.subheader("Next up")
            st.caption("The next candidate follow-ups on your calendar")
        with table_link:
            st.markdown('<div style="text-align:right;color:#667085;font-size:11px;padding-top:8px">NEXT 5 REMINDERS</div>', unsafe_allow_html=True)
        if upcoming:
            render_next_up_table(sorted(upcoming, key=lambda reminder: reminder["due_date"])[:5], today)
        else:
            empty_state("You’re all caught up", "Schedule a follow-up to see it in your upcoming list.", "✓")


def render_candidate_table(rows):
    body = []
    for candidate in rows:
        stage_class = "stage-pill"
        body.append(
            "<tr>"
            f'<td><span class="table-primary">{escape(candidate["name"])}</span></td>'
            f'<td>{escape(candidate["email"] or "—")}</td>'
            f'<td>{escape(candidate["role"])}</td>'
            f'<td><span class="{stage_class}">{escape(candidate["stage"])}</span></td>'
            "</tr>"
        )
    st.markdown(
        '<div class="data-table-wrap"><table class="data-table">'
        '<thead><tr><th>Candidate</th><th>Email</th><th>Role</th><th>Stage</th></tr></thead><tbody>'
        + "".join(body)
        + "</tbody></table></div>",
        unsafe_allow_html=True,
    )


def render_candidates():
    page_header_with_add("Candidates", "Manage candidate profiles and track progress across your hiring pipeline.", "TALENT PIPELINE")
    with st.container(border=True):
        st.subheader("Candidate directory")
        search_col, filter_col = st.columns([2, 1], gap="medium")
        query = search_col.text_input("Search candidates", placeholder="Search name, email, or role", label_visibility="visible")
        stage = filter_col.selectbox("Filter by stage", ["All"] + STAGES)
        rows = db.list_candidates(query=query, stage=stage)
        if rows:
            render_candidate_table(rows)
            st.caption(f"Showing {len(rows)} candidate{'s' if len(rows) != 1 else ''}")
        else:
            empty_state("No matching candidates", "Try another search or add a candidate to your directory.", "⌕")
    candidates = db.list_candidates()
    if candidates:
        with st.container(border=True):
            st.subheader("Edit or remove a candidate")
            st.caption("Choose a profile to update its details or remove it from the pipeline.")
            chosen = st.selectbox(
                "Candidate profile",
                candidates,
                format_func=lambda candidate: f"{candidate['name']}  ·  {candidate['role']}",
                key="candidate_select",
            )
            edit_col, delete_col = st.columns([3, 1], vertical_alignment="top")
            with edit_col:
                with st.expander("Edit profile", expanded=False):
                    show_candidate_form(chosen)
            with delete_col:
                with st.popover("Delete candidate", width="stretch"):
                    st.warning("This also deletes the candidate’s reminders.")
                    if st.button("Confirm delete", type="primary", key="delete_candidate", use_container_width=True):
                        try:
                            db.delete_candidate(chosen["id"])
                            st.success("Candidate deleted.")
                            st.rerun()
                        except sqlite3.Error as exc:
                            show_action_error("delete the candidate", exc)


def render_reminder_card(reminder, today):
    due = date.fromisoformat(reminder["due_date"])
    status = reminder_status(reminder["due_date"], bool(reminder["completed"]), today)
    status_class = {"Overdue": "overdue", "Today": "today", "Upcoming": "upcoming", "Completed": "completed"}[status]
    with st.container(border=True):
        details, action = st.columns([4, 1.1], vertical_alignment="center")
        with details:
            st.markdown(f'<div class="reminder-title">{escape(reminder["name"])} <span style="color:#98A2B3;font-weight:450">· {escape(reminder["role"])}</span></div>', unsafe_allow_html=True)
            st.markdown(
                f'<div class="reminder-meta">{due.strftime("%b %d, %Y")} &nbsp;·&nbsp; {escape(reminder["note"] or "No note added")}</div>',
                unsafe_allow_html=True,
            )
        with action:
            st.markdown(f'<div style="text-align:right;margin-bottom:7px"><span class="status-pill {status_class}">{status}</span></div>', unsafe_allow_html=True)
            if not reminder["completed"] and st.button("Mark complete", key=f"complete_{reminder['id']}", use_container_width=True):
                try:
                    db.mark_reminder_complete(reminder["id"])
                    st.rerun()
                except (ValueError, sqlite3.Error) as exc:
                    show_action_error("complete this follow-up", exc)


def render_followups():
    page_header("Follow-ups", "Plan the next touchpoint and keep every candidate commitment visible.", "CANDIDATE ENGAGEMENT")
    candidates = db.list_candidates()
    if candidates:
        with st.expander("＋  Schedule a follow-up", expanded=True):
            with st.form("reminder_form", clear_on_submit=True):
                cand = st.selectbox("Candidate", candidates, format_func=lambda candidate: f"{candidate['name']}  ·  {candidate['role']}")
                date_col, note_col = st.columns([1, 2], gap="medium")
                due = date_col.date_input("Follow-up date", value=date.today() + timedelta(days=2))
                note = note_col.text_input("What should you follow up about?", placeholder="e.g. Share interview feedback")
                if st.form_submit_button("Schedule follow-up", type="primary"):
                    try:
                        db.add_reminder(cand["id"], due, note)
                        st.success("Follow-up scheduled.")
                        st.rerun()
                    except (ValueError, sqlite3.Error) as exc:
                        show_action_error("schedule this follow-up", exc)
    else:
        empty_state("Add a candidate first", "You can schedule a reminder as soon as a candidate is in your directory.", "◉")

    reminders = db.list_reminders()
    if not reminders:
        empty_state("No follow-ups scheduled", "Use the schedule form above to plan your next candidate touchpoint.", "◷")
        return
    today = date.today()
    open_reminders = [reminder for reminder in reminders if not reminder["completed"]]
    overdue = [reminder for reminder in open_reminders if reminder["due_date"] < today.isoformat()]
    upcoming = [reminder for reminder in open_reminders if reminder["due_date"] >= today.isoformat()]
    completed = [reminder for reminder in reminders if reminder["completed"]]
    sections = (
        ("Overdue", overdue, "overdue"),
        ("Upcoming", upcoming, "upcoming"),
        ("Completed", completed, "completed"),
    )
    for title, group, tone in sections:
        with st.container(border=True):
            head, count_col = st.columns([4, 1], vertical_alignment="center")
            with head:
                st.subheader(title)
            with count_col:
                st.markdown(f'<div style="text-align:right"><span class="status-pill {tone}">{len(group)} reminders</span></div>', unsafe_allow_html=True)
            if group:
                for reminder in group:
                    render_reminder_card(reminder, today)
            else:
                st.caption(f"No {title.lower()} reminders.")


def render_drafts():
    page_header("Message drafts", "Prepare a thoughtful, stage-aware note for your next candidate conversation.", "CANDIDATE ENGAGEMENT")
    candidates = db.list_candidates()
    if not candidates:
        empty_state("No candidates to draft for", "Add a candidate before creating a personalized message.", "✉")
        return
    controls, preview = st.columns([1, 1.25], gap="medium")
    with controls:
        with st.container(border=True):
            st.subheader("Draft details")
            candidate = st.selectbox(
                "Candidate",
                candidates,
                format_func=lambda item: f"{item['name']}  ·  {item['role']}  ·  {item['stage']}",
            )
            st.caption("The draft uses the candidate’s name, role, and current pipeline stage.")
            generate = st.button("Generate draft", type="primary", use_container_width=True)
            if generate or "draft_text" not in st.session_state:
                try:
                    st.session_state.draft_text = follow_up_draft(candidate["name"], candidate["role"], candidate["stage"])
                except ValueError as exc:
                    st.error(str(exc))
    with preview:
        with st.container(border=True):
            st.subheader("Message preview")
            st.caption("Edit the copy to make it your own. This app does not send email.")
            st.text_area("Editable message", key="draft_text", height=235, label_visibility="collapsed")
            st.markdown("<div class='section-kicker' style='margin:8px 0'>COPY-READY TEXT</div>", unsafe_allow_html=True)
            st.code(st.session_state.get("draft_text", ""), language=None)


if page == "Overview":
    render_overview()
elif page == "Candidates":
    render_candidates()
elif page == "Follow-ups":
    render_followups()
else:
    render_drafts()
