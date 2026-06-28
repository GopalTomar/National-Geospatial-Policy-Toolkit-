"""SQLite persistence. Readiness scores exist ONLY as real user submissions.

Also provides the authentication store (``users`` table) and password helpers.
Passwords are NEVER stored in plain text — they are hashed with bcrypt.
"""
import json
import sqlite3
from datetime import datetime, timezone

import config

# bcrypt is required for authentication. Import is guarded so the rest of the
# toolkit still imports if the package is briefly missing; the auth helpers
# raise a clear, friendly error in that case (and requirements.txt lists it).
try:
    import bcrypt
    _BCRYPT_OK = True
except Exception:  # pragma: no cover
    bcrypt = None
    _BCRYPT_OK = False


def _conn():
    c = sqlite3.connect(config.DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def init_db():
    with _conn() as c:
        c.executescript(
            """
            CREATE TABLE IF NOT EXISTS assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                state_code TEXT NOT NULL,
                state_name TEXT NOT NULL,
                composite_score REAL NOT NULL,
                tier TEXT NOT NULL,
                dimension_scores TEXT NOT NULL,   -- json
                responses TEXT NOT NULL,          -- json
                created_by TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS state_attributes (
                state_code TEXT PRIMARY KEY,
                economy_type TEXT,
                development_priorities TEXT,
                updated_by TEXT,
                updated_at TEXT
            );
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT DEFAULT 'user',
                created_at TEXT NOT NULL
            );
            """
        )


def save_assessment(state_code, state_name, composite, tier, dim_scores, responses, created_by):
    ts = datetime.now(timezone.utc).isoformat()
    with _conn() as c:
        c.execute(
            """INSERT INTO assessments
               (state_code,state_name,composite_score,tier,dimension_scores,responses,created_by,created_at)
               VALUES (?,?,?,?,?,?,?,?)""",
            (state_code, state_name, composite, tier, json.dumps(dim_scores),
             json.dumps(responses), created_by or "anonymous", ts),
        )
    return ts


def latest_assessment(state_code):
    with _conn() as c:
        r = c.execute(
            "SELECT * FROM assessments WHERE state_code=? ORDER BY created_at DESC LIMIT 1",
            (state_code,),
        ).fetchone()
    if not r:
        return None
    d = dict(r)
    d["dimension_scores"] = json.loads(d["dimension_scores"])
    d["responses"] = json.loads(d["responses"])
    return d


def assessed_states():
    """Return latest assessment per assessed state — drives Comparison/Roadmap."""
    with _conn() as c:
        rows = c.execute(
            """SELECT a.* FROM assessments a
               JOIN (SELECT state_code, MAX(created_at) mx FROM assessments GROUP BY state_code) m
               ON a.state_code=m.state_code AND a.created_at=m.mx
               ORDER BY a.composite_score DESC"""
        ).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["dimension_scores"] = json.loads(d["dimension_scores"])
        out.append(d)
    return out


def set_state_attributes(state_code, economy_type, priorities, updated_by):
    ts = datetime.now(timezone.utc).isoformat()
    with _conn() as c:
        c.execute(
            """INSERT INTO state_attributes(state_code,economy_type,development_priorities,updated_by,updated_at)
               VALUES(?,?,?,?,?)
               ON CONFLICT(state_code) DO UPDATE SET
                 economy_type=excluded.economy_type,
                 development_priorities=excluded.development_priorities,
                 updated_by=excluded.updated_by,
                 updated_at=excluded.updated_at""",
            (state_code, economy_type, priorities, updated_by or "anonymous", ts),
        )


def get_state_attributes(state_code):
    with _conn() as c:
        r = c.execute("SELECT * FROM state_attributes WHERE state_code=?", (state_code,)).fetchone()
    return dict(r) if r else None


# ---------------------------------------------------------------------------
# Authentication store — users table + bcrypt password hashing
# ---------------------------------------------------------------------------
def _hash_password(password: str) -> str:
    """Return a bcrypt hash (utf-8 string) for a plain-text password."""
    if not _BCRYPT_OK:
        raise RuntimeError(
            "The 'bcrypt' package is not installed. Run: pip install bcrypt")
    # bcrypt operates on the first 72 bytes; long inputs are truncated so a
    # very long passphrase never raises at hashing/verification time.
    pw = password.encode("utf-8")[:72]
    return bcrypt.hashpw(pw, bcrypt.gensalt()).decode("utf-8")


def _verify_password(password: str, password_hash: str) -> bool:
    if not _BCRYPT_OK or not password_hash:
        return False
    try:
        return bcrypt.checkpw(password.encode("utf-8")[:72],
                              password_hash.encode("utf-8"))
    except Exception:
        return False


def get_user_by_email(email):
    """Return the full user row (including password_hash) or None."""
    email = (email or "").strip().lower()
    if not email:
        return None
    with _conn() as c:
        r = c.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
    return dict(r) if r else None


def create_user(full_name, email, password, role="user"):
    """Create a new user with a bcrypt-hashed password.

    Raises ValueError if the email is already registered. Returns the created
    user as a dict WITHOUT the password hash.
    """
    full_name = (full_name or "").strip()
    email = (email or "").strip().lower()
    ts = datetime.now(timezone.utc).isoformat()
    pw_hash = _hash_password(password)
    try:
        with _conn() as c:
            c.execute(
                """INSERT INTO users(full_name,email,password_hash,role,created_at)
                   VALUES(?,?,?,?,?)""",
                (full_name, email, pw_hash, role or "user", ts),
            )
    except sqlite3.IntegrityError:
        raise ValueError("An account with this email already exists.")
    u = get_user_by_email(email)
    if u:
        u.pop("password_hash", None)
    return u


def authenticate_user(email, password):
    """Return the user dict (without password_hash) if credentials are valid,
    else None."""
    u = get_user_by_email(email)
    if not u:
        return None
    if _verify_password(password, u.get("password_hash", "")):
        u.pop("password_hash", None)
        return u
    return None


def count_users():
    """How many accounts exist (used by CLI / first-run checks)."""
    with _conn() as c:
        return c.execute("SELECT COUNT(*) FROM users").fetchone()[0]


# Ensure the schema exists as soon as the module is used (idempotent).
try:
    init_db()
except Exception:
    pass
