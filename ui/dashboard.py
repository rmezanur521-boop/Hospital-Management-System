# ui/dashboard.py - Main Dashboard with Role-Based Navigation

import customtkinter as ctk
from auth.auth_manager import AuthManager
import config


class Dashboard(ctk.CTk):
    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.user = AuthManager.get_current_user()
        self.role = AuthManager.get_role()

        self.title(f"{config.APP_CONFIG['app_name']} — {self.role.capitalize()} Dashboard")
        self.geometry(config.APP_CONFIG['window_size'])
        self.minsize(*config.APP_CONFIG['min_size'])
        self.configure(fg_color="#F0F4F8")

        self.current_frame = None
        self._build_layout()
        self._load_default_panel()
        self.center_window()

    def center_window(self):
        self.update_idletasks()
        w = self.winfo_width()
        h = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (w // 2)
        y = (self.winfo_screenheight() // 2) - (h // 2)
        self.geometry(f"+{x}+{y}")

    def _build_layout(self):
        # Sidebar
        self.sidebar = ctk.CTkFrame(
            self, width=220, corner_radius=0,
            fg_color="#1A73E8"
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # App logo/name in sidebar
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="#1558B0", corner_radius=0, height=80)
        logo_frame.pack(fill="x")
        logo_frame.pack_propagate(False)
        ctk.CTkLabel(
            logo_frame, text="🏥 HMS",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="white"
        ).pack(expand=True)

        # User info
        user_frame = ctk.CTkFrame(self.sidebar, fg_color="#1565C7", corner_radius=10)
        user_frame.pack(padx=12, pady=12, fill="x")
        ctk.CTkLabel(
            user_frame,
            text=f"👤 {self.user['full_name'][:20]}",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="white", wraplength=180
        ).pack(pady=(8, 2))
        ctk.CTkLabel(
            user_frame,
            text=f"Role: {self.role.capitalize()}",
            font=ctk.CTkFont(size=11),
            text_color="#BDD7FF"
        ).pack(pady=(0, 8))

        # Navigation buttons
        ctk.CTkLabel(
            self.sidebar, text="NAVIGATION",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color="#BDD7FF"
        ).pack(pady=(10, 4), padx=15, anchor="w")

        self.nav_buttons = {}
        self._build_nav_buttons()

        # Logout at bottom
        ctk.CTkButton(
            self.sidebar, text="🚪  Logout",
            fg_color="#C0392B", hover_color="#922B21",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=40, corner_radius=8,
            command=self._logout
        ).pack(side="bottom", padx=12, pady=20, fill="x")

        # Main content area
        self.main_area = ctk.CTkFrame(self, fg_color="#F0F4F8", corner_radius=0)
        self.main_area.pack(side="right", fill="both", expand=True)

    def _build_nav_buttons(self):
        nav_map = {
            "admin": [
                ("🏠  Dashboard", "home"),
                ("👥  Manage Users", "users"),
                ("📅  Appointments", "appointments"),
            ],
            "doctor": [
                ("🏠  Dashboard", "home"),
                ("👤  My Profile", "profile"),
                ("📅  My Appointments", "appointments"),
            ],
            "patient": [
                ("🏠  Dashboard", "home"),
                ("👤  My Profile", "profile"),
                ("📅  My Appointments", "appointments"),
                ("💊  Prescriptions", "prescriptions"),
            ],
        }

        for label, key in nav_map.get(self.role, []):
            btn = ctk.CTkButton(
                self.sidebar, text=label,
                fg_color="transparent", hover_color="#1558B0",
                anchor="w", font=ctk.CTkFont(size=13),
                height=42, corner_radius=8,
                text_color="white",
                command=lambda k=key: self._navigate(k)
            )
            btn.pack(padx=12, pady=3, fill="x")
            self.nav_buttons[key] = btn

    def _navigate(self, key):
        # Highlight active button
        for k, btn in self.nav_buttons.items():
            btn.configure(fg_color="#1558B0" if k == key else "transparent")

        # Clear main area
        for widget in self.main_area.winfo_children():
            widget.destroy()

        # Load panel
        if self.role == "admin":
            self._load_admin_panel(key)
        elif self.role == "doctor":
            self._load_doctor_panel(key)
        elif self.role == "patient":
            self._load_patient_panel(key)

    def _load_admin_panel(self, key):
        if key == "home":
            from ui.admin.admin_panel import AdminHome
            AdminHome(self.main_area).pack(fill="both", expand=True)
        elif key == "users":
            from ui.admin.manage_users import ManageUsers
            ManageUsers(self.main_area).pack(fill="both", expand=True)
        elif key == "appointments":
            from ui.admin.manage_appointments import ManageAppointments
            ManageAppointments(self.main_area).pack(fill="both", expand=True)

    def _load_doctor_panel(self, key):
        if key == "home":
            from ui.doctor.doctor_panel import DoctorHome
            DoctorHome(self.main_area).pack(fill="both", expand=True)
        elif key == "profile":
            from ui.doctor.doctor_profile import DoctorProfile
            DoctorProfile(self.main_area).pack(fill="both", expand=True)
        elif key == "appointments":
            from ui.doctor.doctor_appointments import DoctorAppointments
            DoctorAppointments(self.main_area).pack(fill="both", expand=True)

    def _load_patient_panel(self, key):
        if key == "home":
            from ui.patient.patient_panel import PatientHome
            PatientHome(self.main_area).pack(fill="both", expand=True)
        elif key == "profile":
            from ui.patient.patient_profile import PatientProfile
            PatientProfile(self.main_area).pack(fill="both", expand=True)
        elif key == "appointments":
            from ui.patient.patient_appointments import PatientAppointments
            PatientAppointments(self.main_area).pack(fill="both", expand=True)
        elif key == "prescriptions":
            from ui.patient.patient_prescriptions import PatientPrescriptions
            PatientPrescriptions(self.main_area).pack(fill="both", expand=True)

    def _load_default_panel(self):
        self._navigate("home")

    def _logout(self):
        AuthManager.logout()
        self.destroy()
        from ui.login_window import LoginWindow
        LoginWindow().mainloop()