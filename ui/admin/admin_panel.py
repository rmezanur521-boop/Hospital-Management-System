# ui/admin/admin_panel.py - Admin Home Dashboard

import customtkinter as ctk
from database.connection import get_db


class AdminHome(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="#F0F4F8", corner_radius=0)
        self._build_ui()

    def _get_stats(self):
        try:
            db = get_db()
            cur = db.get_cursor()
            stats = {}
            cur.execute("SELECT COUNT(*) as c FROM users WHERE role='patient' AND is_active=TRUE")
            stats['patients'] = cur.fetchone()['c']
            cur.execute("SELECT COUNT(*) as c FROM users WHERE role='doctor' AND is_active=TRUE")
            stats['doctors'] = cur.fetchone()['c']
            cur.execute("SELECT COUNT(*) as c FROM appointments")
            stats['appointments'] = cur.fetchone()['c']
            cur.execute("SELECT COUNT(*) as c FROM appointments WHERE status='pending'")
            stats['pending'] = cur.fetchone()['c']
            return stats
        except Exception as e:
            print(f"Stats error: {e}")
            return {'patients': 0, 'doctors': 0, 'appointments': 0, 'pending': 0}

    def _build_ui(self):
        stats = self._get_stats()

        # Page title
        title_frame = ctk.CTkFrame(self, fg_color="white", corner_radius=0, height=70)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)
        ctk.CTkLabel(
            title_frame, text="Admin Dashboard",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#1A73E8"
        ).pack(side="left", padx=25, pady=20)

        # Stats cards
        cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        cards_frame.pack(padx=25, pady=20, fill="x")

        card_data = [
            ("👥 Total Patients", stats['patients'], "#4CAF50", "#E8F5E9"),
            ("🩺 Total Doctors", stats['doctors'], "#2196F3", "#E3F2FD"),
            ("📅 Total Appointments", stats['appointments'], "#FF9800", "#FFF3E0"),
            ("⏳ Pending Approvals", stats['pending'], "#F44336", "#FFEBEE"),
        ]

        for i, (label, value, color, bg) in enumerate(card_data):
            card = ctk.CTkFrame(cards_frame, fg_color=bg, corner_radius=12, height=110)
            card.grid(row=0, column=i, padx=10, pady=5, sticky="ew")
            cards_frame.grid_columnconfigure(i, weight=1)
            card.pack_propagate(False)
            ctk.CTkLabel(
                card, text=str(value),
                font=ctk.CTkFont(size=36, weight="bold"),
                text_color=color
            ).pack(pady=(15, 2))
            ctk.CTkLabel(
                card, text=label,
                font=ctk.CTkFont(size=12),
                text_color="#555555"
            ).pack()

        # Recent appointments table
        ctk.CTkLabel(
            self, text="Recent Appointments",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#333333"
        ).pack(padx=25, pady=(10, 5), anchor="w")

        table_frame = ctk.CTkFrame(self, fg_color="white", corner_radius=12)
        table_frame.pack(padx=25, pady=(0, 20), fill="both", expand=True)

        headers = ["#", "Patient", "Doctor", "Date", "Time", "Status"]
        for j, h in enumerate(headers):
            ctk.CTkLabel(
                table_frame, text=h,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="#1A73E8", fg_color="#EEF4FF",
                corner_radius=0, width=120
            ).grid(row=0, column=j, padx=1, pady=1, sticky="ew")
            table_frame.grid_columnconfigure(j, weight=1)

        try:
            db = get_db()
            cur = db.get_cursor()
            cur.execute("""
                SELECT a.id, p.full_name as patient, d.full_name as doctor,
                       a.appointment_date, a.appointment_time, a.status
                FROM appointments a
                JOIN users p ON a.patient_id = p.id
                JOIN users d ON a.doctor_id = d.id
                ORDER BY a.created_at DESC LIMIT 10
            """)
            rows = cur.fetchall()

            status_colors = {
                'pending': '#FF9800', 'approved': '#4CAF50',
                'cancelled': '#F44336', 'completed': '#2196F3'
            }

            for i, row in enumerate(rows, 1):
                bg = "#FAFAFA" if i % 2 == 0 else "white"
                values = [
                    str(row['id']), row['patient'][:20], row['doctor'][:20],
                    str(row['appointment_date']), str(row['appointment_time'])[:5],
                    row['status'].upper()
                ]
                for j, val in enumerate(values):
                    color = status_colors.get(row['status'], '#333333') if j == 5 else "#333333"
                    ctk.CTkLabel(
                        table_frame, text=val,
                        font=ctk.CTkFont(size=12),
                        text_color=color, fg_color=bg, corner_radius=0
                    ).grid(row=i, column=j, padx=1, pady=1, sticky="ew")

        except Exception as e:
            ctk.CTkLabel(
                table_frame, text=f"Error loading data: {e}",
                text_color="red"
            ).grid(row=1, column=0, columnspan=6)