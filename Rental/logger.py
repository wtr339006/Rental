import csv
import os
from datetime import datetime

class Logger:
    @staticmethod
    def log_action(client_id, action, details):
        with open('actions_log.csv', 'a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([datetime.now(), client_id, action, details])
            
    @staticmethod
    def log_error(error_message):
        with open('error_log.txt', 'a') as file:
            file.write(f"[{datetime.now()}] ERROR: {error_message}\n")