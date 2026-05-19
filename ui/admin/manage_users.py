# ui/admin/manage_users.py - Manage Users & Roles

import customtkinter as ctk
from database.connection import get_db
from auth.auth_manager import AuthManager


class ManageUsers(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="#F0F4F8", corner_radius=0)
        self.selected_user_id = None
        self._build_ui()
        self._load_users()

    def _build_ui(self):
        # Title
        title_frame = ctk.CTkFrame(self, fg_color="white", corner_radius=0, height=70)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)
        ctk.CTkLabel(
            title_frame, text="Manage Users",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#1A73E8"
        ).pack(side="left", padx=25, pady=20)

        # Add User button
        ctk.CTkButton(
            title_frame, text="➕  Add New User",
            fg_color="#4CAF50", hover_color="#388E3C",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=36, corner_radius=8,
            command=self._open_add_user
        ).pack(side="right", padx=25, pady=17)

        # Filter row
        filter_frame = ctk.CTkFrame(self, fg_color="white", corner_radius=10)
        filter_frame.pack(padx=25, pady=10, fill="x")

        ctk.CTkLabel(filter_frame, text="Filter by Role:",
                     font=ctk.CTkFont(size=13)).pack(side="left", padx=15, pady=10)
        self.role_filter = ctk.CTkComboBox(
            filter_frame, values=["All", "admin", "doctor", "patient"],
            width=150, command=lambda v: self._load_users(v)
        )
        self.role_filter.set("All")
        self.role_filter.pack(side="left", padx=10)

        self.search_entry = ctk.CTkEntry(
            filter_frame, placeholder_text="🔍  Search by name or email...",
            width=250, height=36
        )
        self.search_entry.pack(side="left", padx=10)
        ctk.CTkButton(
            filter_frame, text="Search", width=80, height=36,
            command=self._search_users
        ).pack(side="left")

        # Table container
        self.table_frame = ctk.CTkScrollableFrame(
            self, fg_color="white", corner_radius=12
        )
        self.table_frame.pack(padx=25, pady=(0, 20), fill="both", expand=True)

        self._render_headers()

        # Status bar
        self.status_label = ctk.CTkLabel(
            self, text="", font=ctk.CTkFont(size=12)
        )
        self.status_label.pack(pady=5)

    def _render_headers(self):
        headers = ["ID", "Full Name", "Email", "Role", "Phone", "Status", "Actions"]
        widths = [50, 180, 200, 90, 130, 80, 160]
        for j, (h, w) in enumerate(zip(headers, widths)):
            ctk.CTkLabel(
                self.table_frame, text=h, width=w,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="white", fg_color="#1A73E8",
                corner_radius=0
            ).grid(row=0, column=j, padx=1, pady=1, sticky="ew")

    def _load_users(self, role_filter="All"):
        # Clear rows (keep header)
        for widget in self.table_frame.winfo_children():
            info = widget.grid_info()
            if info and int(info.get('row', 0)) > 0:
                widget.destroy()

        try:
            db = get_db()
            cur = db.get_cursor()
            if role_filter == "All":
                cur.execute("SELECT * FROM users ORDER BY created_at DESC")
            else:
                cur.execute("SELECT * FROM users WHERE role=%s ORDER BY created_at DESC", (role_filter,))
            users = cur.fetchall()
            self._populate_table(users)
        except Exception as e:
            self.status_label.configure(text=f"Error: {e}", text_color="red")

    def _search_users(self):
        query = self.search_entry.get().strip()
        try:
            db = get_db()
            cur = db.get_cursor()
            cur.execute(
                "SELECT * FROM users WHERE full_name ILIKE %s OR email ILIKE %s",
                (f"%{query}%", f"%{query}%")
            )
            self._populate_table(cur.fetchall())
        except Exception as e:
            self.status_label.configure(text=f"Error: {e}", text_color="red")

    def _populate_table(self, users):
        for widget in self.table_frame.winfo_children():
            info = widget.grid_info()
            if info and int(info.get('row', 0)) > 0:
                widget.destroy()

        role_colors = {'admin': '#9C27B0', 'doctor': '#2196F3', 'patient': '#4CAF50'}

        for i, user in enumerate(users, 1):
            bg = "#FAFAFA" if i % 2 == 0 else "white"
            values = [
                str(user['id']), user['full_name'][:22],
                user['email'][:25], user['role'],
                user.get('phone', '') or '', 'Active' if user['is_active'] else 'Inactive'
            ]
            widths = [50, 180, 200, 90, 130, 80]
            for j, (val, w) in enumerate(zip(values, widths)):
                color = role_colors.get(user['role'], '#333333') if j == 3 else (
                    '#4CAF50' if val == 'Active' else '#F44336' if val == 'Inactive' else '#333333'
                )
                ctk.CTkLabel(
                    self.table_frame, text=val, width=w,
                    font=ctk.CTkFont(size=12),
                    text_color=color, fg_color=bg, corner_radius=0
                ).grid(row=i, column=j, padx=1, pady=1, sticky="ew")

            # Action buttons
            act_frame = ctk.CTkFrame(self.table_frame, fg_color=bg, corner_radius=0)
            act_frame.grid(row=i, column=6, padx=1, pady=1, sticky="ew")
            uid = user['id']
            ctk.CTkButton(
                act_frame, text="Edit", width=60, height=26,
                fg_color="#FF9800", hover_color="#F57C00",
                font=ctk.CTkFont(size=11), corner_radius=6,
                command=lambda u=dict(user): self._edit_user(u)
            ).pack(side="left", padx=3)
            status_text = "Deactivate" if user['is_active'] else "Activate"
            status_color = "#F44336" if user['is_active'] else "#4CAF50"
            ctk.CTkButton(
                act_frame, text=status_text, width=80, height=26,
                fg_color=status_color, hover_color="#555555",
                font=ctk.CTkFont(size=11), corner_radius=6,
                command=lambda u=uid, s=user['is_active']: self._toggle_status(u, s)
            ).pack(side="left", padx=3)

    def _toggle_status(self, user_id, current_status):
        try:
            db = get_db()
            cur = db.get_cursor()
            cur.execute(
                "UPDATE users SET is_active=%s WHERE id=%s",
                (not current_status, user_id)
            )
            db.commit()
            self.status_label.configure(text="✅ User status updated.", text_color="green")
            self._load_users()
        except Exception as e:
            self.status_label.configure(text=f"Error: {e}", text_color="red")

    def _edit_user(self, user):
        EditUserDialog(self, user, self._load_users)

    def _open_add_user(self):
        from ui.register_window import RegisterWindow
        RegisterWindow(self)
        self.after(2000, self._load_users)


