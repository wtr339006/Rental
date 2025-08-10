from database import Database
from logger import Logger
import re
import sqlite3

class Client:
    def __init__(self, db, logger):
        self.db = db
        self.logger = Logger()
        self.current_client_id = None
        self.failed_attempts = {}
        
    def validate_email(self, email):
        pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        return re.match(pattern, email) is not None
        
    def register(self, name, email, phone, driver_license=None):
        if not self.validate_email(email):
            self.logger.log_error("Invalid email format during registration")
            return False
            
        try:
            cursor = self.db.conn.cursor()
            cursor.execute('''
                INSERT INTO clients (name, email, phone, driver_license)
                VALUES (?, ?, ?, ?)
            ''', (name, email, phone, driver_license))
            self.db.conn.commit()
            self.logger.log_action(cursor.lastrowid, "REGISTER", f"New client: {name}")
            return True
        except sqlite3.IntegrityError:
            self.logger.log_error("Email already exists during registration")
            return False

    def login(self, email=None, client_id=None):
        """Login using either email or client ID"""
        cursor = self.db.conn.cursor()
        
        try:
            if email:
                if not self.validate_email(email):
                    self.logger.log_error("Invalid email format during login")
                    return False, "Invalid email format"
                    
                cursor.execute('''
                    SELECT id, name FROM clients WHERE email = ?
                ''', (email,))
            elif client_id:
                cursor.execute('''
                    SELECT id, name FROM clients WHERE id = ?
                ''', (client_id,))
            else:
                return False, "Please provide email or client ID"
                
            client = cursor.fetchone()
            
            if client:
                self.current_client_id = client[0]
                self.logger.log_action(client[0], "LOGIN", "Successful login")
                return True, f"Welcome back, {client[1]}!"
            else:
                self.logger.log_error(f"Login failed for {email or client_id}")
                return False, "Client not found"
                
        except Exception as e:
            self.logger.log_error(f"Login error: {str(e)}")
            return False, "Login error occurred"
        
    def update_profile(self, client_id, **updates):
        """Update client information with validation"""
        if not updates:
            self.logger.log_error("No updates provided for client profile")
            return False

        try:
            cursor = self.db.conn.cursor()

            if 'email' in updates and not self.validate_email(updates['email']):
                self.logger.log_error(f"Invalid email format: {updates['email']}")
                return False

            set_clauses = []
            params = []
            for field, value in updates.items():
                set_clauses.append(f"{field} = ?")
                params.append(value)
            params.append(client_id)

            update_query = f'''
                UPDATE clients
                SET {', '.join(set_clauses)}
                WHERE id = ?
            '''

            cursor.execute(update_query, params)
            self.db.conn.commit()

            changes = ", ".join([f"{k}: {v}" for k, v in updates.items()])
            self.logger.log_action(client_id, "PROFILE_UPDATE", changes)

            return True

        except sqlite3.IntegrityError:
            self.logger.log_error("Email already exists during profile update")
            return False
        except Exception as e:
            self.logger.log_error(f"Error updating profile: {str(e)}")
            return False