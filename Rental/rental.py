from database import Database
from logger import Logger
from datetime import datetime, timedelta
import pandas as pd
import matplotlib.pyplot as plt
import sqlite3

class Rental:
    def __init__(self, db, logger):
        self.db = db
        self.logger = Logger()
        
    def rent_car(self, client_id, car_id, days):
        if days <= 0:
            self.logger.log_error(f"Invalid rental days: {days}")
            return False
            
        try:
            cursor = self.db.conn.cursor()
            cursor.execute("SELECT daily_rate, is_rented FROM cars WHERE id = ?", (car_id,))
            car = cursor.fetchone()
            
            if not car or car[1] == 1:
                self.logger.log_error(f"Car {car_id} not available for rent")
                return False
                
            daily_rate = car[0]
            total_cost = daily_rate * days
            start_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            expected_return = (datetime.now() + timedelta(days=days)).strftime('%Y-%m-%d')
            
            cursor.execute('''
                INSERT INTO rentals (client_id, car_id, start_date, expected_return_date, total_cost)
                VALUES (?, ?, ?, ?, ?)
            ''', (client_id, car_id, start_date, expected_return, total_cost))
            
            cursor.execute("UPDATE cars SET is_rented = 1 WHERE id = ?", (car_id,))
            
            self.db.conn.commit()
            self.logger.log_action(client_id, "RENT", f"Car ID: {car_id} for {days} days")
            return True
            
        except Exception as e:
            self.logger.log_error(f"Error during car rental: {str(e)}")
            return False
    
    def get_client_statistics(self, client_id):
        """Generate comprehensive statistics for a client"""
        cursor = self.db.conn.cursor()
        
        cursor.execute('''
            SELECT r.start_date, r.end_date, r.total_cost, r.late_fee, 
                   c.model, c.brand, c.category
            FROM rentals r
            JOIN cars c ON r.car_id = c.id
            WHERE r.client_id = ?
            ORDER BY r.start_date
        ''', (client_id,))
        
        rentals = cursor.fetchall()
        
        if not rentals:
            return None, None
            
        df = pd.DataFrame(rentals, columns=[
            'start_date', 'end_date', 'total_cost', 'late_fee', 
            'model', 'brand', 'category'
        ])
        
        df['start_date'] = pd.to_datetime(df['start_date'])
        df['end_date'] = pd.to_datetime(df['end_date'])
        df['duration'] = (df['end_date'] - df['start_date']).dt.days
        df['month'] = df['start_date'].dt.to_period('M')
        df['total_paid'] = df['total_cost'] + df['late_fee']
        
        stats = {
            'total_rentals': len(df),
            'total_cars_rented': df['model'].nunique(),
            'total_amount_spent': df['total_paid'].sum(),
            'average_duration': df['duration'].mean(),
            'most_rented_car': df['model'].mode()[0],
            'favorite_category': df['category'].mode()[0],
            'total_late_fees': df['late_fee'].sum()
        }
        
        return stats, df

    def visualize_client_stats(self, client_id):
        """Generate visualizations for client statistics"""
        stats, df = self.get_client_statistics(client_id)
        if stats is None:
            print("No rental history available for visualization")
            return
            
        plt.figure(figsize=(15, 10))
        

        plt.subplot(2, 2, 1)
        monthly_spending = df.groupby('month')['total_paid'].sum()
        monthly_spending.plot(kind='bar', color='skyblue')
        plt.title("Monthly Spending")
        plt.ylabel("Total Amount ($)")
        plt.xlabel("Month")
        plt.grid(True)
        plt.savefig("plots/monthly_spending_client_.png")
        plt.close()
        

        plt.subplot(2, 2, 2)
        category_counts = df['category'].value_counts()
        category_counts.plot(kind='pie', autopct='%1.1f%%')
        plt.title("Car Categories Rented")
        plt.ylabel("")
        plt.savefig("plots/car_categories_client_.png")
        plt.close()
        

        plt.subplot(2, 2, 3)
        df['duration'].plot(kind='hist', bins=10, color='darkgreen')
        plt.title("Rental Duration Distribution")
        plt.xlabel("Days")
        plt.ylabel("Frequency")
        plt.grid(True)
        plt.savefig("plots/rental_duration_client_.png")
        plt.close()
        
        
        plt.subplot(2, 2, 4)
        top_cars = df['model'].value_counts().head(5)
        top_cars.plot(kind='bar', color='blue')
        plt.title("Top 5 Most Rented Cars")
        plt.xlabel("Number of Rentals")
        plt.grid(True)
        plt.savefig("plots/top_rented_cars_client_.png")
        plt.close()
        
        plt.tight_layout()
        plt.show()    
        
    def return_car(self, rental_id, client_id):
        try:
            cursor = self.db.conn.cursor()
            
            cursor.execute('''
                SELECT car_id, start_date, expected_return_date, total_cost
                FROM rentals
                WHERE id = ? AND client_id = ? AND status = 'active'
            ''', (rental_id, client_id))
            
            rental_data = cursor.fetchone()
            
            if not rental_data:
                self.logger.log_error(f"Invalid return attempt: Rental {rental_id} by Client {client_id}")
                return False
                
            car_id = rental_data[0]
            return_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            expected_return = datetime.strptime(rental_data[2], '%Y-%m-%d')
            actual_return = datetime.now()
            days_late = (actual_return - expected_return).days
            late_fee = max(0, days_late) * (rental_data[3] * 0.2)  # 20% of daily rate per day late
            
            cursor.execute('''
                UPDATE rentals
                SET end_date = ?,
                    status = 'completed',
                    late_fee = ?
                WHERE id = ?
            ''', (return_date, late_fee, rental_id))
            
            cursor.execute('''
                UPDATE cars
                SET is_rented = 0
                WHERE id = ?
            ''', (car_id,))
            
            self.db.conn.commit()
            
            details = f"Car ID: {car_id}, Days late: {days_late}, Fee: ${late_fee:.2f}"
            self.logger.log_action(client_id, "RETURN", details)
            
            return True
            
        except Exception as e:
            self.logger.log_error(f"Error during return: {str(e)}")
            return False        