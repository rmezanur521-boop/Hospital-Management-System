# ui/patient/patient_appointments.py - Patient Book & View Appointments

import customtkinter as ctk
from database.connection import get_db
from auth.auth_manager import AuthManager


class PatientAppointments(ctk.CTkFrame):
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

        ctk.CTkButton(
            title_frame, text="➕  Book Appointment",
            fg_color="#4CAF50", hover_color="#388E3C",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=36, corner_radius=8,
            command=self._open_booking
        ).pack(side="right", padx=25, pady=17)

        self.table = ctk.CTkScrollableFrame(self, fg_color="white", corner_radius=12)
        self.table.pack(padx=25, pady=15, fill="both", expand=True)

        headers = ["ID", "Doctor", "Specialization", "Date", "Time", "Status", "Reason"]
        widths = [50, 180, 160, 110, 80, 100, 200]
        for j, (h, w) in enumerate(zip(headers, widths)):
            ctk.CTkLabel(
                self.table, text=h, width=w,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="white", fg_color="#1A73E8"
            ).grid(row=0, column=j, padx=1, pady=1, sticky="ew")

        self.msg = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=12))
        self.msg.pack(pady=5)

    def _load_appointments(self):
        for widget in self.table.winfo_children():
            info = widget.grid_info()
            if info and int(info.get('row', 0)) > 0:
                widget.destroy()
        try:
            db = get_db()
            cur = db.get_cursor()
            cur.execute("""
                SELECT a.*, d.full_name as doctor_name, dp.specialization
                FROM appointments a
                JOIN users d ON a.doctor_id = d.id
                LEFT JOIN doctor_profiles dp ON d.id = dp.user_id
                WHERE a.patient_id = %s
                ORDER BY a.appointment_date DESC
            """, (self.user['id'],))
            rows = cur.fetchall()

            status_colors = {
                'pending': '#FF9800', 'approved': '#4CAF50',
                'cancelled': '#F44336', 'completed': '#2196F3'
            }
            widths = [50, 180, 160, 110, 80, 100, 200]

            for i, row in enumerate(rows, 1):
                bg = "#FAFAFA" if i % 2 == 0 else "white"
                values = [
                    str(row['id']),
                    row['doctor_name'][:22],
                    (row.get('specialization') or 'General')[:20],
                    str(row['appointment_date']),
                    str(row['appointment_time'])[:5],
                    row['status'].upper(),
                    (row.get('reason') or '')[:28]
                ]
                for j, (val, w) in enumerate(zip(values, widths)):
                    color = status_colors.get(row['status'], '#333') if j == 5 else '#333333'
                    ctk.CTkLabel(
                        self.table, text=val, width=w,
                        font=ctk.CTkFont(size=12),
                        text_color=color, fg_color=bg
                    ).grid(row=i, column=j, padx=1, pady=1, sticky="ew")

            if not rows:
                ctk.CTkLabel(
                    self.table, text="No appointments yet. Click '➕ Book Appointment' to get started.",
                    font=ctk.CTkFont(size=13), text_color="#888888"
                ).grid(row=1, column=0, columnspan=7, pady=30)

        except Exception as e:
            self.msg.configure(text=f"Error: {e}", text_color="red")

    def _open_booking(self):
        BookAppointmentDialog(self, self.user['id'], self._load_appointments)


