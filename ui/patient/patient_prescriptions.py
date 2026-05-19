# ui/patient/patient_prescriptions.py - Upload & View Prescriptions

import customtkinter as ctk
from tkinter import filedialog
from database.connection import get_db
from auth.auth_manager import AuthManager
from utils.image_handler import save_image, load_ctk_image
import os


class PatientPrescriptions(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="#F0F4F8", corner_radius=0)
        self.user = AuthManager.get_current_user()
        self.selected_image = None
        self._build_ui()
        self._load_prescriptions()

    def _build_ui(self):
        title_frame = ctk.CTkFrame(self, fg_color="white", corner_radius=0, height=70)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)
        ctk.CTkLabel(
            title_frame, text="My Prescriptions",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#1A73E8"
        ).pack(side="left", padx=25, pady=20)

        # Upload section
        upload_card = ctk.CTkFrame(self, fg_color="white", corner_radius=12)
        upload_card.pack(padx=25, pady=10, fill="x")

        ctk.CTkLabel(upload_card, text="Upload New Prescription",
                     font=ctk.CTkFont(size=15, weight="bold"),
                     text_color="#333333").pack(padx=20, pady=(15, 10), anchor="w")

        row = ctk.CTkFrame(upload_card, fg_color="transparent")
        row.pack(padx=20, pady=(0, 10), fill="x")

        ctk.CTkButton(
            row, text="📎  Choose Image",
            fg_color="#FF9800", hover_color="#F57C00",
            height=38, corner_radius=8, width=140,
            command=self._choose_image
        ).pack(side="left", padx=(0, 10))

        self.file_label = ctk.CTkLabel(
            row, text="No file selected",
            font=ctk.CTkFont(size=12), text_color="#888888"
        )
        self.file_label.pack(side="left", padx=5)

        ctk.CTkLabel(upload_card, text="Description (optional)", anchor="w",
                     font=ctk.CTkFont(size=13), text_color="#444444").pack(padx=20, fill="x")
        self.desc_entry = ctk.CTkEntry(upload_card, height=38, corner_radius=8,
                                        placeholder_text="e.g. Post-surgery medication")
        self.desc_entry.pack(padx=20, pady=(4, 10), fill="x")

        self.upload_msg = ctk.CTkLabel(upload_card, text="", font=ctk.CTkFont(size=12))
        self.upload_msg.pack()

        ctk.CTkButton(
            upload_card, text="⬆  Upload Prescription",
            fg_color="#1A73E8", hover_color="#1558B0",
            height=40, corner_radius=8,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._upload
        ).pack(padx=20, pady=(5, 15), fill="x")

        # List section
        ctk.CTkLabel(
            self, text="Prescription History",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#333333"
        ).pack(padx=25, pady=(10, 5), anchor="w")

        self.list_frame = ctk.CTkScrollableFrame(self, fg_color="white", corner_radius=12)
        self.list_frame.pack(padx=25, pady=(0, 20), fill="both", expand=True)

        headers = ["#", "Description", "Uploaded At", "Image"]
        widths = [50, 300, 180, 100]
        for j, (h, w) in enumerate(zip(headers, widths)):
            ctk.CTkLabel(
                self.list_frame, text=h, width=w,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="white", fg_color="#1A73E8"
            ).grid(row=0, column=j, padx=1, pady=1, sticky="ew")

    def _choose_image(self):
        path = filedialog.askopenfilename(
            title="Select Prescription Image",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.pdf")]
        )
        if path:
            self.selected_image = path
            filename = os.path.basename(path)
            self.file_label.configure(text=filename[:40], text_color="#333333")

    def _upload(self):
        if not self.selected_image:
            self.upload_msg.configure(text="Please select an image first.", text_color="red")
            return
        try:
            saved_path = save_image(self.selected_image, 'prescriptions', self.user['id'])
            db = get_db()
            cur = db.get_cursor()
            cur.execute("""
                INSERT INTO prescriptions (patient_id, image_path, description)
                VALUES (%s, %s, %s)
            """, (self.user['id'], saved_path, self.desc_entry.get().strip()))
            db.commit()
            self.upload_msg.configure(text="✅ Prescription uploaded!", text_color="green")
            self.selected_image = None
            self.file_label.configure(text="No file selected", text_color="#888888")
            self.desc_entry.delete(0, "end")
            self._load_prescriptions()
        except Exception as e:
            get_db().rollback()
            self.upload_msg.configure(text=f"Error: {e}", text_color="red")

    def _load_prescriptions(self):
        for widget in self.list_frame.winfo_children():
            info = widget.grid_info()
            if info and int(info.get('row', 0)) > 0:
                widget.destroy()
        try:
            db = get_db()
            cur = db.get_cursor()
            cur.execute("""
                SELECT * FROM prescriptions WHERE patient_id = %s
                ORDER BY uploaded_at DESC
            """, (self.user['id'],))
            rows = cur.fetchall()

            for i, row in enumerate(rows, 1):
                bg = "#FAFAFA" if i % 2 == 0 else "white"
                values = [str(row['id']),
                          (row.get('description') or 'No description')[:45],
                          str(row['uploaded_at'])[:19]]
                widths = [50, 300, 180]
                for j, (val, w) in enumerate(zip(values, widths)):
                    ctk.CTkLabel(
                        self.list_frame, text=val, width=w,
                        font=ctk.CTkFont(size=12),
                        text_color="#333333", fg_color=bg
                    ).grid(row=i, column=j, padx=1, pady=1, sticky="ew")

                # View button
                img_path = row.get('image_path', '')
                ctk.CTkButton(
                    self.list_frame, text="👁 View", width=80, height=26,
                    fg_color="#2196F3", hover_color="#1565C0",
                    font=ctk.CTkFont(size=11), corner_radius=6,
                    command=lambda p=img_path: self._view_image(p)
                ).grid(row=i, column=3, padx=5, pady=2)

            if not rows:
                ctk.CTkLabel(self.list_frame, text="No prescriptions uploaded yet.",
                             font=ctk.CTkFont(size=13),
                             text_color="#888888").grid(row=1, column=0, columnspan=4, pady=20)
        except Exception as e:
            ctk.CTkLabel(self.list_frame, text=f"Error: {e}", text_color="red").grid(
                row=1, column=0, columnspan=4)

    def _view_image(self, path):
        if not path or not os.path.exists(path):
            ctk.CTkToplevel(self).title("Image not found")
            return
        viewer = ctk.CTkToplevel(self)
        viewer.title("Prescription Image")
        viewer.geometry("700x600")
        viewer.configure(fg_color="white")
        img = load_ctk_image(path, (650, 530))
        if img:
            lbl = ctk.CTkLabel(viewer, text="", image=img)
            lbl.image = img
            lbl.pack(expand=True, padx=10, pady=10)
        else:
            ctk.CTkLabel(viewer, text="Cannot load image.",
                         text_color="red").pack(expand=True)