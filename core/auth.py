"""Authentication helpers: session management + input validation.

Storage and password hashing live in :mod:`core.db`; this module is the thin
layer the UI and pages use to sign in/up, read the current user, and validate
input. It keeps the rest of the toolkit unchanged — pages simply call
``auth.current_user_name()`` / ``auth.current_user_email()`` for attribution.
"""
import streamlit as st

import config
from core import db
from core.validators import valid_email, password_problem, MIN_PASSWORD_LEN  # noqa: F401

# Session keys owned by the auth layer (cleared on logout).
_AUTH_KEYS = ("authenticated", "user")


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------
def signup_enabled() -> bool:
    return bool(getattr(config, "SIGNUP_ENABLED", True))


# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------
def is_authenticated() -> bool:
    return bool(st.session_state.get("authenticated"))


def current_user():
    """The logged-in user dict (full_name, email, role, ...) or None."""
    return st.session_state.get("user")


def current_user_name() -> str:
    u = current_user()
    return (u.get("full_name") if u else "") or ""


def current_user_email() -> str:
    u = current_user()
    return (u.get("email") if u else "") or ""


def attribution() -> str:
    """A single human-readable string used for 'created_by' stamps."""
    u = current_user()
    if not u:
        return ""
    name = (u.get("full_name") or "").strip()
    email = (u.get("email") or "").strip()
    if name and email:
        return f"{name} <{email}>"
    return name or email


def _start_session(user: dict):
    st.session_state["authenticated"] = True
    st.session_state["user"] = user


def logout():
    for k in _AUTH_KEYS:
        st.session_state.pop(k, None)
    st.session_state.pop("post_signup_email", None)


# ---------------------------------------------------------------------------
# Actions used by the login UI
# ---------------------------------------------------------------------------
def sign_in(email: str, password: str):
    """Attempt sign in. Returns (ok: bool, message: str)."""
    email = (email or "").strip()
    if not email or not password:
        return False, "Please enter your email and password."
    if not valid_email(email):
        return False, "Please enter a valid email address."
    try:
        user = db.authenticate_user(email, password)
    except RuntimeError as e:  # bcrypt missing
        return False, str(e)
    if not user:
        return False, "Incorrect email or password."
    _start_session(user)
    return True, f"Welcome back, {user.get('full_name') or user.get('email')}."


def sign_up(full_name: str, email: str, password: str, confirm: str):
    """Register a new account WITHOUT signing in.

    The user is sent back to the Sign In tab and must enter the same email and
    password to log in. Returns (ok, message); on success the created email is
    returned in the message-bearing tuple's caller via the returned email.
    """
    if not signup_enabled():
        return False, "Public sign-up is disabled. Please contact the administrator."

    full_name = (full_name or "").strip()
    email = (email or "").strip()

    if not full_name:
        return False, "Please enter your full name."
    if not valid_email(email):
        return False, "Please enter a valid email address."
    pw_problem = password_problem(password)
    if pw_problem:
        return False, pw_problem
    if password != confirm:
        return False, "Passwords do not match."

    try:
        db.create_user(full_name, email, password)
    except ValueError as e:           # duplicate email
        return False, str(e)
    except RuntimeError as e:          # bcrypt missing
        return False, str(e)

    # NOTE: deliberately do NOT start a session here. The user must now sign in
    # with the same credentials.
    return True, "Account created. Please sign in with your email and password."
