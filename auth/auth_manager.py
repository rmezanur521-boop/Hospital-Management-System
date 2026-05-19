# auth/auth_manager.py - Login, Session, Password Management

import bcrypt
from database.connection import get_db


class AuthManager:
    _current_user = None

    @classmethod
    def login(cls, email: str, password: str):
        """Authenticate user and set session."""
        try:
            db = get_db()
            cursor = db.get_cursor()
            cursor.execute(
                "SELECT * FROM users WHERE email = %s AND is_active = TRUE",
                (email.strip(),)
            )
            user = cursor.fetchone()

            if not user:
                return False, "Email not found or account inactive."

            if bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
                cls._current_user = dict(user)
                return True, "Login successful."
            else:
                return False, "Incorrect password."
        except Exception as e:
            return False, f"Login error: {str(e)}"

    @classmethod
    def logout(cls):
        cls._current_user = None

    @classmethod
    def get_current_user(cls):
        return cls._current_user

    @classmethod
    def get_role(cls):
        if cls._current_user:
            return cls._current_user.get('role')
        return None

    @classmethod
    def get_user_id(cls):
        if cls._current_user:
            return cls._current_user.get('id')
        return None

    @staticmethod
    def hash_password(password: str) -> str:
        return bcrypt.hashpw(
            password.encode('utf-8'),
            bcrypt.gensalt(12)
        ).decode('utf-8')

    @staticmethod
    def register_user(full_name, email, password, role, phone=""):
        """Register a new user."""
        try:
            db = get_db()
            cursor = db.get_cursor()

            # Check email exists
            cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
            if cursor.fetchone():
                return False, "Email already registered."

            hashed = AuthManager.hash_password(password)
            cursor.execute(
                """INSERT INTO users (full_name, email, password_hash, role, phone)
                   VALUES (%s, %s, %s, %s, %s) RETURNING id""",
                (full_name, email, hashed, role, phone)
            )
            user_id = cursor.fetchone()['id']

            # Create profile entry
            if role == 'doctor':
                cursor.execute(
                    "INSERT INTO doctor_profiles (user_id) VALUES (%s)", (user_id,)
                )
            elif role == 'patient':
                cursor.execute(
                    "INSERT INTO patient_profiles (user_id) VALUES (%s)", (user_id,)
                )

            db.commit()
            return True, "Registration successful."
        except Exception as e:
            get_db().rollback()
            return False, f"Registration error: {str(e)}"