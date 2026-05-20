import sys
import mysql.connector
import random
from datetime import datetime, timedelta

# Force UTF-8 output on Windows
sys.stdout.reconfigure(encoding='utf-8')

# ─── DB CONNECTION ───────────────────────────────────────────────────────────
def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Simba@1205",
        database="trustfix_db"
    )

# ─── AREAS (must already exist in DB from SQL schema) ────────────────────────
AREAS = {
    1: "Vijayanagar",
    2: "Gokulam",
    3: "Jayalakshmipuram",
    4: "Kuvempunagar",
    5: "JP Nagar",
    6: "Lakshmipuram",
    7: "Nazarbad",
    8: "Hebbal",
    9: "Yadavagiri",
    10: "Siddhartha Layout"
}

CATEGORIES = ["Plumbing", "Electrical", "Cleaning", "Carpentry", "Gardening", "Cooking", "Car Wash"]

# ─── PROVIDER DATA TEMPLATES PER CATEGORY ────────────────────────────────────
PROVIDER_TEMPLATES = {
    "Plumbing": [
        ("Rajesh Sharma",   "raj.sharma",   "Raj@123",   "Pipe Leak Repair",         "Emergency pipe leak detection and repair. 24/7 service available.",          350),
        ("Suresh Kumar",    "sur.kumar",    "Sur@123",   "Bathroom Fitting",          "Full bathroom plumbing setup and renovation with quality fittings.",          800),
        ("Vikram Rao",      "vik.rao",      "Vik@123",   "Drain Cleaning",            "High-pressure drain unblocking and deep cleaning for all pipe sizes.",        400),
        ("Anand Nair",      "ana.nair",     "Ana@123",   "Water Tank Repair",         "Water tank leakage fixing and internal cleaning with anti-algae treatment.",  500),
        ("Mohan Das",       "moh.das",      "Moh@123",   "Geyser Installation",       "Safe installation of geysers, water heaters and solar heating systems.",      600),
        ("Deepak Shetty",   "dee.shetty",   "Dee@123",   "Tap & Valve Replacement",   "Quick replacement of faulty taps, valves and overhead shower fittings.",      300),
    ],
    "Electrical": [
        ("Arun Menon",      "aru.menon",    "Aru@123",   "Fan & Light Installation",  "Ceiling fan, LED light and tube light installation with wiring.",             450),
        ("Ravi Pillai",     "rav.pillai",   "Rav@123",   "MCB & Wiring",             "Miniature circuit breaker setup and complete home wiring solutions.",          700),
        ("Kiran Patil",     "kir.patil",    "Kir@123",   "AC Service",                "Split and window AC servicing, gas refill and filter cleaning.",              800),
        ("Sanjay Hegde",    "san.hegde",    "San@123",   "Inverter & UPS Setup",      "Home inverter installation, battery replacement and UPS configuration.",      900),
        ("Girish Naik",     "gir.naik",     "Gir@123",   "Socket & Switch Repair",    "Quick fixing of damaged power sockets, switches and extension boards.",       250),
        ("Prasad Kulkarni", "pra.kulkarni", "Pra@123",   "Switchboard Fitting",       "New switchboard fitting and modular socket installation for homes/offices.",   550),
    ],
    "Cleaning": [
        ("Priya Devi",      "pri.devi",     "Pri@123",   "Full House Deep Clean",     "End-to-end house deep cleaning including kitchen, bathrooms and all rooms.",  1200),
        ("Kavya Rao",       "kav.rao",      "Kav@123",   "Kitchen Cleaning",          "Professional kitchen degreasing, chimney clean and countertop sanitisation.", 600),
        ("Sunita Reddy",    "sun.reddy",    "Sun@123",   "Sofa & Carpet Cleaning",    "Steam cleaning for sofas, carpets and upholstery. Stain removal included.",   800),
        ("Meena Pillai",    "mee.pillai",   "Mee@123",   "Bathroom Sanitisation",     "Complete bathroom deep scrubbing, tile cleaning and germ sanitisation.",      400),
        ("Rekha Joshi",     "rek.joshi",    "Rek@123",   "Post-Construction Clean",   "Dust, paint and debris removal after renovation or construction work.",       1500),
        ("Anitha Kumar",    "ani.kumar",    "Ani@123",   "Office Cleaning",           "Daily or weekly office cleaning packages. Eco-friendly products used.",       1000),
    ],
    "Carpentry": [
        ("Mahesh Gowda",    "mah.gowda",    "Mah@123",   "Furniture Repair",          "Repair of wooden chairs, tables, beds and all home furniture items.",         600),
        ("Satish Naidu",    "sat.naidu",    "Sat@123",   "Modular Kitchen Fitting",   "Custom modular kitchen unit installation with precision woodwork.",           2000),
        ("Ramesh Babu",     "ram.babu",     "Ram@123",   "Door & Window Frames",      "Door frame repair, window frame fixing and wooden frame polishing.",          700),
        ("Harish Shetty",   "har.shetty",   "Har@123",   "Wardrobe Installation",     "Built-in and standalone wardrobe installation with interior fitting.",        1500),
        ("Sunil Patil",     "sun.patil",    "Sunn@123",  "False Ceiling Work",        "POP and gypsum false ceiling design and installation for homes.",            1800),
        ("Naresh Yadav",    "nar.yadav",    "Nar@123",   "Wood Polishing",            "Furniture and floor wood polishing to restore original shine and finish.",    500),
    ],
    "Gardening": [
        ("Lakshmi Bai",     "lak.bai",      "Lak@123",   "Lawn Maintenance",          "Weekly lawn mowing, edging, fertilising and garden bed care.",               800),
        ("Padma Rao",       "pad.rao",      "Pad@123",   "Plant Nursery Setup",       "Indoor and outdoor plant setup with custom garden design consultancy.",       1200),
        ("Geeta Sharma",    "gee.sharma",   "Gee@123",   "Tree Trimming",             "Safe pruning, trimming and shaping of trees and shrubs using proper tools.", 1000),
        ("Savitha Nair",    "sav.nair",     "Sav@123",   "Terrace Garden Design",     "Complete terrace and balcony garden setup with containers and planters.",     1500),
        ("Usha Devi",       "ush.devi",     "Ush@123",   "Pest Control for Plants",   "Organic and chemical-free pest treatment to protect indoor and garden plants.",500),
        ("Ratna Kumari",    "rat.kumari",   "Rat@123",   "Drip Irrigation Setup",     "Automated drip irrigation system design and installation for gardens.",       1800),
    ],
    "Cooking": [
        ("Nalini Suresh",   "nal.suresh",   "Nal@123",   "Daily Meal Preparation",    "Nutritious home-cooked lunch and dinner prepared in your kitchen daily.",    1500),
        ("Shobha Krishna",  "sho.krishna",  "Sho@123",   "Party Catering",            "Full-service catering for parties and events with custom menu planning.",    5000),
        ("Radha Menon",     "rad.menon",    "Rad@123",   "Tiffin Service",            "Freshly prepared morning tiffin/breakfast delivered to your doorstep.",      600),
        ("Ambika Rao",      "amb.rao",      "Amb@123",   "Special Diet Meals",        "Diabetic, keto, and therapeutic meal preparation by certified cook.",        1800),
        ("Girija Devi",     "gir.devi",     "Girr@123",  "South Indian Cooking",      "Authentic traditional South Indian cuisine for families and functions.",      1200),
        ("Manjula Patil",   "man.patil",    "Man@123",   "Batch Cooking",             "Prepare large quantities of food for weekly meal prep or office events.",    2000),
    ],
    "Car Wash": [
        ("Raju Velankanni", "raj.vel",      "Rajv@123",  "Basic Car Wash",            "Exterior hand wash, tyre cleaning and windshield wipe with microfibre.",      250),
        ("Thomas Mathew",   "tho.mathew",   "Tho@123",   "Premium Car Detailing",     "Full interior vacuum, dashboard polish, seat shampooing and exterior wax.",   900),
        ("Joseph Raj",      "jos.raj",      "Jos@123",   "Bike Wash & Polish",        "Two-wheeler wash, chain lubrication and seat polishing at your doorstep.",   150),
        ("Xavier Fernandes","xav.fernandes","Xav@123",   "Engine Bay Cleaning",       "Careful engine compartment degreasing and steam cleaning service.",           700),
        ("Anthony Pereira", "ant.pereira",  "Ant@123",   "Ceramic Coating",           "Professional ceramic coating for long-lasting paint protection and shine.",  3000),
        ("Robin D'Souza",   "rob.dsouza",   "Rob@123",   "Interior Sanitisation",     "Full interior UV sanitisation, fabric shampooing and odour elimination.",     600),
    ],
}

