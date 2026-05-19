# utils/validators.py - Input Validation Helpers

import re


def validate_email(email: str) -> bool:
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w{2,}$'
    return bool(re.match(pattern, email.strip()))


def validate_phone(phone: str) -> bool:
    pattern = r'^\+?[\d\s\-]{7,15}$'
    return bool(re.match(pattern, phone.strip()))


def validate_password(password: str) -> tuple:
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
    return True, "OK"


def validate_name(name: str) -> bool:
    return len(name.strip()) >= 2


def show_error(widget_or_label, message: str):
    """Update a CTkLabel with error message in red."""
    try:
        widget_or_label.configure(text=message, text_color="red")
    except Exception:
        pass


def show_success(widget_or_label, message: str):
    """Update a CTkLabel with success message in green."""
    try:
        widget_or_label.configure(text=message, text_color="green")
    except Exception:
        pass