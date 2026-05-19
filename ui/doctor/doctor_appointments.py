# ui/doctor/doctor_appointments.py - Doctor View Appointments

import customtkinter as ctk
from database.connection import get_db
from auth.auth_manager import AuthManager


class DoctorAppointments(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="#F0F4F8", corner_radius=0)
        self.user = AuthManager.get_current_user()
        self._build_ui()
        self._load_appointments()

    def _build_ui(self):
        title_frame = ctk.CTkFrame(self, fg_color="white", corner_radius=0, height=70)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)
        ctk.CTkLabel(
            title_frame, text="My Appointments",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#1A73E8"
        ).pack(side="left", padx=25, pady=20)

        # Filter
        filter_frame = ctk.CTkFrame(self, fg_color="white", corner_radius=10)
        filter_frame.pack(padx=25, pady=10, fill="x")
        ctk.CTkLabel(filter_frame, text="Filter by Status:",
                     font=ctk.CTkFont(size=13)).pack(side="left", padx=15, pady=10)
        self.filter_var = ctk.CTkComboBox(
            filter_frame,
            values=["All", "pending", "approved", "cancelled", "completed"],
            width=160, command=lambda v: self._load_appointments(v)
        )
        self.filter_var.set("All")
        self.filter_var.pack(side="left", padx=10)

        self.table = ctk.CTkScrollableFrame(self, fg_color="white", corner_radius=12)
        self.table.pack(padx=25, pady=(0, 20), fill="both", expand=True)

        headers = ["ID", "Patient", "Date", "Time", "Reason", "Status", "Action"]
        widths = [50, 180, 110, 80, 220, 100, 130]
        for j, (h, w) in enumerate(zip(headers, widths)):
            ctk.CTkLabel(
                self.table, text=h, width=w,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="white", fg_color="#1A73E8"
            ).grid(row=0, column=j, padx=1, pady=1, sticky="ew")

        self.msg = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=12))
        self.msg.pack(pady=5)

    def _load_appointments(self, status="All"):
        for widget in self.table.winfo_children():
            info = widget.grid_info()
            if info and int(info.get('row', 0)) > 0:
                widget.destroy()
        try:
            db = get_db()
            cur = db.get_cursor()
            if status == "All":
                cur.execute("""
                    SELECT a.*, p.full_name as patient_name
                    FROM appointments a
                    JOIN users p ON a.patient_id = p.id
                    WHERE a.doctor_id = %s
                    ORDER BY a.appointment_date DESC, a.appointment_time
                """, (self.user['id'],))
            else:
                cur.execute("""
                    SELECT a.*, p.full_name as patient_name
                    FROM appointments a
                    JOIN users p ON a.patient_id = p.id
                    WHERE a.doctor_id = %s AND a.status = %s
                    ORDER BY a.appointment_date DESC, a.appointment_time
                """, (self.user['id'], status))
            rows = cur.fetchall()

            status_colors = {'pending': '#FF9800', 'approved': '#4CAF50',
                             'cancelled': '#F44336', 'completed': '#2196F3'}
            widths = [50, 180, 110, 80, 220, 100]

            for i, row in enumerate(rows, 1):
                bg = "#FAFAFA" if i % 2 == 0 else "white"
                values = [str(row['id']), row['patient_name'][:22],
                          str(row['appointment_date']),
                          str(row['appointment_time'])[:5],
                          (row.get('reason') or '')[:30],
                          row['status'].upper()]
                for j, (val, w) in enumerate(zip(values, widths)):
                    color = status_colors.get(row['status'], '#333') if j == 5 else '#333333'
                    ctk.CTkLabel(
                        self.table, text=val, width=w,
                        font=ctk.CTkFont(size=12),
                        text_color=color, fg_color=bg
                    ).grid(row=i, column=j, padx=1, pady=1, sticky="ew")

                act = ctk.CTkFrame(self.table, fg_color=bg, corner_radius=0)
                act.grid(row=i, column=6, padx=1, pady=1, sticky="ew")
                if row['status'] == 'approved':
                    ctk.CTkButton(
                        act, text="✔ Complete", width=100, height=26,
                        fg_color="#2196F3", hover_color="#1565C0",
                        font=ctk.CTkFont(size=11), corner_radius=6,
                        command=lambda a=row['id']: self._mark_complete(a)
                    ).pack(padx=3)

            if not rows:
                ctk.CTkLabel(self.table, text="No appointments found.",
                             font=ctk.CTkFont(size=13),
                             text_color="#888888").grid(row=1, column=0, columnspan=7, pady=20)

        except Exception as e:
            self.msg.configure(text=f"Error: {e}", text_color="red")

    def _mark_complete(self, appointment_id):
        try:
            db = get_db()
            cur = db.get_cursor()
            cur.execute("UPDATE appointments SET status='completed' WHERE id=%s", (appointment_id,))
            db.commit()
            self.msg.configure(text="✅ Marked as completed.", text_color="green")
            self._load_appointments()
        except Exception as e:
            self.msg.configure(text=f"Error: {e}", text_color="red")