# ─── CUSTOMER USERS ───────────────────────────────────────────────────────────
CUSTOMERS = [
    ("Harshita Kumari",  "harshita.user@trustfix.com", "User@123", 1),   # Vijayanagar
    ("Pooja Nair",       "pooja.user@trustfix.com",    "User@123", 2),   # Gokulam
    ("Rahul Mehta",      "rahul.user@trustfix.com",    "User@123", 5),   # JP Nagar
    ("Sneha Krishnan",   "sneha.user@trustfix.com",    "User@123", 8),   # Hebbal
]

# ─── REVIEW COMMENTS POOL ─────────────────────────────────────────────────────
POSITIVE_REVIEWS = [
    "Excellent work! Very professional and arrived on time. Highly recommended.",
    "Superb service quality. The technician was courteous and finished the job cleanly.",
    "Very satisfied. Fixed the issue in less than an hour and the price was fair.",
    "Outstanding experience. Will definitely book again for future requirements.",
    "Prompt response, neat work. The provider explained every step clearly.",
    "Best in the area. Resolved my problem that others couldn't fix for weeks.",
    "Extremely professional. Brought all required tools and spared no effort.",
    "Trusted service. On time, within budget, and left no mess behind.",
]
NEUTRAL_REVIEWS = [
    "Decent work but took a bit longer than expected. Overall satisfactory.",
    "Service was okay, the provider was polite but could improve on speed.",
    "Work done adequately but I expected better finishing. Average experience.",
]
NEGATIVE_REVIEWS = [
    "Arrived late and left without completing the full job. Disappointing.",
    "Quality of work needs improvement. Had to call again the next day.",
]

