# ui/register_window.py - User Registration (FIXED)

import customtkinter as ctk
from auth.auth_manager import AuthManager
from utils.validators import validate_email, validate_password, validate_phone


class RegisterWindow(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)

        self.title("Register — Hospital Management System")
        self.geometry("520x700")
        self.minsize(520, 700)
        self.resizable(True, True)
        self.configure(fg_color="#F0F4F8")
        self.grab_set()
        self._build_ui()
        self.center_window()

    def center_window(self):
        self.update_idletasks()
        w, h = 520, 700
        x = (self.winfo_screenwidth() // 2) - (w // 2)
        y = (self.winfo_screenheight() // 2) - (h // 2)
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color="#1A73E8", corner_radius=0, height=70)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(
            header, text="🏥  Create New Account",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="white"
        ).pack(expand=True)

        # Scrollable card so nothing gets cut off
        scroll = ctk.CTkScrollableFrame(self, fg_color="#F0F4F8", corner_radius=0)
        scroll.pack(fill="both", expand=True, padx=0, pady=0)

        card = ctk.CTkFrame(scroll, fg_color="white", corner_radius=16)
        card.pack(padx=30, pady=20, fill="both", expand=True)

        fields = [
            ("Full Name",        "full_name", "Enter your full name",    False),
            ("Email Address",    "email",     "Enter your email",        False),
            ("Phone Number",     "phone",     "Enter phone number",      False),
            ("Password",         "password",  "Minimum 6 characters",    True),
            ("Confirm Password", "confirm",   "Repeat your password",    True),
        ]

        self.entries = {}
        for label, key, placeholder, secret in fields:
            ctk.CTkLabel(
                card, text=label, anchor="w",
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color="#333333"
            ).pack(padx=25, pady=(10, 2), fill="x")

            entry = ctk.CTkEntry(
                card,
                placeholder_text=placeholder,
                show="*" if secret else "",
                height=42,
                corner_radius=8,
                border_color="#CCCCCC",
                fg_color="#F9F9F9"
            )
            entry.pack(padx=25, pady=(0, 2), fill="x")
            self.entries[key] = entry

        # Role selector
        ctk.CTkLabel(
            card, text="Register As", anchor="w",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#333333"
        ).pack(padx=25, pady=(12, 4), fill="x")

        self.role_var = ctk.StringVar(value="patient")
        role_frame = ctk.CTkFrame(card, fg_color="#F0F4FF", corner_radius=8)
        role_frame.pack(padx=25, pady=(0, 12), fill="x")

        for role in ["patient", "doctor"]:
            ctk.CTkRadioButton(
                role_frame,
                text=role.capitalize(),
                variable=self.role_var,
                value=role,
                font=ctk.CTkFont(size=13)
            ).pack(side="left", padx=20, pady=10)

        # Message label
        self.msg_label = ctk.CTkLabel(
            card, text="",
            font=ctk.CTkFont(size=12)
        )
        self.msg_label.pack(pady=(4, 4))

        # ✅ Register button — always visible
        ctk.CTkButton(
            card,
            text="✅  Create Account",
            height=46,
            corner_radius=8,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color="#1A73E8",
            hover_color="#1558B0",
            command=self._handle_register
        ).pack(padx=25, pady=(6, 10), fill="x")

        # Back to login
        ctk.CTkButton(
            card,
            text="← Back to Login",
            height=36,
            corner_radius=8,
            font=ctk.CTkFont(size=13),
            fg_color="transparent",
            text_color="#1A73E8",
            hover_color="#EEF4FF",
            command=self.destroy
        ).pack(padx=25, pady=(0, 20), fill="x")

    def _handle_register(self):
        data = {k: v.get().strip() for k, v in self.entries.items()}

        if not all(data.values()):
            self.msg_label.configure(text="⚠️  All fields are required.", text_color="red")
            return
        if not validate_email(data['email']):
            self.msg_label.configure(text="⚠️  Invalid email address.", text_color="red")
            return
        valid_pw, pw_msg = validate_password(data['password'])
        if not valid_pw:
            self.msg_label.configure(text=f"⚠️  {pw_msg}", text_color="red")
            return
        if data['password'] != data['confirm']:
            self.msg_label.configure(text="⚠️  Passwords do not match.", text_color="red")
            return
        if not validate_phone(data['phone']):
            self.msg_label.configure(text="⚠️  Invalid phone number.", text_color="red")
            return

        success, message = AuthManager.register_user(
            full_name=data['full_name'],
            email=data['email'],
            password=data['password'],
            role=self.role_var.get(),
            phone=data['phone']
        )

        if success:
            self.msg_label.configure(text="✅  " + message, text_color="green")
            self.after(1500, self.destroy)
        else:
            self.msg_label.configure(text="❌  " + message, text_color="red")