class BookAppointmentDialog(ctk.CTkToplevel):
    def __init__(self, parent, patient_id, refresh_callback):
        super().__init__(parent)
        self.patient_id = patient_id
        self.refresh = refresh_callback

        self.title("Book New Appointment")
        self.geometry("500x620")
        self.minsize(500, 620)
        self.resizable(True, True)
        self.configure(fg_color="#F0F4F8")
        self.grab_set()
        self.center_window()
        self._build_ui()

    def center_window(self):
        self.update_idletasks()
        w, h = 500, 620
        x = (self.winfo_screenwidth() // 2) - (w // 2)
        y = (self.winfo_screenheight() // 2) - (h // 2)
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color="#1A73E8", corner_radius=0, height=65)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(
            header, text="📅  Book New Appointment",
            font=ctk.CTkFont(size=17, weight="bold"),
            text_color="white"
        ).pack(expand=True)

        # Scrollable so button is always reachable
        scroll = ctk.CTkScrollableFrame(self, fg_color="#F0F4F8", corner_radius=0)
        scroll.pack(fill="both", expand=True)

        card = ctk.CTkFrame(scroll, fg_color="white", corner_radius=12)
        card.pack(padx=20, pady=15, fill="both", expand=True)

        # Doctor dropdown
        ctk.CTkLabel(
            card, text="Select Doctor", anchor="w",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#333333"
        ).pack(padx=25, pady=(20, 4), fill="x")

        self.doctors = self._get_doctors()
        if self.doctors:
            doctor_names = [
                f"Dr. {d['full_name']}  —  {d.get('specialization') or 'General'}"
                for d in self.doctors
            ]
        else:
            doctor_names = ["No doctors available"]

        self.doctor_combo = ctk.CTkComboBox(
            card, values=doctor_names,
            height=42, corner_radius=8,
            border_color="#CCCCCC", fg_color="#F9F9F9",
            dropdown_hover_color="#E3F2FD"
        )
        self.doctor_combo.set(doctor_names[0])
        self.doctor_combo.pack(padx=25, pady=(0, 12), fill="x")

        # Date
        ctk.CTkLabel(
            card, text="Appointment Date", anchor="w",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#333333"
        ).pack(padx=25, pady=(4, 4), fill="x")
        ctk.CTkLabel(
            card, text="Format: YYYY-MM-DD  (e.g. 2025-12-25)", anchor="w",
            font=ctk.CTkFont(size=11), text_color="#888888"
        ).pack(padx=25, fill="x")
        self.date_entry = ctk.CTkEntry(
            card, height=42, corner_radius=8,
            placeholder_text="2025-12-25",
            border_color="#CCCCCC", fg_color="#F9F9F9"
        )
        self.date_entry.pack(padx=25, pady=(4, 12), fill="x")

        # Time
        ctk.CTkLabel(
            card, text="Appointment Time", anchor="w",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#333333"
        ).pack(padx=25, pady=(4, 4), fill="x")
        ctk.CTkLabel(
            card, text="Format: HH:MM  (e.g. 10:30)", anchor="w",
            font=ctk.CTkFont(size=11), text_color="#888888"
        ).pack(padx=25, fill="x")
        self.time_entry = ctk.CTkEntry(
            card, height=42, corner_radius=8,
            placeholder_text="10:30",
            border_color="#CCCCCC", fg_color="#F9F9F9"
        )
        self.time_entry.pack(padx=25, pady=(4, 12), fill="x")

        # Reason
        ctk.CTkLabel(
            card, text="Reason for Visit", anchor="w",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#333333"
        ).pack(padx=25, pady=(4, 4), fill="x")
        self.reason_text = ctk.CTkTextbox(
            card, height=90, corner_radius=8,
            border_color="#CCCCCC", fg_color="#F9F9F9"
        )
        self.reason_text.pack(padx=25, pady=(4, 12), fill="x")

        # Message label
        self.msg = ctk.CTkLabel(card, text="", font=ctk.CTkFont(size=12))
        self.msg.pack(pady=(4, 4))

        # ✅ Book button — always visible via scroll
        ctk.CTkButton(
            card,
            text="📅  Confirm Booking",
            height=46,
            corner_radius=8,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color="#1A73E8",
            hover_color="#1558B0",
            command=self._book
        ).pack(padx=25, pady=(6, 10), fill="x")

        # Cancel button
        ctk.CTkButton(
            card,
            text="✖  Cancel",
            height=38,
            corner_radius=8,
            font=ctk.CTkFont(size=13),
            fg_color="transparent",
            text_color="#F44336",
            hover_color="#FFEBEE",
            border_width=1,
            border_color="#F44336",
            command=self.destroy
        ).pack(padx=25, pady=(0, 20), fill="x")

    def _get_doctors(self):
        try:
            db = get_db()
            cur = db.get_cursor()
            cur.execute("""
                SELECT u.id, u.full_name, dp.specialization
                FROM users u
                LEFT JOIN doctor_profiles dp ON u.id = dp.user_id
                WHERE u.role = 'doctor' AND u.is_active = TRUE
                ORDER BY u.full_name
            """)
            return [dict(r) for r in cur.fetchall()]
        except Exception:
            return []

    def _book(self):
        if not self.doctors:
            self.msg.configure(text="⚠️  No doctors available.", text_color="red")
            return

        try:
            idx = self.doctor_combo.cget("values").index(self.doctor_combo.get())
            doctor_id = self.doctors[idx]['id']
        except (ValueError, IndexError):
            self.msg.configure(text="⚠️  Please select a valid doctor.", text_color="red")
            return

        date_val = self.date_entry.get().strip()
        time_val = self.time_entry.get().strip()
        reason   = self.reason_text.get("1.0", "end").strip()

        if not date_val:
            self.msg.configure(text="⚠️  Please enter appointment date.", text_color="red")
            return
        if not time_val:
            self.msg.configure(text="⚠️  Please enter appointment time.", text_color="red")
            return

        try:
            db = get_db()
            cur = db.get_cursor()
            cur.execute("""
                INSERT INTO appointments
                    (patient_id, doctor_id, appointment_date, appointment_time, reason)
                VALUES (%s, %s, %s, %s, %s)
            """, (self.patient_id, doctor_id, date_val, time_val, reason))
            db.commit()
            self.msg.configure(text="✅  Appointment booked successfully!", text_color="green")
            self.refresh()
            self.after(1500, self.destroy)

        except Exception as e:
            try:
                get_db().rollback()
            except Exception:
                pass
            self.msg.configure(text=f"❌  Error: {e}", text_color="red")