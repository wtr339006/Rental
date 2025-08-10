import sqlite3
import os
from datetime import datetime

class Database:
    def __init__(self, db_name='car_rental.db'):
        self.conn = sqlite3.connect(db_name)
        self.create_tables()
        
    def create_tables(self):
        cursor = self.conn.cursor()
        
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS clients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                phone TEXT NOT NULL,
                driver_license TEXT,
                registration_date TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cars (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                model TEXT NOT NULL,
                brand TEXT NOT NULL,
                category TEXT NOT NULL,
                daily_rate REAL NOT NULL,
                is_rented INTEGER DEFAULT 0
            )
        ''')
        

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS rentals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER NOT NULL,
                car_id INTEGER NOT NULL,
                start_date TEXT NOT NULL,
                end_date TEXT,
                expected_return_date TEXT NOT NULL,
                total_cost REAL,
                late_fee REAL DEFAULT 0,
                status TEXT DEFAULT 'active',
                FOREIGN KEY (client_id) REFERENCES clients(id),
                FOREIGN KEY (car_id) REFERENCES cars(id)
            )
        ''')
        
        self.conn.commit()