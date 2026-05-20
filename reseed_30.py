"""
TrustFix - Clean Reseed: 30 Providers (6 per category, 5 categories)
Clears all existing providers/services/bookings/reviews/complaints,
keeps Admin + Customers, then inserts 30 fresh providers.
"""
import sys
import mysql.connector

sys.stdout.reconfigure(encoding='utf-8')

DB = dict(host="localhost", user="root", password="Simba@1205", database="trustfix_db")

# ── 10 Mysore areas (area_id 1-10 already in DB) ─────────────────────────────
AREAS = {
    1: "Vijayanagar", 2: "Gokulam",          3: "Jayalakshmipuram",
    4: "Kuvempunagar", 5: "JP Nagar",         6: "Lakshmipuram",
    7: "Nazarbad",    8: "Hebbal",            9: "Yadavagiri",
    10: "Siddhartha Layout"
}

# ── 5 categories × 6 providers = 30 total ────────────────────────────────────
# (name, email, password, area_id, svc_title, svc_desc, price, score)
PROVIDERS = {
    "Plumbing": [
        ("Rajesh Sharma",    "raj.sharma@trustfix.com",    "Raj@1234",  1,  "Pipe Leak Repair",       "Emergency pipe leak detection and repair. 24/7 service.",               350, 92),
        ("Suresh Kumar",     "sur.kumar@trustfix.com",     "Sur@1234",  3,  "Bathroom Fitting",       "Full bathroom plumbing setup and renovation.",                          800, 88),
        ("Vikram Rao",       "vik.rao@trustfix.com",       "Vik@1234",  5,  "Drain Cleaning",         "High-pressure drain unblocking for all pipe sizes.",                    400, 85),
        ("Anand Nair",       "ana.nair@trustfix.com",      "Ana@1234",  7,  "Water Tank Repair",      "Tank leakage fixing and internal cleaning.",                            500, 90),
        ("Mohan Das",        "moh.das@trustfix.com",       "Moh@1234",  9,  "Geyser Installation",    "Safe installation of geysers and water heaters.",                       600, 87),
        ("Deepak Shetty",    "dee.shetty@trustfix.com",    "Dee@1234",  2,  "Tap & Valve Repair",     "Quick replacement of faulty taps and shower fittings.",                 300, 83),
    ],
    "Electrical": [
        ("Arun Menon",       "aru.menon@trustfix.com",     "Aru@1234",  4,  "Fan & Light Install",    "Ceiling fan, LED light installation with proper wiring.",               450, 94),
        ("Ravi Pillai",      "rav.pillai@trustfix.com",    "Rav@1234",  6,  "MCB & Wiring",           "Circuit breaker setup and complete home wiring.",                       700, 89),
        ("Kiran Patil",      "kir.patil@trustfix.com",     "Kir@1234",  8,  "AC Service",             "Split AC servicing, gas refill and filter cleaning.",                   800, 91),
        ("Sanjay Hegde",     "san.hegde@trustfix.com",     "San@1234",  10, "Inverter & UPS Setup",   "Home inverter installation and battery replacement.",                   900, 86),
        ("Girish Naik",      "gir.naik@trustfix.com",      "Gir@1234",  1,  "Socket & Switch Repair", "Fixing damaged power sockets and switches.",                            250, 82),
        ("Prasad Kulkarni",  "pra.kulkarni@trustfix.com",  "Pra@1234",  3,  "Switchboard Fitting",    "New switchboard and modular socket installation.",                      550, 88),
    ],
    "Cleaning": [
        ("Priya Devi",       "pri.devi@trustfix.com",      "Pri@1234",  5,  "Full House Deep Clean",  "End-to-end house deep cleaning including kitchen and bathrooms.",      1200, 95),
        ("Kavya Rao",        "kav.rao@trustfix.com",       "Kav@1234",  7,  "Kitchen Cleaning",       "Professional kitchen degreasing and chimney cleaning.",                 600, 92),
        ("Sunita Reddy",     "sun.reddy@trustfix.com",     "Sun@1234",  2,  "Sofa & Carpet Clean",    "Steam cleaning for sofas, carpets. Stain removal included.",            800, 90),
        ("Meena Pillai",     "mee.pillai@trustfix.com",    "Mee@1234",  9,  "Bathroom Sanitisation",  "Deep scrubbing, tile cleaning and germ sanitisation.",                  400, 88),
        ("Rekha Joshi",      "rek.joshi@trustfix.com",     "Rek@1234",  4,  "Post-Construction Clean","Dust and debris removal after renovation work.",                        1500, 86),
        ("Anitha Kumar",     "ani.kumar@trustfix.com",     "Ani@1234",  6,  "Office Cleaning",        "Daily/weekly office cleaning. Eco-friendly products.",                 1000, 91),
    ],
    "Carpentry": [
        ("Mahesh Gowda",     "mah.gowda@trustfix.com",     "Mah@1234",  8,  "Furniture Repair",       "Repair of wooden chairs, tables, beds and all furniture.",              600, 89),
        ("Satish Naidu",     "sat.naidu@trustfix.com",     "Sat@1234",  10, "Modular Kitchen Fit",    "Custom modular kitchen installation with precision woodwork.",          2000, 93),
        ("Ramesh Babu",      "ram.babu@trustfix.com",      "Ram@1234",  1,  "Door & Window Frames",   "Door frame repair and window frame fixing.",                            700, 85),
        ("Harish Shetty",    "har.shetty@trustfix.com",    "Har@1234",  5,  "Wardrobe Installation",  "Built-in and standalone wardrobe installation.",                        1500, 87),
        ("Sunil Patil",      "sun.patil@trustfix.com",     "Sunn@1234", 7,  "False Ceiling Work",     "POP and gypsum false ceiling design and installation.",                 1800, 84),
        ("Naresh Yadav",     "nar.yadav@trustfix.com",     "Nar@1234",  3,  "Wood Polishing",         "Furniture and floor wood polishing to restore original shine.",          500, 90),
    ],
    "Cooking": [
        ("Nalini Suresh",    "nal.suresh@trustfix.com",    "Nal@1234",  2,  "Daily Meal Preparation", "Nutritious home-cooked lunch and dinner in your kitchen.",             1500, 96),
        ("Shobha Krishna",   "sho.krishna@trustfix.com",   "Sho@1234",  4,  "Party Catering",         "Full-service catering for parties with custom menu.",                  5000, 94),
        ("Radha Menon",      "rad.menon@trustfix.com",     "Rad@1234",  6,  "Tiffin Service",         "Freshly prepared morning tiffin delivered to your doorstep.",           600, 91),
        ("Ambika Rao",       "amb.rao@trustfix.com",       "Amb@1234",  8,  "Special Diet Meals",     "Diabetic, keto and therapeutic meal preparation.",                     1800, 89),
        ("Girija Devi",      "gir.devi@trustfix.com",      "Girr@1234", 9,  "South Indian Cooking",   "Authentic traditional South Indian cuisine for families.",             1200, 92),
        ("Manjula Patil",    "man.patil@trustfix.com",     "Man@1234",  10, "Batch Cooking",          "Bulk meal prep for weekly planning or office events.",                 2000, 88),
    ],
}