# ─── COMPLAINT DESCRIPTIONS ───────────────────────────────────────────────────
COMPLAINTS = [
    ("Provider did not arrive at the scheduled time, causing significant inconvenience.", "Resolved"),
    ("Work was incomplete. Provider left without finishing the task properly.", "In Progress"),
    ("Poor quality material used which failed within 2 days of service.", "Open"),
    ("Provider was uncontactable after booking confirmation.", "Resolved"),
    ("Service was overpriced compared to the scope of work done.", "Open"),
    ("Provider was rude and unprofessional during the service visit.", "In Progress"),
]

# ─── RELIABILITY SCORE CALCULATOR ─────────────────────────────────────────────
def calculate_reliability_score(cursor, provider_id):
    """
    Formula:
      score = (avg_rating / 5 * 40) + (completion_rate / 100 * 40) + (20 - complaints * 5)
    Clamped between 60 and 99.
    """
    cursor.execute("""
        SELECT AVG(r.rating) as avg_rating
        FROM Reviews r
        JOIN Bookings b ON r.booking_id = b.booking_id
        JOIN Services s ON b.service_id = s.service_id
        WHERE s.provider_id = %s
    """, (provider_id,))
    row = cursor.fetchone()
    avg_rating = float(row[0]) if row and row[0] else 4.0

    cursor.execute("""
        SELECT
          COUNT(*) as total,
          SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END) as completed
        FROM Bookings b
        JOIN Services s ON b.service_id = s.service_id
        WHERE s.provider_id = %s AND b.status IN ('Completed','Cancelled')
    """, (provider_id,))
    row = cursor.fetchone()
    total = row[0] or 1
    completed = row[1] or 0
    completion_rate = (completed / total) * 100

    cursor.execute("""
        SELECT COUNT(*) as cnt
        FROM Complaints c
        JOIN Bookings b ON c.booking_id = b.booking_id
        JOIN Services s ON b.service_id = s.service_id
        WHERE s.provider_id = %s
    """, (provider_id,))
    row = cursor.fetchone()
    complaints = row[0] or 0

    score = (avg_rating / 5 * 40) + (float(completion_rate) / 100 * 40) + max(0, 20 - int(complaints) * 5)
    return max(60, min(99, round(score)))


