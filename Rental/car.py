from database import Database
from logger import Logger
import sqlite3
import pandas as pd

class Car:
    def __init__(self, db, logger):
        self.db = db
        self.logger = Logger()
        
    def list_available(self, filters=None):
        query = "SELECT * FROM cars WHERE is_rented = 0"
        params = []
        
        if filters:
            if 'category' in filters:
                query += " AND category = ?"
                params.append(filters['category'])
            if 'max_price' in filters:
                query += " AND daily_rate <= ?"
                params.append(filters['max_price'])
            
        cursor = self.db.conn.cursor()
        cursor.execute(query, params)
        return cursor.fetchall()
    
    def add_car(self, model, brand, category, daily_rate):
        try:
            cursor = self.db.conn.cursor()
            cursor.execute('''
                INSERT INTO cars (model, brand, category, daily_rate)
                VALUES (?, ?, ?, ?)
            ''', (model, brand, category, daily_rate))
            self.db.conn.commit()
            self.logger.log_action(None, "ADMIN", f"Added car: {brand} {model}")
            return True
        except Exception as e:
            self.logger.log_error(f"Error adding car: {str(e)}")
            return False