# 🏥 Hospital Management System

A modern, desktop-based **Hospital Management System** built with **Python**, **CustomTkinter**, and **PostgreSQL**. Designed with a clean light-mode UI, role-based access control, and an intuitive dashboard for Admins, Doctors, and Patients.

---

## 📸 Features at a Glance

### 👨‍💼 Admin
- Full access to all system data
- Manage users and assign roles (Admin, Doctor, Patient)
- Approve or cancel patient appointments
- View real-time dashboard statistics

### 🩺 Doctor
- Register and update professional profile
- Upload profile photo
- View all assigned appointments
- Mark appointments as completed

### 🧑‍⚕️ Patient
- Register and manage personal health profile
- Book appointments with available doctors
- Upload and view prescription images
- Track appointment status in real time

---

## 🛠️ Tech Stack

| Layer        | Technology                          |
|--------------|--------------------------------------|
| Language     | Python 3.11                          |
| UI Framework | CustomTkinter 5.2.2 (Light Mode)     |
| Database     | PostgreSQL 15                        |
| ORM / DB     | psycopg2-binary                      |
| Auth         | bcrypt (password hashing)            |
| Images       | Pillow (PIL)                         |
| IDE          | PyCharm                              |

---

## 📁 Project Structure

hospital_management/
│
├── main.py                          # App entry point
├── requirements.txt                 # All dependencies
├── config.py                        # DB config
├── reset_admin.py                   # Admin password reset utility
│
├── database/
│   ├── connection.py                # PostgreSQL connection manager
│   └── schema.sql                   # Full database schema
│
├── auth/
│   └── auth_manager.py             # Login, sessions, bcrypt hashing
│
├── ui/
│   ├── login_window.py             # Login screen
│   ├── register_window.py          # Registration screen
│   ├── dashboard.py                # Role-based main dashboard
│   ├── admin/
│   │   ├── admin_panel.py          # Admin home + stats
│   │   ├── manage_users.py         # User & role management
│   │   └── manage_appointments.py  # Approve / cancel appointments
│   ├── doctor/
│   │   ├── doctor_panel.py         # Doctor home + stats
│   │   ├── doctor_profile.py       # Profile + photo upload
│   │   └── doctor_appointments.py  # View & complete appointments
│   └── patient/
│       ├── patient_panel.py        # Patient home + stats
│       ├── patient_profile.py      # Health profile management
│       ├── patient_appointments.py # Book & view appointments
│       └── patient_prescriptions.py# Upload & view prescriptions
│
├── utils/
│   ├── image_handler.py            # Image save, resize, display
│   └── validators.py               # Input validation helpers
│
└── assets/
├── uploads/
│   ├── prescriptions/          # Stored prescription images
│   └── doctor_photos/          # Doctor profile photos
└── default_avatar.png          # Default user avatar

---

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/hospital-management-system.git
cd hospital-management-system
```

### 2. Create a Virtual Environment (Recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up PostgreSQL Database

Open **pgAdmin** or **psql** and run:

```sql
CREATE DATABASE hospital_management;
```

### 5. Configure Database Connection

Edit `config.py` with your PostgreSQL credentials:

```python
DB_CONFIG = {
    "host":     "localhost",
    "port":     5432,
    "database": "hospital_management",
    "user":     "postgres",       # your PostgreSQL username
    "password": "your_password"   # your PostgreSQL password
}
```

### 6. Create Asset Folders

```bash
mkdir -p assets/uploads/prescriptions assets/uploads/doctor_photos
```

### 7. Run the Application

```bash
python main.py
```

The app will automatically create all database tables on first launch.

---

## 🔐 Default Admin Login

Email:    admin@hospital.com
Password: admin123

---

## 🔒 Role-Based Access Control

| Feature                        | Patient | Doctor | Admin |
|-------------------------------|---------|--------|-------|
| View own profile               | ✅      | ✅     | ✅    |
| Edit own profile               | ✅      | ✅     | ✅    |
| Book appointments              | ✅      | ❌     | ❌    |
| View own appointments          | ✅      | ✅     | ✅    |
| Upload prescriptions           | ✅      | ❌     | ❌    |
| Upload profile photo           | ❌      | ✅     | ❌    |
| View patient details           | ❌      | ✅     | ✅    |
| Approve / cancel appointments  | ❌      | ❌     | ✅    |
| Manage all users & roles       | ❌      | ❌     | ✅    |
| View system statistics         | ❌      | ❌     | ✅    |

---

## 🚀 How to Use

### As a Patient
1. Register a new account with role **Patient**
2. Log in and complete your health profile
3. Go to **My Appointments** → click **➕ Book Appointment**
4. Select a doctor, choose date and time, submit
5. Go to **Prescriptions** to upload prescription images

### As a Doctor
1. Register with role **Doctor** or get assigned by Admin
2. Log in and update your **professional profile**
3. Upload your profile photo
4. Go to **My Appointments** to view and manage patient visits

### As an Admin
1. Log in with the default admin credentials
2. Use **Manage Users** to view, edit, activate/deactivate accounts
3. Use **Appointments** to approve or cancel pending requests
4. Monitor live stats from the **Admin Dashboard**

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a new branch (`git checkout -b feature/your-feature`)
3. Commit your changes (`git commit -m 'Add some feature'`)
4. Push to the branch (`git push origin feature/your-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the **MIT License**.
See the [LICENSE](LICENSE) file for details.

---

## 👨‍💻 Author

Built with ❤️ using Python & CustomTkinter.
Feel free to ⭐ star the repo if you found it useful!
