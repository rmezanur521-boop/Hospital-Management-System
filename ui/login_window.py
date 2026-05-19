# ui/login_window.py - Login Screen

import customtkinter as ctk
from auth.auth_manager import AuthManager
from utils.validators import validate_email


class LoginWindow(ctk.CTk):
    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.title("Hospital Management System — Login")
        self.geometry("500x600")
        self.resizable(False, False)
        self.configure(fg_color="#F0F4F8")

        self._build_ui()
        self.center_window()

    def center_window(self):
        self.update_idletasks()
        w = self.winfo_width()
        h = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (w // 2)
        y = (self.winfo_screenheight() // 2) - (h // 2)
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color="#1A73E8", corner_radius=0, height=140)
        header.pack(fill="x")
        header.pack_propagate(False)

        ctk.CTkLabel(
            header, text="🏥", font=ctk.CTkFont(size=40)
        ).pack(pady=(20, 2))
        ctk.CTkLabel(
            header, text="Hospital Management System",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="white"
        ).pack()

        # Form card
        card = ctk.CTkFrame(self, fg_color="white", corner_radius=16)
        card.pack(padx=50, pady=30, fill="both", expand=True)

        ctk.CTkLabel(
            card, text="Welcome Back",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="#1A73E8"
        ).pack(pady=(30, 5))

        ctk.CTkLabel(
            card, text="Sign in to your account",
            font=ctk.CTkFont(size=13),
            text_color="#666666"
        ).pack(pady=(0, 20))

        # Email
        ctk.CTkLabel(card, text="Email Address", anchor="w",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color="#333333").pack(padx=30, fill="x")
        self.email_entry = ctk.CTkEntry(
            card, placeholder_text="Enter your email",
            height=42, corner_radius=8,
            border_color="#CCCCCC", fg_color="#F9F9F9"
        )
        self.email_entry.pack(padx=30, pady=(4, 12), fill="x")

        # Password
        ctk.CTkLabel(card, text="Password", anchor="w",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color="#333333").pack(padx=30, fill="x")
        self.password_entry = ctk.CTkEntry(
            card, placeholder_text="Enter your password",
            show="*", height=42, corner_radius=8,
            border_color="#CCCCCC", fg_color="#F9F9F9"
        )
        self.password_entry.pack(padx=30, pady=(4, 16), fill="x")

        # Error label
        self.error_label = ctk.CTkLabel(
            card, text="", font=ctk.CTkFont(size=12),
            text_color="red"
        )
        self.error_label.pack()

        # Login button
        self.login_btn = ctk.CTkButton(
            card, text="Sign In", height=44,
            corner_radius=8, font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#1A73E8", hover_color="#1558B0",
            command=self._handle_login
        )
        self.login_btn.pack(padx=30, pady=(8, 12), fill="x")

        # Register link
        reg_frame = ctk.CTkFrame(card, fg_color="transparent")
        reg_frame.pack()
        ctk.CTkLabel(
            reg_frame, text="Don't have an account?",
            font=ctk.CTkFont(size=12), text_color="#666666"
        ).pack(side="left")
        ctk.CTkButton(
            reg_frame, text="Register", fg_color="transparent",
            text_color="#1A73E8", hover_color="#EEF4FF",
            font=ctk.CTkFont(size=12, weight="bold"),
            width=70, height=28,
            command=self._open_register
        ).pack(side="left")

        # Bind Enter key
        self.bind("<Return>", lambda e: self._handle_login())

    def _handle_login(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()

        if not email or not password:
            self.error_label.configure(text="Please fill in all fields.")
            return
        if not validate_email(email):
            self.error_label.configure(text="Invalid email format.")
            return

        self.login_btn.configure(state="disabled", text="Signing in...")
        self.update()

        success, message = AuthManager.login(email, password)

        if success:
            self.destroy()
            self._open_dashboard()
        else:
            self.error_label.configure(text=message)
            self.login_btn.configure(state="normal", text="Sign In")

    def _open_dashboard(self):
        from ui.dashboard import Dashboard
        app = Dashboard()
        app.mainloop()

    def _open_register(self):
        from ui.register_window import RegisterWindow
        RegisterWindow(self)