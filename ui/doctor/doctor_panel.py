# ui/doctor/doctor_panel.py - Doctor Home

import customtkinter as ctk
from database.connection import get_db
from auth.auth_manager import AuthManager


class DoctorHome(ctk.CTkFrame):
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
            text=f"Welcome, Dr. {self.user['full_name']} 👋",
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
            cur.execute("SELECT COUNT(*) as c FROM appointments WHERE doctor_id=%s", (uid,))
            total = cur.fetchone()['c']
            cur.execute("SELECT COUNT(*) as c FROM appointments WHERE doctor_id=%s AND status='pending'", (uid,))
            pending = cur.fetchone()['c']
            cur.execute("SELECT COUNT(*) as c FROM appointments WHERE doctor_id=%s AND status='approved'", (uid,))
            approved = cur.fetchone()['c']
            cur.execute(
                "SELECT COUNT(*) as c FROM appointments WHERE doctor_id=%s AND appointment_date = CURRENT_DATE",
                (uid,)
            )
            today = cur.fetchone()['c']
        except Exception:
            total = pending = approved = today = 0

        card_data = [
            ("📅 Total Appointments", total, "#2196F3", "#E3F2FD"),
            ("⏳ Pending", pending, "#FF9800", "#FFF3E0"),
            ("✅ Approved", approved, "#4CAF50", "#E8F5E9"),
            ("📆 Today", today, "#9C27B0", "#F3E5F5"),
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

        # Today's appointments
        ctk.CTkLabel(
            self, text="Today's Appointments",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#333333"
        ).pack(padx=25, pady=(10, 5), anchor="w")

        table = ctk.CTkScrollableFrame(self, fg_color="white", corner_radius=12)
        table.pack(padx=25, pady=(0, 20), fill="both", expand=True)

        headers = ["#", "Patient", "Time", "Reason", "Status"]
        widths = [50, 200, 100, 280, 100]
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
                SELECT a.id, p.full_name, a.appointment_time, a.reason, a.status
                FROM appointments a
                JOIN users p ON a.patient_id = p.id
                WHERE a.doctor_id = %s AND a.appointment_date = CURRENT_DATE
                ORDER BY a.appointment_time
            """, (self.user['id'],))
            rows = cur.fetchall()

            status_colors = {'pending': '#FF9800', 'approved': '#4CAF50',
                             'cancelled': '#F44336', 'completed': '#2196F3'}
            for i, row in enumerate(rows, 1):
                bg = "#FAFAFA" if i % 2 == 0 else "white"
                values = [str(row['id']), row['full_name'][:25],
                          str(row['appointment_time'])[:5],
                          (row.get('reason') or '')[:40],
                          row['status'].upper()]
                for j, (val, w) in enumerate(zip(values, widths)):
                    color = status_colors.get(row['status'], '#333') if j == 4 else '#333333'
                    ctk.CTkLabel(
                        table, text=val, width=w,
                        font=ctk.CTkFont(size=12),
                        text_color=color, fg_color=bg
                    ).grid(row=i, column=j, padx=1, pady=1, sticky="ew")

            if not rows:
                ctk.CTkLabel(
                    table, text="No appointments today.",
                    font=ctk.CTkFont(size=13), text_color="#888888"
                ).grid(row=1, column=0, columnspan=5, pady=20)

        except Exception as e:
            ctk.CTkLabel(table, text=f"Error: {e}", text_color="red").grid(
                row=1, column=0, columnspan=5)