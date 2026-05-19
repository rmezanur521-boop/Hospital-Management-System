# ui/admin/manage_appointments.py - Admin Appointment Management

import customtkinter as ctk
from database.connection import get_db


class ManageAppointments(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="#F0F4F8", corner_radius=0)
        self._build_ui()
        self._load_appointments()

    def _build_ui(self):
        # Title
        title_frame = ctk.CTkFrame(self, fg_color="white", corner_radius=0, height=70)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)
        ctk.CTkLabel(
            title_frame, text="Manage Appointments",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#1A73E8"
        ).pack(side="left", padx=25, pady=20)

        # Filter row
        filter_frame = ctk.CTkFrame(self, fg_color="white", corner_radius=10)
        filter_frame.pack(padx=25, pady=10, fill="x")

        ctk.CTkLabel(filter_frame, text="Filter by Status:",
                     font=ctk.CTkFont(size=13)).pack(side="left", padx=15, pady=10)
        self.status_filter = ctk.CTkComboBox(
            filter_frame,
            values=["All", "pending", "approved", "cancelled", "completed"],
            width=160, command=lambda v: self._load_appointments(v)
        )
        self.status_filter.set("All")
        self.status_filter.pack(side="left", padx=10)

        # Scrollable table
        self.table = ctk.CTkScrollableFrame(
            self, fg_color="white", corner_radius=12
        )
        self.table.pack(padx=25, pady=(0, 10), fill="both", expand=True)

        headers = ["ID", "Patient", "Doctor", "Date", "Time", "Reason", "Status", "Actions"]
        widths = [50, 150, 150, 100, 80, 180, 90, 180]
        for j, (h, w) in enumerate(zip(headers, widths)):
            ctk.CTkLabel(
                self.table, text=h, width=w,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="white", fg_color="#1A73E8",
                corner_radius=0
            ).grid(row=0, column=j, padx=1, pady=1, sticky="ew")

        self.status_label = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=12))
        self.status_label.pack(pady=5)

    def _load_appointments(self, status_filter="All"):
        for widget in self.table.winfo_children():
            info = widget.grid_info()
            if info and int(info.get('row', 0)) > 0:
                widget.destroy()
        try:
            db = get_db()
            cur = db.get_cursor()
            if status_filter == "All":
                cur.execute("""
                    SELECT a.*, p.full_name as patient_name, d.full_name as doctor_name
                    FROM appointments a
                    JOIN users p ON a.patient_id = p.id
                    JOIN users d ON a.doctor_id = d.id
                    ORDER BY a.appointment_date DESC
                """)
            else:
                cur.execute("""
                    SELECT a.*, p.full_name as patient_name, d.full_name as doctor_name
                    FROM appointments a
                    JOIN users p ON a.patient_id = p.id
                    JOIN users d ON a.doctor_id = d.id
                    WHERE a.status = %s
                    ORDER BY a.appointment_date DESC
                """, (status_filter,))
            rows = cur.fetchall()
            self._populate_table(rows)
        except Exception as e:
            self.status_label.configure(text=f"Error: {e}", text_color="red")

    def _populate_table(self, rows):
        status_colors = {
            'pending': '#FF9800', 'approved': '#4CAF50',
            'cancelled': '#F44336', 'completed': '#2196F3'
        }
        widths = [50, 150, 150, 100, 80, 180, 90]

        for i, row in enumerate(rows, 1):
            bg = "#FAFAFA" if i % 2 == 0 else "white"
            values = [
                str(row['id']), row['patient_name'][:18],
                row['doctor_name'][:18], str(row['appointment_date']),
                str(row['appointment_time'])[:5],
                (row.get('reason') or '')[:22], row['status'].upper()
            ]
            for j, (val, w) in enumerate(zip(values, widths)):
                color = status_colors.get(row['status'], '#333') if j == 6 else '#333333'
                ctk.CTkLabel(
                    self.table, text=val, width=w,
                    font=ctk.CTkFont(size=12),
                    text_color=color, fg_color=bg, corner_radius=0
                ).grid(row=i, column=j, padx=1, pady=1, sticky="ew")

            # Action buttons
            act = ctk.CTkFrame(self.table, fg_color=bg, corner_radius=0)
            act.grid(row=i, column=7, padx=1, pady=1, sticky="ew")
            aid = row['id']

            if row['status'] == 'pending':
                ctk.CTkButton(
                    act, text="✅ Approve", width=85, height=26,
                    fg_color="#4CAF50", hover_color="#388E3C",
                    font=ctk.CTkFont(size=11), corner_radius=6,
                    command=lambda a=aid: self._update_status(a, 'approved')
                ).pack(side="left", padx=2)
                ctk.CTkButton(
                    act, text="❌ Cancel", width=80, height=26,
                    fg_color="#F44336", hover_color="#C62828",
                    font=ctk.CTkFont(size=11), corner_radius=6,
                    command=lambda a=aid: self._update_status(a, 'cancelled')
                ).pack(side="left", padx=2)
            elif row['status'] == 'approved':
                ctk.CTkButton(
                    act, text="✔ Complete", width=90, height=26,
                    fg_color="#2196F3", hover_color="#1565C0",
                    font=ctk.CTkFont(size=11), corner_radius=6,
                    command=lambda a=aid: self._update_status(a, 'completed')
                ).pack(side="left", padx=2)
                ctk.CTkButton(
                    act, text="❌ Cancel", width=80, height=26,
                    fg_color="#F44336", hover_color="#C62828",
                    font=ctk.CTkFont(size=11), corner_radius=6,
                    command=lambda a=aid: self._update_status(a, 'cancelled')
                ).pack(side="left", padx=2)

    def _update_status(self, appointment_id, new_status):
        try:
            db = get_db()
            cur = db.get_cursor()
            cur.execute(
                "UPDATE appointments SET status=%s WHERE id=%s",
                (new_status, appointment_id)
            )
            db.commit()
            self.status_label.configure(
                text=f"✅ Appointment {new_status}.", text_color="green"
            )
            self._load_appointments()
        except Exception as e:
            self.status_label.configure(text=f"Error: {e}", text_color="red")