CUSTOMERS = [
    ("Harshita Kumari", "harshita.user@trustfix.com", "User@123", 1),
    ("Pooja Nair",      "pooja.user@trustfix.com",    "User@123", 2),
    ("Rahul Mehta",     "rahul.user@trustfix.com",    "User@123", 5),
    ("Sneha Krishnan",  "sneha.user@trustfix.com",    "User@123", 8),
]

def run():
    db = mysql.connector.connect(**DB)
    cur = db.cursor(dictionary=True)

    # ── STEP 1: Clear all transactional + provider data (keep Admin) ───────────
    print("Clearing existing data...")
    for tbl in ["Payments","Complaints","Reviews","Bookings","Services","Providers"]:
        cur.execute(f"DELETE FROM {tbl}")
    cur.execute("DELETE FROM Users WHERE role IN ('Provider','Customer')")
    db.commit()
    print("  Done.\n")

    # ── STEP 2: Re-insert customers ───────────────────────────────────────────
    print("Creating customers...")
    customer_ids = []
    for name, email, pwd, area_id in CUSTOMERS:
        cur.execute(
            "INSERT INTO Users (name,email,password,role,area_id) VALUES (%s,%s,%s,'Customer',%s)",
            (name, email, pwd, area_id)
        )
        customer_ids.append(cur.lastrowid)
    db.commit()

    # ── STEP 3: Insert 30 providers ───────────────────────────────────────────
    print("Creating 30 providers (6 per category)...\n")
    all_service_ids = []
    all_provider_ids = []
    cred_lines = []

    for category, rows in PROVIDERS.items():
        print(f"  [{category}]")
        for name, email, pwd, area_id, svc_title, svc_desc, price, score in rows:
            # User
            cur.execute(
                "INSERT INTO Users (name,email,password,role,area_id) VALUES (%s,%s,%s,'Provider',%s)",
                (name, email, pwd, area_id)
            )
            user_id = cur.lastrowid
            # Provider
            cur.execute(
                "INSERT INTO Providers (user_id,primary_service,status,reliability_score) VALUES (%s,%s,'Approved',%s)",
                (user_id, category, score)
            )
            provider_id = cur.lastrowid
            # Service
            cur.execute(
                "INSERT INTO Services (provider_id,title,category,description,price,availability) VALUES (%s,%s,%s,%s,%s,'Available')",
                (provider_id, svc_title, category, svc_desc, price)
            )
            service_id = cur.lastrowid
            all_service_ids.append((service_id, price, area_id))
            all_provider_ids.append(provider_id)

            area_name = AREAS[area_id]
            cred_lines.append((category, name, email, pwd, area_name, score))
            print(f"    {name:<22} {email:<38} {pwd}")
        print()

    db.commit()

    # ── STEP 4: Sample bookings ───────────────────────────────────────────────
    import random
    from datetime import datetime, timedelta
    random.seed(42)
    base = datetime(2026, 3, 15)
    statuses = ["Completed","Completed","Completed","Confirmed","Pending"]

    booking_completed = []
    for i, cust_id in enumerate(customer_ids):
        sample = random.sample(all_service_ids, 6)
        for j, (svc_id, price, _) in enumerate(sample):
            status = statuses[(i + j) % len(statuses)]
            bdate = base + timedelta(days=random.randint(1,50), hours=random.choice([9,11,14,16]))
            cur.execute(
                "INSERT INTO Bookings (customer_id,service_id,status,booking_date) VALUES (%s,%s,%s,%s)",
                (cust_id, svc_id, status, bdate)
            )
            bid = cur.lastrowid
            if status == "Completed":
                booking_completed.append((bid, price))
    db.commit()

    # ── STEP 5: Reviews + Payments ────────────────────────────────────────────
    COMMENTS = [
        "Very professional and arrived right on time. Highly recommended!",
        "Excellent work, fixed the issue quickly and cleanly.",
        "Great service. Will book again for sure.",
        "Helpful and thorough. Explained everything step by step.",
        "Decent service, could have been a bit faster.",
        "Good quality work overall, satisfied with the result.",
    ]
    for bid, price in booking_completed:
        rating = random.choices([5,5,5,4,4,3], k=1)[0]
        cur.execute("INSERT INTO Reviews (booking_id,rating,comment) VALUES (%s,%s,%s)",
                    (bid, rating, random.choice(COMMENTS)))
        cur.execute("INSERT INTO Payments (booking_id,amount,status,payment_method) VALUES (%s,%s,'Completed',%s)",
                    (bid, price, random.choice(["UPI","Card","Cash"])))
    db.commit()

    # ── STEP 6: Recalculate reliability scores ────────────────────────────────
    for pid in all_provider_ids:
        row = cur.execute("""
            SELECT AVG(r.rating) as avg_r,
                   COUNT(CASE WHEN b.status='Completed' THEN 1 END) as done,
                   COUNT(CASE WHEN b.status IN ('Completed','Cancelled') THEN 1 END) as fin
            FROM Providers p
            LEFT JOIN Services s ON s.provider_id = p.provider_id
            LEFT JOIN Bookings b ON b.service_id = s.service_id
            LEFT JOIN Reviews r ON r.booking_id = b.booking_id
            WHERE p.provider_id = %s
        """, (pid,)) or None
        r = cur.fetchone()
        if r:
            avg_r = float(r['avg_r'] or 4.5)
            fin   = r['fin'] or 1
            done  = r['done'] or 0
            comp  = (done / fin) * 100
            score = round((avg_r/5*40) + (comp/100*40) + 20)
            score = max(60, min(99, score))
            cur.execute("UPDATE Providers SET reliability_score=%s WHERE provider_id=%s", (score, pid))
    db.commit()

    cur.close()
    db.close()

    # ── PRINT CREDENTIALS ─────────────────────────────────────────────────────
    print("\n" + "="*70)
    print("  TRUSTFIX — CREDENTIAL SHEET")
    print("="*70)

    print("\n🔑  ADMIN")
    print(f"  {'admin@trustfix.com':<42} admin123")

    print("\n👥  CUSTOMERS")
    for name, email, pwd, area_id in CUSTOMERS:
        print(f"  {name:<24} {email:<42} {pwd:<12} ({AREAS[area_id]})")

    print("\n🔧  PROVIDERS  (30 total — 6 per category)")
    cat_now = None
    for cat, name, email, pwd, area, score in cred_lines:
        if cat != cat_now:
            cat_now = cat
            print(f"\n  ── {cat} ──")
            print(f"  {'Name':<24} {'Email':<42} {'Password':<14} Area                Score")
            print(f"  {'-'*24} {'-'*42} {'-'*14} {'-'*20} {'-'*5}")
        print(f"  {name:<24} {email:<42} {pwd:<14} {area:<20} {score}")

    print("\n" + "="*70)
    print(f"  Total Providers : 30")
    print(f"  Total Customers : {len(CUSTOMERS)}")
    print(f"  Bookings        : {len(booking_completed) + len(customer_ids)*2} approx")
    print(f"  Reviews         : {len(booking_completed)}")
    print("="*70)

if __name__ == "__main__":
    run()
