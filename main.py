# main.py - Hospital Management System Entry Point

import utils.http_session
import utils.transport
import utils.session
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from utils.image_handler import ensure_dirs
from database.connection import get_db


def initialize_database():
    """Run schema.sql to create tables if not exists."""
    try:
        db = get_db()
        cursor = db.get_cursor()
        schema_path = os.path.join(os.path.dirname(__file__), 'database', 'schema.sql')
        with open(schema_path, 'r') as f:
            sql = f.read()
        # Execute each statement
        statements = [s.strip() for s in sql.split(';') if s.strip()]
        for stmt in statements:
            try:
                cursor.execute(stmt)
            except Exception:
                pass  # Table already exists, skip
        db.commit()
        print("✅ Database initialized.")
    except Exception as e:
        print(f"❌ Database init error: {e}")
        raise


def main():
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    # Setup
    ensure_dirs()

    # Create default avatar if missing
    avatar_path = "assets/default_avatar.png"
    if not os.path.exists(avatar_path):
        from PIL import Image, ImageDraw
        img = Image.new('RGB', (200, 200), color='#1A73E8')
        draw = ImageDraw.Draw(img)
        draw.ellipse([50, 40, 150, 130], fill='white')
        draw.ellipse([30, 120, 170, 220], fill='white')
        img.save(avatar_path)

    # Initialize DB
    initialize_database()

    # Launch login
    from ui.login_window import LoginWindow
    app = LoginWindow()
    app.mainloop()


if __name__ == "__main__":
    main()