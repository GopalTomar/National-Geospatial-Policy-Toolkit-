"""Create a user account from the command line.

Useful for creating the very first user (e.g. an admin) before sharing the app,
or when public sign-up is disabled (SIGNUP_ENABLED=false).

Usage
-----
Interactive:
    python create_user.py

Non-interactive (all flags):
    python create_user.py --name "Asha Rao" --email asha@example.org \
        --password "strongpass123" --role admin

Notes
-----
* Passwords are hashed with bcrypt — never stored in plain text.
* Re-using an existing email is rejected.
"""
import argparse
import getpass
import sys

from core import db
from core.validators import valid_email, password_problem


def main():
    ap = argparse.ArgumentParser(description="Create a toolkit user account.")
    ap.add_argument("--name", help="Full name")
    ap.add_argument("--email", help="Email address (login)")
    ap.add_argument("--password", help="Password (min 8 chars). Omit to be prompted.")
    ap.add_argument("--role", default="user", help="Role (default: user; e.g. admin)")
    args = ap.parse_args()

    name = args.name or input("Full name: ").strip()
    email = args.email or input("Email: ").strip()

    if not name:
        sys.exit("Error: full name is required.")
    if not valid_email(email):
        sys.exit("Error: please provide a valid email address.")

    password = args.password
    if not password:
        password = getpass.getpass("Password (min 8 chars): ")
        confirm = getpass.getpass("Confirm password: ")
        if password != confirm:
            sys.exit("Error: passwords do not match.")

    problem = password_problem(password)
    if problem:
        sys.exit(f"Error: {problem}")

    try:
        user = db.create_user(name, email, password, role=args.role)
    except ValueError as e:           # duplicate email
        sys.exit(f"Error: {e}")
    except RuntimeError as e:          # bcrypt missing
        sys.exit(f"Error: {e}")

    print(f"Created user #{user['id']}: {user['full_name']} <{user['email']}> "
          f"(role: {user['role']}).")


if __name__ == "__main__":
    main()
