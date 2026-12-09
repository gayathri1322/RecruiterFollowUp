"""Validation and business rules for the recruiting workflow."""
from datetime import date, datetime
import re

STAGES = ["Applied", "Screened", "Interviewed", "Offered", "Hired", "Rejected"]


def validate_candidate(name: str, email: str, role: str, stage: str) -> tuple[str, str, str, str]:
    name, email, role, stage = (str(x).strip() for x in (name, email, role, stage))
    if not name:
        raise ValueError("Candidate name is required.")
    if not role:
        raise ValueError("Job role is required.")
    if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError("Enter a valid email address, or leave it blank.")
    if stage not in STAGES:
        raise ValueError("Select a valid recruitment stage.")
    return name, email, role, stage


def validate_reminder(due_date: date | str, note: str = "") -> tuple[str, str]:
    if isinstance(due_date, datetime):
        due_date = due_date.date()
    if isinstance(due_date, date):
        due = due_date.isoformat()
    else:
        try:
            due = date.fromisoformat(str(due_date)).isoformat()
        except (TypeError, ValueError) as exc:
            raise ValueError("Choose a valid follow-up date.") from exc
    return due, str(note).strip()


def follow_up_draft(name: str, role: str, stage: str) -> str:
    name, role, stage = (str(x).strip() for x in (name, role, stage))
    if not name or not role or stage not in STAGES:
        raise ValueError("A candidate name, job role, and valid stage are required.")
    stage_lines = {
        "Applied": "I’m following up on your application and would be glad to share any additional information that may be helpful.",
        "Screened": "Thank you for taking the time to speak with us. I’d be happy to answer any questions about the role or next steps.",
        "Interviewed": "Thank you again for interviewing with us. We appreciate the time you invested and will be in touch with an update soon.",
        "Offered": "I’m checking in to see whether you have any questions about the offer or the opportunity to join our team.",
        "Hired": "We’re excited to welcome you to the team. Please let me know if I can help with anything as you prepare for your start.",
        "Rejected": "Thank you for your interest and the time you spent with us. We appreciate your effort and wish you the very best.",
    }
    return f"Hi {name},\n\nI’m reaching out regarding the {role} position. {stage_lines[stage]}\n\nBest,\n[Your name]"


def reminder_status(due_date: str, completed: bool, today: date | None = None) -> str:
    if completed:
        return "Completed"
    due = date.fromisoformat(due_date)
    today = today or date.today()
    return "Overdue" if due < today else ("Today" if due == today else "Upcoming")
