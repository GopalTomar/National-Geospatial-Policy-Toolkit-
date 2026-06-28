"""Pure input validators with no third-party dependencies.

Kept free of Streamlit so they can be reused by command-line tools
(e.g. create_user.py) as well as the web UI.
"""
import re

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MIN_PASSWORD_LEN = 8


def valid_email(email: str) -> bool:
    return bool(_EMAIL_RE.match((email or "").strip()))


def password_problem(password: str):
    """Return a friendly error string if the password is unacceptable, else None."""
    if not password:
        return "Please enter a password."
    if len(password) < MIN_PASSWORD_LEN:
        return f"Password must be at least {MIN_PASSWORD_LEN} characters."
    return None
