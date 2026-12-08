import os
import time
import sqlite3
import hashlib
import streamlit as st

DB_PATH = "users.db"


def init_db():
    """Creates the local SQLite tables for users and temporary OAuth handshakes."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS oauth_pending (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            ts REAL NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def mark_google_login_pending():
    """Marks that the user explicitly clicked 'Continue with Google' in this tab."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("INSERT OR REPLACE INTO oauth_pending (id, ts) VALUES (1, ?)", (time.time(),))
    conn.commit()
    conn.close()


def _consume_google_login_pending(max_age_seconds: int = 180) -> bool:
    """Returns True only if the user just returned from clicking 'Continue with Google'."""
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute("SELECT ts FROM oauth_pending WHERE id = 1").fetchone()
    if row:
        conn.execute("DELETE FROM oauth_pending WHERE id = 1")
        conn.commit()
        conn.close()
        return (time.time() - row[0]) <= max_age_seconds
    conn.close()
    return False


def _hash_password(password: str, salt: bytes) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000).hex()


def register_user(name: str, email: str, password: str) -> tuple[bool, str]:
    """Registers a new email/password user."""
    if not name.strip() or not email.strip() or len(password) < 6:
        return False, "Please enter a name, valid email, and password (min 6 characters)."
    salt = os.urandom(16)
    pw_hash = _hash_password(password, salt)
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.execute(
            "INSERT INTO users (name, email, password_hash, salt) VALUES (?, ?, ?, ?)",
            (name.strip(), email.strip().lower(), pw_hash, salt.hex()),
        )
        conn.commit()
        conn.close()
        return True, "Account created! You are now signed in."
    except sqlite3.IntegrityError:
        return False, "An account with this email already exists."


def authenticate_user(email: str, password: str) -> tuple[bool, dict | str]:
    """Verifies email and password against SQLite."""
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT name, email, password_hash, salt FROM users WHERE email = ?",
        (email.strip().lower(),),
    ).fetchone()
    conn.close()

    if not row:
        return False, "No account found with that email."

    name, db_email, db_hash, salt_hex = row
    if _hash_password(password, bytes.fromhex(salt_hex)) == db_hash:
        return True, {"name": name, "email": db_email, "provider": "email"}
    return False, "Incorrect password."


def get_current_user() -> dict | None:
    """
    Returns the logged-in user ONLY for the active browser tab session.
    Closing the tab/browser or opening a fresh tab always starts logged out.
    """
    # 1. If already authenticated in this tab, return the user
    if st.session_state.get("session_active"):
        if st.session_state.get("auth_user"):
            return st.session_state["auth_user"]
        try:
            if hasattr(st, "user") and st.user.is_logged_in:
                return {
                    "name": getattr(st.user, "name", "Google User"),
                    "email": getattr(st.user, "email", ""),
                    "provider": "google",
                }
        except Exception:
            pass

    # 2. Check if the user JUST returned from clicking "Continue with Google"
    try:
        if hasattr(st, "user") and st.user.is_logged_in:
            if _consume_google_login_pending():
                user = {
                    "name": getattr(st.user, "name", "Google User"),
                    "email": getattr(st.user, "email", ""),
                    "provider": "google",
                }
                st.session_state["session_active"] = True
                st.session_state["auth_user"] = user
                return user
    except Exception:
        pass

    return None


def logout_user():
    """Logs out both Google OAuth and local email sessions."""
    st.session_state.pop("auth_user", None)
    st.session_state.pop("session_active", None)
    try:
        if hasattr(st, "user") and st.user.is_logged_in:
            st.logout()
    except Exception:
        pass