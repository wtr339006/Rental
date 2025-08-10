from database import Database
from logger import Logger
from datetime import datetime, timedelta
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

def get_client_statistics(self, client_id):
    cursor = self.db.conn.cursor()
    cursor.execute('''
        SELECT r.start_date, r.end_date, r.total_cost, c.model, c.brand
        FROM rentals r
        JOIN cars c ON r.car_id = c.id
        WHERE r.client_id = ?
    ''', (client_id,))
    
    rentals = cursor.fetchall()
    
    if not rentals:
        return None
        

    df = pd.DataFrame(rentals, columns=['start_date', 'end_date', 'total_cost', 'model', 'brand'])
    df['start_date'] = pd.to_datetime(df['start_date'])
    df['duration'] = (pd.to_datetime(df['end_date']) - df['start_date']).dt.days
    
    stats = {
        'total_rentals': len(df),
        'total_spent': df['total_cost'].sum(),
        'avg_duration': df['duration'].mean(),
        'favorite_car': df['model'].mode()[0]
    }
    
    return stats, df

def visualize_stats(self, client_id):
    stats, df = self.get_client_statistics(client_id)
    if stats is None:
        print("No rental history found")
        return
        

    df['month'] = df['start_date'].dt.to_period('M')
    monthly_spending = df.groupby('month')['total_cost'].sum()
    
    plt.figure(figsize=(12, 5))
    monthly_spending.plot(kind='bar')
    plt.title("Monthly Spending")
    plt.ylabel("Total Amount ($)")
    plt.xlabel("Month")
    plt.tight_layout()
    plt.grid(True)
    plt.show()


def get_client_statistics(self, client_id):
        """Get detailed statistics about a client's rental history"""
        cursor = self.db.conn.cursor()
        

        cursor.execute('''
            SELECT r.start_date, r.end_date, r.total_cost, c.model, c.brand, c.category,
                   r.late_fee
            FROM rentals r
            JOIN cars c ON r.car_id = c.id
            WHERE r.client_id = ?
        ''', (client_id,))
        
        rentals = cursor.fetchall()
        
        if not rentals:
            return None, None
            

        df = pd.DataFrame(rentals, columns=[
            'start_date', 'end_date', 'total_cost', 'model', 
            'brand', 'category', 'late_fee'
        ])
        

        df['start_date'] = pd.to_datetime(df['start_date'])
        df['end_date'] = pd.to_datetime(df['end_date'])
        df['duration'] = (df['end_date'] - df['start_date']).dt.days
        

        stats = {
            'total_rentals': len(df),
            'total_cars_rented': df['model'].nunique(),
            'total_amount_spent': df['total_cost'].sum(),
            'average_duration': df['duration'].mean(),
            'most_rented_car': df['model'].mode()[0],
            'favorite_category': df['category'].mode()[0],
            'total_late_fees': df['late_fee'].sum()
        }
        
        return stats, df
    
def visualize_client_stats(self, client_id):
        """Generate visualizations for client rental statistics"""
        stats, df = self.get_client_statistics(client_id)
        if stats is None:
            print("No rental history found for this client")
            return
        
        plt.figure(figsize=(15, 10))
        

        plt.subplot(2, 2, 1)
        df['month'] = df['start_date'].dt.to_period('M')
        monthly_spending = df.groupby('month')['total_cost'].sum()
        monthly_spending.plot(kind='bar', color='skyblue')
        plt.title("Monthly Spending")
        plt.ylabel("Total Amount ($)")
        plt.xlabel("Month")
        plt.grid(True, alpha=0.3)
        

        plt.subplot(2, 2, 2)
        plt.hist(df['duration'], bins=10, color='salmon', edgecolor='black')
        plt.axvline(stats['average_duration'], color='blue', linestyle='--', label='Average')
        plt.title("Rental Duration Distribution")
        plt.xlabel("Duration (days)")
        plt.ylabel("Frequency")
        plt.legend()
        plt.grid(True, alpha=0.3)
        

        plt.subplot(2, 2, 3)
        category_counts = df['category'].value_counts()
        category_counts.plot(kind='pie', autopct='%1.1f%%', startangle=90)
        plt.title("Car Categories Rented")
        plt.ylabel("")
        

        plt.subplot(2, 2, 4)
        df = df.sort_values('start_date')
        df['cumulative_rentals'] = range(1, len(df)+1)
        plt.plot(df['start_date'], df['cumulative_rentals'], marker='o')
        plt.title("Rental Timeline")
        plt.xlabel("Date")
        plt.ylabel("Cumulative Rentals")
        plt.grid(True, alpha=0.3)
        
        plt.suptitle(f"Rental Statistics for Client {client_id}")
        plt.tight_layout()
        plt.show()
        return stats, df