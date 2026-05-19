# ui/patient/patient_panel.py - Patient Home Dashboard

import customtkinter as ctk
from database.connection import get_db
from auth.auth_manager import AuthManager


class PatientHome(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="#F0F4F8", corner_radius=0)
        self.user = AuthManager.get_current_user()
        self._build_ui()

    def _build_ui(self):
        title_frame = ctk.CTkFrame(self, fg_color="white", corner_radius=0, height=70)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)
        ctk.CTkLabel(
            title_frame,
            text=f"Welcome, {self.user['full_name']} 👋",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="#1A73E8"
        ).pack(side="left", padx=25, pady=20)

        # Stats
        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.pack(padx=25, pady=20, fill="x")

        try:
            db = get_db()
            cur = db.get_cursor()
            uid = self.user['id']
            cur.execute("SELECT COUNT(*) as c FROM appointments WHERE patient_id=%s", (uid,))
            total = cur.fetchone()['c']
            cur.execute("SELECT COUNT(*) as c FROM appointments WHERE patient_id=%s AND status='pending'", (uid,))
            pending = cur.fetchone()['c']
            cur.execute("SELECT COUNT(*) as c FROM appointments WHERE patient_id=%s AND status='approved'", (uid,))
            upcoming = cur.fetchone()['c']
            cur.execute("SELECT COUNT(*) as c FROM prescriptions WHERE patient_id=%s", (uid,))
            prescriptions = cur.fetchone()['c']
        except Exception:
            total = pending = upcoming = prescriptions = 0

        card_data = [
            ("📅 Total Appointments", total, "#2196F3", "#E3F2FD"),
            ("⏳ Pending", pending, "#FF9800", "#FFF3E0"),
            ("✅ Upcoming", upcoming, "#4CAF50", "#E8F5E9"),
            ("💊 Prescriptions", prescriptions, "#9C27B0", "#F3E5F5"),
        ]
        for i, (label, value, color, bg) in enumerate(card_data):
            card = ctk.CTkFrame(stats_frame, fg_color=bg, corner_radius=12, height=110)
            card.grid(row=0, column=i, padx=10, sticky="ew")
            stats_frame.grid_columnconfigure(i, weight=1)
            card.pack_propagate(False)
            ctk.CTkLabel(card, text=str(value),
                         font=ctk.CTkFont(size=36, weight="bold"),
                         text_color=color).pack(pady=(15, 2))
            ctk.CTkLabel(card, text=label,
                         font=ctk.CTkFont(size=12),
                         text_color="#555555").pack()

        # Upcoming appointments
        ctk.CTkLabel(
            self, text="Upcoming Appointments",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#333333"
        ).pack(padx=25, pady=(10, 5), anchor="w")

        table = ctk.CTkScrollableFrame(self, fg_color="white", corner_radius=12)
        table.pack(padx=25, pady=(0, 20), fill="both", expand=True)

        headers = ["#", "Doctor", "Specialization", "Date", "Time", "Status"]
        widths = [50, 200, 180, 110, 80, 100]
        for j, (h, w) in enumerate(zip(headers, widths)):
            ctk.CTkLabel(
                table, text=h, width=w,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="white", fg_color="#1A73E8"
            ).grid(row=0, column=j, padx=1, pady=1, sticky="ew")

        try:
            db = get_db()
            cur = db.get_cursor()
            cur.execute("""
                SELECT a.id, d.full_name, dp.specialization,
                       a.appointment_date, a.appointment_time, a.status
                FROM appointments a
                JOIN users d ON a.doctor_id = d.id
                LEFT JOIN doctor_profiles dp ON d.id = dp.user_id
                WHERE a.patient_id = %s AND a.status IN ('pending','approved')
                  AND a.appointment_date >= CURRENT_DATE
                ORDER BY a.appointment_date, a.appointment_time
            """, (self.user['id'],))
            rows = cur.fetchall()

            status_colors = {'pending': '#FF9800', 'approved': '#4CAF50'}
            for i, row in enumerate(rows, 1):
                bg = "#FAFAFA" if i % 2 == 0 else "white"
                values = [str(row['id']), row['full_name'][:25],
                          (row.get('specialization') or 'General')[:22],
                          str(row['appointment_date']),
                          str(row['appointment_time'])[:5],
                          row['status'].upper()]
                for j, (val, w) in enumerate(zip(values, widths)):
                    color = status_colors.get(row['status'], '#333') if j == 5 else '#333333'
                    ctk.CTkLabel(
                        table, text=val, width=w,
                        font=ctk.CTkFont(size=12),
                        text_color=color, fg_color=bg
                    ).grid(row=i, column=j, padx=1, pady=1, sticky="ew")

            if not rows:
                ctk.CTkLabel(table, text="No upcoming appointments.",
                             font=ctk.CTkFont(size=13),
                             text_color="#888888").grid(row=1, column=0, columnspan=6, pady=20)
        except Exception as e:
            ctk.CTkLabel(table, text=f"Error: {e}", text_color="red").grid(
                row=1, column=0, columnspan=6)