# ─── MAIN SEED FUNCTION ───────────────────────────────────────────────────────
def seed():
    db = get_db()
    cursor = db.cursor()
    credentials_log = []

    print("=" * 60)
    print("  TrustFix Data Seeder")
    print("=" * 60)

    # ── 1. ADMIN ──────────────────────────────────────────────────
    print("\n[1/6] Creating Admin...")
    cursor.execute("""
        INSERT INTO Users (name, email, password, role, area_id)
        VALUES (%s,%s,%s,%s,%s)
        ON DUPLICATE KEY UPDATE name=name
    """, ("System Admin", "admin@trustfix.com", "admin123", "Admin", 7))
    db.commit()
    credentials_log.append(("ADMIN", "System Admin", "admin@trustfix.com", "admin123", "Nazarbad"))
    print("   ✓ admin@trustfix.com / admin123")

    # ── 2. CUSTOMERS ─────────────────────────────────────────────
    print("\n[2/6] Creating Customer Users...")
    customer_ids = []
    for name, email, pwd, area_id in CUSTOMERS:
        cursor.execute("""
            INSERT INTO Users (name, email, password, role, area_id)
            VALUES (%s,%s,%s,'Customer',%s)
            ON DUPLICATE KEY UPDATE user_id=LAST_INSERT_ID(user_id)
        """, (name, email, pwd, area_id))
        db.commit()
        customer_ids.append(cursor.lastrowid)
        credentials_log.append(("CUSTOMER", name, email, pwd, AREAS[area_id]))
        print(f"   ✓ {email} / {pwd}  ({AREAS[area_id]})")

    # ── 3. PROVIDERS & SERVICES ───────────────────────────────────
    print("\n[3/6] Creating Providers & Services across all areas...")
    # provider_id -> list of service_ids
    provider_service_map = {}

    area_suffix_counter = {}  # track unique email suffixes per provider template

    for area_id, area_name in AREAS.items():
        area_short = area_name.lower()[:3]  # vij, gok, jay …
        for category, providers in PROVIDER_TEMPLATES.items():
            cat_short = category.lower()[:2]  # pl, el, cl …
            for idx, (name, base_email, pwd, svc_title, svc_desc, svc_price) in enumerate(providers, start=1):
                email = f"{base_email}.{area_short}{idx}@trustfix.com"
                score = random.randint(75, 97)

                # Insert user
                cursor.execute("""
                    INSERT INTO Users (name, email, password, role, area_id)
                    VALUES (%s,%s,%s,'Provider',%s)
                    ON DUPLICATE KEY UPDATE user_id=LAST_INSERT_ID(user_id)
                """, (name, email, pwd, area_id))
                db.commit()
                user_id = cursor.lastrowid

                # Insert provider record
                cursor.execute("""
                    INSERT INTO Providers (user_id, primary_service, status, reliability_score)
                    VALUES (%s,%s,'Approved',%s)
                    ON DUPLICATE KEY UPDATE provider_id=LAST_INSERT_ID(provider_id)
                """, (user_id, category, score))
                db.commit()
                provider_id = cursor.lastrowid

                # Insert service
                cursor.execute("""
                    INSERT INTO Services (provider_id, title, category, description, price, availability)
                    VALUES (%s,%s,%s,%s,%s,'Available')
                """, (provider_id, svc_title, category, svc_desc, svc_price))
                db.commit()
                service_id = cursor.lastrowid

                provider_service_map[provider_id] = service_id
                credentials_log.append(("PROVIDER", name, email, pwd, area_name))

        print(f"   ✓ {area_name} – all 42 providers created")

    # ── 4. BOOKINGS ───────────────────────────────────────────────
    print("\n[4/6] Creating Sample Bookings...")
    # Grab all approved service IDs
    cursor.execute("""
        SELECT s.service_id, s.price, u.area_id
        FROM Services s
        JOIN Providers p ON s.provider_id = p.provider_id
        JOIN Users u ON p.user_id = u.user_id
        WHERE p.status = 'Approved'
    """)
    all_services = cursor.fetchall()  # (service_id, price, area_id)

    booking_ids_completed = []   # for reviews
    booking_ids_all = []         # for complaints

    statuses = ["Completed"] * 5 + ["Confirmed"] * 3 + ["Pending"] * 2
    base_date = datetime(2026, 3, 1)

    for i, (cust_id, cust_area_id) in enumerate(zip(customer_ids, [1, 2, 5, 8])):
        # Pick 8 services across areas for each customer
        sample_services = random.sample(all_services, min(8, len(all_services)))
        for j, (svc_id, svc_price, svc_area) in enumerate(sample_services):
            status = statuses[(i * 8 + j) % len(statuses)]
            booking_date = base_date + timedelta(days=random.randint(1, 60),
                                                 hours=random.choice([9, 10, 11, 14, 15, 16]))
            cursor.execute("""
                INSERT INTO Bookings (customer_id, service_id, status, booking_date)
                VALUES (%s,%s,%s,%s)
            """, (cust_id, svc_id, status, booking_date))
            db.commit()
            booking_id = cursor.lastrowid
            booking_ids_all.append((booking_id, svc_price))
            if status == "Completed":
                booking_ids_completed.append((booking_id, svc_price))

    print(f"   ✓ {len(booking_ids_all)} bookings created ({len(booking_ids_completed)} completed)")

    # ── 5. REVIEWS for completed bookings ────────────────────────
    print("\n[5/6] Adding Reviews & Complaints...")
    for booking_id, price in booking_ids_completed:
        # 80% positive, 15% neutral, 5% negative
        roll = random.random()
        if roll < 0.80:
            rating  = random.randint(4, 5)
            comment = random.choice(POSITIVE_REVIEWS)
        elif roll < 0.95:
            rating  = 3
            comment = random.choice(NEUTRAL_REVIEWS)
        else:
            rating  = random.randint(1, 2)
            comment = random.choice(NEGATIVE_REVIEWS)

        cursor.execute("""
            INSERT INTO Reviews (booking_id, rating, comment) VALUES (%s,%s,%s)
        """, (booking_id, rating, comment))

        # Add payment for completed bookings
        cursor.execute("""
            INSERT INTO Payments (booking_id, amount, status, payment_method)
            VALUES (%s,%s,'Completed',%s)
        """, (booking_id, price, random.choice(["UPI", "Card", "Cash"])))

    db.commit()
    print(f"   ✓ {len(booking_ids_completed)} reviews added")

    # ── 5b. COMPLAINTS for some bookings ──────────────────────────
    complaint_bookings = random.sample(booking_ids_all, min(10, len(booking_ids_all)))
    for (booking_id, _), (desc, status) in zip(complaint_bookings, COMPLAINTS * 2):
        cursor.execute("""
            INSERT INTO Complaints (booking_id, description, status) VALUES (%s,%s,%s)
        """, (booking_id, desc, status))
    db.commit()
    print(f"   ✓ {len(complaint_bookings)} complaints added")

    # ── 6. RECALCULATE RELIABILITY SCORES ─────────────────────────
    print("\n[6/6] Recalculating Reliability Scores...")
    cursor.execute("SELECT provider_id FROM Providers")
    all_providers = [row[0] for row in cursor.fetchall()]
    for pid in all_providers:
        score = calculate_reliability_score(cursor, pid)
        cursor.execute("UPDATE Providers SET reliability_score = %s WHERE provider_id = %s", (score, pid))
    db.commit()
    print(f"   ✓ Scores recalculated for {len(all_providers)} providers")

    cursor.close()
    db.close()

    # ── PRINT CREDENTIALS SUMMARY ─────────────────────────────────
    print("\n" + "=" * 60)
    print("  CREDENTIALS SUMMARY")
    print("=" * 60)

    print("\n🔑 ADMIN")
    print(f"   Email: admin@trustfix.com  |  Password: admin123")

    print("\n👥 CUSTOMERS")
    for role, name, email, pwd, area in credentials_log:
        if role == "CUSTOMER":
            print(f"   {name:<22} {email:<42} {pwd:<12} ({area})")

    print("\n🔧 SAMPLE PROVIDER CREDENTIALS (first 5 per category)")
    for cat in CATEGORIES:
        print(f"\n  ── {cat} ──")
        count = 0
        for role, name, email, pwd, area in credentials_log:
            if role == "PROVIDER" and area == "Vijayanagar":
                # Check if this is a provider in this category by email pattern
                base = PROVIDER_TEMPLATES[cat][0][1]  # first provider email base
                if any(email.startswith(t[1]) for t in PROVIDER_TEMPLATES[cat]):
                    print(f"   {name:<22} {email:<48} {pwd}")
                    count += 1
                    if count >= 6:
                        break

    print("\n" + "=" * 60)
    print("  ✅ SEEDING COMPLETE")
    print(f"  Total Providers : {len(all_providers)}")
    print(f"  Total Customers : {len(customer_ids)}")
    print(f"  Total Bookings  : {len(booking_ids_all)}")
    print(f"  Total Reviews   : {len(booking_ids_completed)}")
    print(f"  Total Complaints: {len(complaint_bookings)}")
    print("=" * 60)


if __name__ == "__main__":
    seed()
