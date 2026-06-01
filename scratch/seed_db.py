import mysql.connector
import random
from datetime import datetime, timedelta

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Simba@1205',
    'database': 'trustfix_db'
}

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)

def reset_database():
    conn = get_connection()
    cursor = conn.cursor()
    
    print("Cleaning existing data...")
    # Order matters due to foreign keys
    tables_to_clear = [
        "Complaints", "Payments", "Reviews", "Bookings", 
        "ProviderAvailability", "Services", "Providers"
    ]
    
    for table in tables_to_clear:
        cursor.execute(f"DELETE FROM {table}")
        cursor.execute(f"ALTER TABLE {table} AUTO_INCREMENT = 1")
    
    # Delete users except admin
    cursor.execute("DELETE FROM Users WHERE role != 'Admin'")
    cursor.execute("ALTER TABLE Users AUTO_INCREMENT = 2") # Assuming admin is ID 1
    
    conn.commit()
    cursor.close()
    conn.close()
    print("Database reset successful (except Admin).")

def populate_database():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    
    # 1. Get Areas
    cursor.execute("SELECT area_id, name FROM Areas")
    areas = cursor.fetchall()
    area_map = {a['name']: a['area_id'] for a in areas}
    area_ids = [a['area_id'] for a in areas]
    
    categories = ["Plumbing", "Electrical", "Cleaning", "Carpentry", "Gardening", "Cooking", "Car Wash"]
    
    credentials = {
        "Admin": [{"email": "admin@trustfix.com", "password": "admin123"}],
        "Providers": [],
        "Customers": []
    }

    # 2. Helper to generate random names
    first_names = [
        "Rohan", "Ananya", "Vikram", "Sana", "Arjun", "Ishita", "Aditya", "Meera", "Siddharth", "Tara",
        "Karan", "Dia", "Rahul", "Nia", "Sameer", "Riya", "Yash", "Zoya", "Aakash", "Kiara",
        "Pranav", "Sneha", "Varun", "Pooja", "Abhishek", "Kavya", "Rishi", "Tanya", "Manish", "Shreya",
        "Vivek", "Anjali", "Gaurav", "Preeti", "Sandeep", "Swati", "Rajesh", "Jyoti", "Manoj", "Bhavna",
        "Sunil", "Lata", "Prakash", "Usha", "Vinay", "Rekha", "Sanjay", "Geeta", "Anil", "Seema"
    ]
    last_names = [
        "Iyer", "Nair", "Sharma", "Verma", "Patil", "Deshmukh", "Reddy", "Menon", "Joshi", "Kulkarni",
        "Gupta", "Malhotra", "Mehta", "Bose", "Chatterjee", "Banerjee", "Sengupta", "Das", "Singh", "Yadav",
        "Prasad", "Mishra", "Trivedi", "Pandey", "Chauhan", "Rathore", "Pillai", "Shetty", "Hegde", "Gowda",
        "Murthy", "Rao", "Naidu", "D'Souza", "Fernandes", "Lobo", "Pereira", "Khan", "Ahmed", "Ansari"
    ]

    def get_random_name():
        return f"{random.choice(first_names)} {random.choice(last_names)}"

    # 3. Create Providers (6 per category = 42 providers)
    print(f"Creating 42 Providers...")
    provider_ids = []
    used_names = set()
    
    for i in range(42):
        name = get_random_name()
        while name in used_names:
            name = get_random_name()
        used_names.add(name)
        
        category = categories[i % len(categories)]
        email = name.lower().replace(" ", ".") + "@trustfix.com"
        password = name.split()[0] + "@123"
        area_id = random.choice(area_ids)
        
        # Insert User
        cursor.execute(
            "INSERT INTO Users (name, email, password, role, area_id) VALUES (%s, %s, %s, %s, %s)",
            (name, email, password, 'Provider', area_id)
        )
        user_id = cursor.lastrowid
        
        # Insert Provider
        score = random.randint(75, 95)
        cursor.execute(
            "INSERT INTO Providers (user_id, primary_service, reliability_score, status) VALUES (%s, %s, %s, %s)",
            (user_id, category, score, 'Approved')
        )
        provider_id = cursor.lastrowid
        provider_ids.append(provider_id)
        
        credentials["Providers"].append({"name": name, "email": email, "password": password, "category": category})
        
        # Create a Service for the provider
        titles = {
            "Plumbing": ["Professional Plumbing", "Sink & Tap Repair", "Toilet Installation"],
            "Electrical": ["Safe Wiring Check", "Appliance Repair", "Light & Fan Fix"],
            "Cleaning": ["Deep Home Cleaning", "Sofa Cleaning Service", "Kitchen Sanitization"],
            "Carpentry": ["Furniture Repair", "Custom Shelving", "Door & Window Fix"],
            "Gardening": ["Lawn Care", "Plant Maintenance", "Hedge Trimming"],
            "Cooking": ["Weekly Home Cooking", "Event Catering", "Meal Prep Service"],
            "Car Wash": ["Standard Exterior Wash", "Full Detailing", "Interior Cleaning"]
        }
        title = random.choice(titles[category])
        price = random.choice([450, 750, 1100, 1400, 2200])
        cursor.execute(
            "INSERT INTO Services (provider_id, title, description, price, category) VALUES (%s, %s, %s, %s, %s)",
            (provider_id, title, f"Experienced {category} service provider. High-quality work and reliable service.", price, category)
        )
        
        # Availability slots (Next 3 days)
        today = datetime.now().date()
        for d in range(1, 4):
            date_str = (today + timedelta(days=d)).strftime('%Y-%m-%d')
            for hour in range(9, 18, 2):
                cursor.execute(
                    "INSERT INTO ProviderAvailability (provider_id, slot_date, slot_time, status) VALUES (%s, %s, %s, %s)",
                    (provider_id, date_str, f"{hour:02d}:00", 'Available')
                )

    # 4. Create Customers (10 users)
    print(f"Creating 10 Customers...")
    customer_user_ids = []
    for _ in range(10):
        name = get_random_name()
        while name in used_names:
            name = get_random_name()
        used_names.add(name)
        
        email = name.lower().replace(" ", ".") + "@trustfix.com"
        password = "User@123"
        area_id = random.choice(area_ids)
        
        cursor.execute(
            "INSERT INTO Users (name, email, password, role, area_id) VALUES (%s, %s, %s, %s, %s)",
            (name, email, password, 'Customer', area_id)
        )
        customer_user_ids.append(cursor.lastrowid)
        credentials["Customers"].append({"name": name, "email": email, "password": password})

    # 5. Create Mock Bookings (25 bookings)
    print("Creating 25 Mock Bookings...")
    booking_ids = []
    statuses = ["Pending", "Confirmed", "Completed", "Cancelled"]
    
    # Get all service IDs
    cursor.execute("SELECT service_id, provider_id, price FROM Services")
    services_list = cursor.fetchall()
    
    for i in range(25):
        customer_id = random.choice(customer_user_ids)
        service = random.choice(services_list)
        status = random.choice(statuses)
        
        # Date: mostly past for realism
        if status == "Completed" or status == "Cancelled":
            date = datetime.now() - timedelta(days=random.randint(1, 15))
        else:
            date = datetime.now() + timedelta(days=random.randint(1, 5))
            
        cursor.execute(
            "INSERT INTO Bookings (customer_id, service_id, booking_date, status) VALUES (%s, %s, %s, %s)",
            (customer_id, service['service_id'], date.strftime('%Y-%m-%d %H:%M:%S'), status)
        )
        b_id = cursor.lastrowid
        booking_ids.append({"id": b_id, "status": status, "price": service['price']})
        
        # If completed, add review and payment
        if status == "Completed":
            # Review
            rating = random.choice([4, 5, 5, 5, 3])
            comments = [
                "Excellent service, very professional.", "Fixed the issue quickly. Recommended.",
                "Good quality work.", "Very polite and punctual.", "Value for money."
            ]
            cursor.execute(
                "INSERT INTO Reviews (booking_id, rating, comment) VALUES (%s, %s, %s)",
                (b_id, rating, random.choice(comments))
            )
            # Payment
            cursor.execute(
                "INSERT INTO Payments (booking_id, amount, payment_method, status) VALUES (%s, %s, %s, %s)",
                (b_id, service['price'], random.choice(['UPI', 'Card', 'Cash']), 'Completed')
            )
        
        # Add a few complaints
        if i % 8 == 0:
            cursor.execute(
                "INSERT INTO Complaints (booking_id, description, status) VALUES (%s, %s, %s)",
                (b_id, "Service was delayed by over an hour.", random.choice(['Open', 'In Progress', 'Resolved']))
            )

    conn.commit()
    cursor.close()
    conn.close()
    
    return credentials

def print_credentials(creds):
    print("\n" + "="*60)
    print("TRUSTFIX DEMO CREDENTIALS")
    print("="*60)
    
    print("\nADMIN ACCOUNT")
    for a in creds["Admin"]:
        print(f"  - Email: {a['email']} | Password: {a['password']}")
        
    print("\nSAMPLE CUSTOMERS")
    for c in creds["Customers"][:3]:
        print(f"  - Email: {c['email']} | Password: {c['password']} ({c['name']})")
    print(f"  ... and {len(creds['Customers'])-3} more.")

    print("\nSAMPLE PROVIDERS")
    for p in creds["Providers"][:7]:
        print(f"  - Email: {p['email']} | Password: {p['password']} ({p['name']} - {p['category']})")
    print(f"  ... and {len(creds['Providers'])-7} more.")
    print("="*60)

if __name__ == "__main__":
    try:
        reset_database()
        creds = populate_database()
        print_credentials(creds)
        print("\nDatabase repopulated with fresh realistic data (non-celebrity names).")
    except Exception as e:
        print(f"Error: {e}")
