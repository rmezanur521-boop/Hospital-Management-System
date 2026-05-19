# config.py - Database and App Configuration

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "hospital_management",
    "user": "postgres",         # your username
    "password": "789798" # your password
}
UPLOAD_DIRS = {
    "prescriptions": "assets/uploads/prescriptions",
    "doctor_photos": "assets/uploads/doctor_photos",
    "default_avatar": "assets/default_avatar.png"
}
APP_CONFIG = {
    "app_name": "Hospital Management System",
    "version": "1.0.0",
    "window_size": "1200x700",
    "min_size": (1100, 650),
}