# ui/doctor/doctor_profile.py - Doctor Profile with Image Upload

import customtkinter as ctk
from tkinter import filedialog
from database.connection import get_db
from auth.auth_manager import AuthManager
from utils.image_handler import save_image, load_ctk_image


class DoctorProfile(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="#F0F4F8", corner_radius=0)
        self.user = AuthManager.get_current_user()
        self.profile_data = self._load_profile()
        self.new_image_path = None
        self._build_ui()

    def _load_profile(self):
        try:
            db = get_db()
            cur = db.get_cursor()
            cur.execute(
                "SELECT * FROM doctor_profiles WHERE user_id=%s", (self.user['id'],)
            )
            return dict(cur.fetchone() or {})
        except Exception:
            return {}

    def _build_ui(self):
        # Title
        title_frame = ctk.CTkFrame(self, fg_color="white", corner_radius=0, height=70)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)
        ctk.CTkLabel(
            title_frame, text="My Profile",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#1A73E8"
        ).pack(side="left", padx=25, pady=20)

        # Scrollable content
        content = ctk.CTkScrollableFrame(self, fg_color="#F0F4F8", corner_radius=0)
        content.pack(fill="both", expand=True, padx=0, pady=0)

        # Two-column layout
        left = ctk.CTkFrame(content, fg_color="white", corner_radius=12, width=280)
        left.pack(side="left", padx=(25, 10), pady=20, fill="y")
        left.pack_propagate(False)

        right = ctk.CTkFrame(content, fg_color="white", corner_radius=12)
        right.pack(side="left", padx=(0, 25), pady=20, fill="both", expand=True)

        # Left: Photo
        ctk.CTkLabel(left, text="Profile Photo",
                     font=ctk.CTkFont(size=14, weight="bold"),
                     text_color="#333333").pack(pady=(20, 10))

        img_path = self.profile_data.get('profile_image')
        self.photo_label = ctk.CTkLabel(left, text="")
        ctk.img = load_ctk_image(img_path, (160, 160))
        if ctk.img:
            self.photo_label.configure(image=ctk.img)
        self.photo_label.pack(pady=5)

        ctk.CTkButton(
            left, text="📷  Upload Photo",
            fg_color="#1A73E8", hover_color="#1558B0",
            height=36, corner_radius=8,
            command=self._upload_photo
        ).pack(padx=20, pady=(10, 5), fill="x")

        # Basic info
        ctk.CTkLabel(left, text=f"Dr. {self.user['full_name']}",
                     font=ctk.CTkFont(size=14, weight="bold"),
                     text_color="#1A73E8", wraplength=220).pack(pady=(15, 2))
        ctk.CTkLabel(left, text=self.user['email'],
                     font=ctk.CTkFont(size=11), text_color="#666666").pack()
        ctk.CTkLabel(left, text=f"📞 {self.user.get('phone', 'N/A')}",
                     font=ctk.CTkFont(size=12), text_color="#444444").pack(pady=(5, 20))

        # Right: Edit form
        ctk.CTkLabel(right, text="Professional Details",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color="#1A73E8").pack(padx=25, pady=(20, 15), anchor="w")

        fields = [
            ("Specialization", "specialization"),
            ("Qualification", "qualification"),
            ("Years of Experience", "experience_years"),
            ("Available Days", "available_days"),
        ]
        self.entries = {}
        for label, key in fields:
            ctk.CTkLabel(right, text=label, anchor="w",
                         font=ctk.CTkFont(size=13, weight="bold"),
                         text_color="#333333").pack(padx=25, fill="x")
            entry = ctk.CTkEntry(right, height=40, corner_radius=8,
                                  border_color="#CCCCCC", fg_color="#F9F9F9")
            entry.insert(0, str(self.profile_data.get(key) or ''))
            entry.pack(padx=25, pady=(4, 12), fill="x")
            self.entries[key] = entry

        ctk.CTkLabel(right, text="Bio / About", anchor="w",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color="#333333").pack(padx=25, fill="x")
        self.bio_text = ctk.CTkTextbox(right, height=90, corner_radius=8,
                                        border_color="#CCCCCC", fg_color="#F9F9F9")
        self.bio_text.insert("1.0", self.profile_data.get('bio') or '')
        self.bio_text.pack(padx=25, pady=(4, 15), fill="x")

        self.msg_label = ctk.CTkLabel(right, text="", font=ctk.CTkFont(size=12))
        self.msg_label.pack()

        ctk.CTkButton(
            right, text="💾  Save Profile",
            fg_color="#1A73E8", hover_color="#1558B0",
            height=42, corner_radius=8,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._save_profile
        ).pack(padx=25, pady=(5, 25), fill="x")

    def _upload_photo(self):
        path = filedialog.askopenfilename(
            title="Select Profile Photo",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp")]
        )
        if path:
            self.new_image_path = path
            img = load_ctk_image(path, (160, 160))
            if img:
                ctk.img = img
                self.photo_label.configure(image=img)

    def _save_profile(self):
        try:
            saved_path = self.profile_data.get('profile_image')
            if self.new_image_path:
                saved_path = save_image(self.new_image_path, 'doctor_photos', self.user['id'])

            db = get_db()
            cur = db.get_cursor()
            cur.execute("""
                UPDATE doctor_profiles SET
                    specialization=%s, qualification=%s,
                    experience_years=%s, available_days=%s,
                    bio=%s, profile_image=%s, updated_at=CURRENT_TIMESTAMP
                WHERE user_id=%s
            """, (
                self.entries['specialization'].get().strip(),
                self.entries['qualification'].get().strip(),
                self.entries['experience_years'].get().strip() or 0,
                self.entries['available_days'].get().strip(),
                self.bio_text.get("1.0", "end").strip(),
                saved_path,
                self.user['id']
            ))
            db.commit()
            self.msg_label.configure(text="✅ Profile saved successfully.", text_color="green")
        except Exception as e:
            self.msg_label.configure(text=f"Error: {e}", text_color="red")