class EditUserDialog(ctk.CTkToplevel):
    def __init__(self, parent, user, refresh_callback):
        super().__init__(parent)
        self.user = user
        self.refresh = refresh_callback
        self.title("Edit User")
        self.geometry("420x400")
        self.resizable(False, False)
        self.grab_set()
        self.configure(fg_color="#F0F4F8")
        self._build_ui()

    def _build_ui(self):
        card = ctk.CTkFrame(self, fg_color="white", corner_radius=12)
        card.pack(padx=20, pady=20, fill="both", expand=True)

        ctk.CTkLabel(card, text="Edit User Details",
                     font=ctk.CTkFont(size=18, weight="bold"),
                     text_color="#1A73E8").pack(pady=(20, 15))

        fields = [("Full Name", "full_name"), ("Phone", "phone")]
        self.entries = {}
        for label, key in fields:
            ctk.CTkLabel(card, text=label, anchor="w",
                         font=ctk.CTkFont(size=13)).pack(padx=25, fill="x")
            e = ctk.CTkEntry(card, height=38, corner_radius=8)
            e.insert(0, self.user.get(key) or "")
            e.pack(padx=25, pady=(3, 10), fill="x")
            self.entries[key] = e

        ctk.CTkLabel(card, text="Role", anchor="w",
                     font=ctk.CTkFont(size=13)).pack(padx=25, fill="x")
        self.role_var = ctk.StringVar(value=self.user['role'])
        role_frame = ctk.CTkFrame(card, fg_color="transparent")
        role_frame.pack(padx=25, pady=(3, 15), fill="x")
        for r in ["admin", "doctor", "patient"]:
            ctk.CTkRadioButton(role_frame, text=r.capitalize(),
                               variable=self.role_var, value=r).pack(side="left", padx=10)

        self.msg = ctk.CTkLabel(card, text="", font=ctk.CTkFont(size=12))
        self.msg.pack()

        ctk.CTkButton(card, text="Save Changes", height=40,
                      fg_color="#1A73E8", hover_color="#1558B0",
                      corner_radius=8, font=ctk.CTkFont(size=13, weight="bold"),
                      command=self._save).pack(padx=25, pady=10, fill="x")

    def _save(self):
        try:
            db = get_db()
            cur = db.get_cursor()
            cur.execute(
                "UPDATE users SET full_name=%s, phone=%s, role=%s WHERE id=%s",
                (self.entries['full_name'].get().strip(),
                 self.entries['phone'].get().strip(),
                 self.role_var.get(),
                 self.user['id'])
            )
            db.commit()
            self.msg.configure(text="✅ Saved successfully.", text_color="green")
            self.refresh()
            self.after(1200, self.destroy)
        except Exception as e:
            self.msg.configure(text=f"Error: {e}", text_color="red")