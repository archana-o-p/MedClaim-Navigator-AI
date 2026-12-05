
import sqlite3
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import secrets
import hmac

ROOT_DIR = Path(__file__).resolve().parent.parent
DATABASE_DIR = ROOT_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "medclaim.db"

PBKDF2_ITERATIONS = 600_000


def get_connection():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        conn.commit()


def hash_password(password):
    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PBKDF2_ITERATIONS
    )

    # Store salt and hash together.
    return f"pbkdf2${salt.hex()}${password_hash.hex()}"


def verify_password(password, stored_hash):
    try:
        # New PBKDF2 password format.
        if stored_hash.startswith("pbkdf2$"):
            _, salt_hex, hash_hex = stored_hash.split("$")

            salt = bytes.fromhex(salt_hex)

            password_hash = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode("utf-8"),
                salt,
                PBKDF2_ITERATIONS
            )

            return hmac.compare_digest(
                password_hash.hex(),
                hash_hex
            )

        # Optional backward compatibility for existing bcrypt accounts.
        try:
            import bcrypt

            return bcrypt.checkpw(
                password.encode("utf-8"),
                stored_hash.encode("utf-8")
            )
        except ImportError:
            return False

    except (ValueError, TypeError):
        return False


def register_user(full_name, email, password):
    full_name = full_name.strip()
    email = email.strip().lower()

    if not full_name or not email or not password:
        return False, "All fields are required."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    password_hash = hash_password(password)

    try:
        with get_connection() as conn:
            conn.execute("""
                INSERT INTO users (
                    full_name,
                    email,
                    password_hash,
                    created_at
                )
                VALUES (?, ?, ?, ?)
            """, (
                full_name,
                email,
                password_hash,
                datetime.now(timezone.utc).isoformat()
            ))

            conn.commit()

        return True, "Account created successfully."

    except sqlite3.IntegrityError:
        return False, "An account with this email already exists."

    except sqlite3.Error:
        return False, "Unable to create your account."


def authenticate_user(email, password):
    email = email.strip().lower()

    try:
        with get_connection() as conn:
            user = conn.execute("""
                SELECT *
                FROM users
                WHERE email = ?
            """, (email,)).fetchone()

        if user is None:
            return None

        password_valid = verify_password(
            password,
            user["password_hash"]
        )

        if not password_valid:
            return None

        # Upgrade an old bcrypt hash after successful login.
        if not user["password_hash"].startswith("pbkdf2$"):
            upgraded_hash = hash_password(password)

            with get_connection() as conn:
                conn.execute("""
                    UPDATE users
                    SET password_hash = ?
                    WHERE id = ?
                """, (upgraded_hash, user["id"]))
                conn.commit()

        return {
            "id": user["id"],
            "full_name": user["full_name"],
            "email": user["email"],
            "created_at": user["created_at"]
        }

    except (sqlite3.Error, ValueError, TypeError):
        return None


def get_user_by_id(user_id):
    with get_connection() as conn:
        user = conn.execute("""
            SELECT id, full_name, email, created_at
            FROM users
            WHERE id = ?
        """, (user_id,)).fetchone()

    return dict(user) if user else None
