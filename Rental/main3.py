from client import Client
from car import Car
from rental import Rental
from database import Database
from logger import Logger
import matplotlib.pyplot as plt
import pandas as pd

def main_menu():
    print("\nCar Rental System")
    print("1. Register")
    print("2. Login")
    print("3. View Available Cars")
    print("4. Exit")
    return input("Choose an option: ")

def logged_in_menu():
    print("\nLogged In Menu")
    print("1. View Available Cars")
    print("2. Rent a Car")
    print("3. Return a Car")
    print("4. View My Rentals")
    print("5. View Statistics")
    print("6. Update Profile")
    print("7. Logout")
    return input("Choose an option: ")

def admin_menu():
    print("\nAdmin Menu")
    print("1. Add Car")
    print("2. View All Rentals")
    print("3. Back to Main Menu")
    return input("Choose an option: ")

def login_menu(client):
    print("\nLogin Options:")
    print("1. Login with Email")
    print("2. Login with Client ID")
    print("3. Back to Main Menu")
    choice = input("Choose an option: ")
    
    if choice == '1':
        email = input("Enter your email: ")
        success, message = client.login(email=email)
        print(message)
        return success
    elif choice == '2':
        client_id = input("Enter your client ID: ")
        success, message = client.login(client_id=client_id)
        print(message)
        return success
    return False

def view_statistics_menu(rental, client_id):
    stats, _ = rental.get_client_statistics(client_id)
    if stats is None:
        print("No rental history available for statistics")
        return
        
    print("\n=== Your Rental Statistics ===")
    print(f"Total Rentals: {stats['total_rentals']}")
    print(f"Different Cars Rented: {stats['total_cars_rented']}")
    print(f"Total Amount Spent: ${stats['total_amount_spent']:.2f}")
    print(f"Average Rental Duration: {stats['average_duration']:.1f} days")
    print(f"Most Rented Car: {stats['most_rented_car']}")
    print(f"Favorite Category: {stats['favorite_category']}")
    print(f"Total Late Fees Paid: ${stats['total_late_fees']:.2f}")
    
    print("\nVisualization Options:")
    print("1. View All Visualizations")
    print("2. Back to Menu")
    
    choice = input("Choose an option (1-2): ")
    if choice == '1':
        rental.visualize_client_stats(client_id)


def update_profile_menu(client):
    if not client.current_client_id:
        print("Please login first")
        return
        
    print("\nUpdate Profile")
    print("Which information would you like to update?")
    print("1. Name")
    print("2. Email")
    print("3. Phone Number")
    print("4. Driver License")
    print("5. Cancel")
    
    choice = input("Choose an option (1-5): ")
    updates = {}
    
    if choice == '1':
        updates['name'] = input("Enter new name: ")
    elif choice == '2':
        updates['email'] = input("Enter new email: ")
    elif choice == '3':
        updates['phone'] = input("Enter new phone number: ")
    elif choice == '4':
        updates['driver_license'] = input("Enter new driver license: ") or None
    elif choice == '5':
        return
        
    if updates and client.update_profile(client.current_client_id, **updates):
        print("Profile updated successfully!")
    else:
        print("Failed to update profile")

def main():
    db = Database('car_rental.db')
    logger = Logger()
    

    client = Client(db, logger)
    car = Car(db, logger)
    rental = Rental(db, logger)
    admin_password = "admin123"
    
    while True:
        if not client.current_client_id:
            choice = main_menu()
            
            if choice == '1':
                name = input("Name: ")
                email = input("Email: ")
                phone = input("Phone: ")
                license = input("Driver License (optional): ") or None
                if client.register(name, email, phone, license):
                    print("Registration successful!")
                else:
                    print("Registration failed.")

            elif choice == '2':
                login_menu(client)
                
            elif choice == '3':
                print("\nAvailable Cars:")
                cars = car.list_available()
                for c in cars:
                    print(f"ID: {c[0]}, {c[2]} {c[1]} - ${c[4]}/day ({c[3]})")
                    
            elif choice == '4':
                print("Goodbye!")
                break
                
        else:
            if client.current_client_id == "admin":
                choice = admin_menu()
                
                if choice == '1':
                    model = input("Model: ")
                    brand = input("Brand: ")
                    category = input("Category: ")
                    daily_rate = float(input("Daily rate: "))
                    if car.add_car(model, brand, category, daily_rate):
                        print("Car added successfully!")
                
                elif choice == '2':
                    print("\nAll Rentals:")
                    cursor = db.conn.cursor()
                    cursor.execute('''
                        SELECT r.id, c.model, c.brand, cl.name, r.start_date, r.status 
                        FROM rentals r
                        JOIN cars c ON r.car_id = c.id
                        JOIN clients cl ON r.client_id = cl.id
                    ''')
                    for row in cursor.fetchall():
                        print(f"ID:{row[0]} {row[2]} {row[1]} - Client:{row[3]} - {row[4]} ({row[5]})")
                
            else:
                choice = logged_in_menu()
                
                if choice == '1':
                    print("\nAvailable Cars:")
                    cars = car.list_available()
                    for c in cars:
                        print(f"ID: {c[0]}, {c[2]} {c[1]} - ${c[4]}/day ({c[3]})")
                        
                elif choice == '2':
                    car_id = input("Enter car ID to rent: ")
                    days = input("Enter rental days: ")
                    try:
                        if rental.rent_car(client.current_client_id, int(car_id), int(days)):
                            print("Car rented successfully!")
                    except ValueError:
                        print("Invalid input")

                elif choice == '3':
                    print("\nYour Active Rentals:")
                    cursor = db.conn.cursor()
                    cursor.execute('''
                        SELECT r.id, c.model, c.brand, r.start_date, r.expected_return_date 
                        FROM rentals r JOIN cars c ON r.car_id = c.id
                        WHERE r.client_id = ? AND r.status = 'active'
                    ''', (client.current_client_id,))
                    
                    for row in cursor.fetchall():
                        print(f"ID:{row[0]} {row[2]} {row[1]} - {row[3]} to {row[4]}")
                    
                    rental_id = input("\nEnter rental ID to return: ")
                    if rental.return_car(rental_id, client.current_client_id):
                        print("Car returned successfully!")

                elif choice == '4':
                    print("\nYour Rentals:")
                    cursor = db.conn.cursor()
                    cursor.execute('''
                        SELECT r.id, c.model, c.brand, r.start_date, r.end_date, r.status 
                        FROM rentals r JOIN cars c ON r.car_id = c.id
                        WHERE r.client_id = ?
                    ''', (client.current_client_id,))
                    
                    for row in cursor.fetchall():
                        print(f"ID:{row[0]} {row[2]} {row[1]} - {row[3]} to {row[4]} ({row[5]})")

                elif choice == '5':
                    view_statistics_menu(rental, client.current_client_id)
                    
                elif choice == '6':
                    update_profile_menu(client)
                    
                elif choice == '7':
                    client.current_client_id = None
                    print("Logged out successfully!")

if __name__ == "__main__":
    main()