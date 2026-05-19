# ui/patient/patient_profile.py - Patient Profile Management

import customtkinter as ctk
from database.connection import get_db
from auth.auth_manager import AuthManager


class PatientProfile(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="#F0F4F8", corner_radius=0)
        self.user = AuthManager.get_current_user()
        self.profile_data = self._load_profile()
        self._build_ui()

    def _load_profile(self):
        try:
            db = get_db()
            cur = db.get_cursor()
            cur.execute("SELECT * FROM patient_profiles WHERE user_id=%s", (self.user['id'],))
            return dict(cur.fetchone() or {})
        except Exception:
            return {}

    def _build_ui(self):
        title_frame = ctk.CTkFrame(self, fg_color="white", corner_radius=0, height=70)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)
        ctk.CTkLabel(
            title_frame, text="My Profile",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#1A73E8"
        ).pack(side="left", padx=25, pady=20)

        content = ctk.CTkScrollableFrame(self, fg_color="#F0F4F8")
        content.pack(fill="both", expand=True)

        # Left: avatar + basic info
        left = ctk.CTkFrame(content, fg_color="white", corner_radius=12, width=260)
        left.pack(side="left", padx=(25, 10), pady=20, fill="y")
        left.pack_propagate(False)

        ctk.CTkLabel(left, text="👤",
                     font=ctk.CTkFont(size=60)).pack(pady=(30, 5))
        ctk.CTkLabel(left, text=self.user['full_name'],
                     font=ctk.CTkFont(size=14, weight="bold"),
                     text_color="#1A73E8", wraplength=220).pack(pady=2)
        ctk.CTkLabel(left, text=self.user['email'],
                     font=ctk.CTkFont(size=11), text_color="#666666").pack()
        ctk.CTkLabel(left, text=f"📞 {self.user.get('phone', 'N/A')}",
                     font=ctk.CTkFont(size=12), text_color="#444444").pack(pady=(5, 20))

        # Right: Edit form
        right = ctk.CTkFrame(content, fg_color="white", corner_radius=12)
        right.pack(side="left", padx=(0, 25), pady=20, fill="both", expand=True)

        ctk.CTkLabel(right, text="Personal Information",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color="#1A73E8").pack(padx=25, pady=(20, 15), anchor="w")

        fields = [
            ("Date of Birth (YYYY-MM-DD)", "date_of_birth"),
            ("Blood Group", "blood_group"),
            ("Emergency Contact", "emergency_contact"),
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

        # Gender
        ctk.CTkLabel(right, text="Gender", anchor="w",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color="#333333").pack(padx=25, fill="x")
        self.gender_var = ctk.StringVar(value=self.profile_data.get('gender') or 'Male')
        gender_frame = ctk.CTkFrame(right, fg_color="transparent")
        gender_frame.pack(padx=25, pady=(4, 12), fill="x")
        for g in ["Male", "Female", "Other"]:
            ctk.CTkRadioButton(gender_frame, text=g,
                               variable=self.gender_var, value=g).pack(side="left", padx=12)

        # Address
        ctk.CTkLabel(right, text="Address", anchor="w",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color="#333333").pack(padx=25, fill="x")
        self.address_text = ctk.CTkTextbox(right, height=70, corner_radius=8,
                                            border_color="#CCCCCC", fg_color="#F9F9F9")
        self.address_text.insert("1.0", self.profile_data.get('address') or '')
        self.address_text.pack(padx=25, pady=(4, 15), fill="x")

        self.msg_label = ctk.CTkLabel(right, text="", font=ctk.CTkFont(size=12))
        self.msg_label.pack()

        ctk.CTkButton(
            right, text="💾  Save Profile",
            fg_color="#1A73E8", hover_color="#1558B0",
            height=42, corner_radius=8,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._save_profile
        ).pack(padx=25, pady=(5, 25), fill="x")

    def _save_profile(self):
        try:
            db = get_db()
            cur = db.get_cursor()
            dob = self.entries['date_of_birth'].get().strip() or None
            cur.execute("""
                UPDATE patient_profiles SET
                    date_of_birth=%s, gender=%s, blood_group=%s,
                    address=%s, emergency_contact=%s, updated_at=CURRENT_TIMESTAMP
                WHERE user_id=%s
            """, (
                dob,
                self.gender_var.get(),
                self.entries['blood_group'].get().strip(),
                self.address_text.get("1.0", "end").strip(),
                self.entries['emergency_contact'].get().strip(),
                self.user['id']
            ))
            db.commit()
            self.msg_label.configure(text="✅ Profile saved successfully.", text_color="green")
        except Exception as e:
            self.msg_label.configure(text=f"Error: {e}", text_color="red")