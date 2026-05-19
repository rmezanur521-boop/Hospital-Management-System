# database/connection.py - PostgreSQL Connection Manager

import psycopg2
from psycopg2.extras import RealDictCursor
import config


class DatabaseConnection:
    _instance = None

    def __init__(self):
        self.conn = None
        self.connect()

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = DatabaseConnection()
        return cls._instance

    def connect(self):
        try:
            self.conn = psycopg2.connect(**config.DB_CONFIG)
            self.conn.autocommit = False
            print("✅ Database connected successfully.")
        except Exception as e:
            print(f"❌ Database connection failed: {e}")
            raise

    def get_cursor(self):
        try:
            if self.conn.closed:
                self.connect()
            return self.conn.cursor(cursor_factory=RealDictCursor)
        except Exception:
            self.connect()
            return self.conn.cursor(cursor_factory=RealDictCursor)

    def commit(self):
        self.conn.commit()

    def rollback(self):
        self.conn.rollback()

    def close(self):
        if self.conn and not self.conn.closed:
            self.conn.close()


def get_db():
    return DatabaseConnection.get_instance()