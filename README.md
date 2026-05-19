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
