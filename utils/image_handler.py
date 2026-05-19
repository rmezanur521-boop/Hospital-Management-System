# utils/image_handler.py - Image Upload & Processing

import os
import shutil
from PIL import Image
from datetime import datetime
import config


def ensure_dirs():
    """Create upload directories if not exist."""
    for path in config.UPLOAD_DIRS.values():
        if not path.endswith('.png'):
            os.makedirs(path, exist_ok=True)


def save_image(source_path: str, category: str, user_id: int) -> str:
    """Save and resize image, return saved path."""
    ensure_dirs()
    ext = os.path.splitext(source_path)[1].lower()
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    filename = f"{category}_{user_id}_{timestamp}{ext}"
    dest_dir = config.UPLOAD_DIRS.get(category, "assets/uploads")
    dest_path = os.path.join(dest_dir, filename)

    try:
        img = Image.open(source_path)
        if category == "doctor_photos":
            img = img.resize((300, 300), Image.LANCZOS)
        elif category == "prescriptions":
            img.thumbnail((1200, 1600), Image.LANCZOS)
        img.save(dest_path, quality=90)
        return dest_path
    except Exception as e:
        print(f"Image save error: {e}")
        shutil.copy2(source_path, dest_path)
        return dest_path


def load_ctk_image(path: str, size=(100, 100)):
    """Load image for CustomTkinter display."""
    import customtkinter as ctk
    try:
        if path and os.path.exists(path):
            pil_img = Image.open(path).resize(size, Image.LANCZOS)
        else:
            default = config.UPLOAD_DIRS['default_avatar']
            if os.path.exists(default):
                pil_img = Image.open(default).resize(size, Image.LANCZOS)
            else:
                pil_img = Image.new('RGB', size, color='#CCCCCC')
        return ctk.CTkImage(light_image=pil_img, size=size)
    except Exception as e:
        print(f"Image load error: {e}")
        return None