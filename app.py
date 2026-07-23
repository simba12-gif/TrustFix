from flask import Flask, request, jsonify
from flask_cors import CORS
from db_config import get_db_connection
import datetime
import mysql.connector
from flask.json.provider import DefaultJSONProvider
from dotenv import load_dotenv
import os
load_dotenv()

app = Flask(__name__, static_folder='.', static_url_path='')
app.secret_key = 'trustfix_secret_key_123' # For sessions
CORS(app, supports_credentials=True) # Enable CORS with session support

class TrustFixJSONProvider(DefaultJSONProvider):
    def default(self, obj):
        if isinstance(obj, (datetime.datetime, datetime.date)):
            if isinstance(obj, datetime.datetime):
                # Ensure all backend datetimes are treated as IST (+05:30)
                return obj.strftime("%Y-%m-%dT%H:%M:%S+05:30")
            return obj.isoformat()
        return super().default(obj)

app.json = TrustFixJSONProvider(app)

@app.route("/")
def home():
    return app.send_static_file("index.html")

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({"status": "ok", "message": "TrustFix API is running"})

# --- CONFIGURATION & HELPERS ---
# Note: All date/time operations must align with Asia/Kolkata (+05:30) timezone.
# MySQL connection is configured with time_zone='+05:30' in db_config.py.
def db_query(query, params=(), fetchone=False, fetchall=False, commit=False):
    conn = get_db_connection()
    if not conn:
        return None
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(query, params)
        if commit:
            conn.commit()
            return cursor.lastrowid
        if fetchone:
            res = cursor.fetchall()
            return res[0] if res else None
        if fetchall:
            return cursor.fetchall()
    except mysql.connector.Error as err:
        print(f"Query Error: {err}")
        return None
    finally:
        cursor.close()
        conn.close()

def recalculate_provider_score(provider_id):
    """
    Dynamically recalculate and persist a provider's reliability score.
    Formula: (avg_rating/5 * 40) + (completion_rate/100 * 40) + (20 - complaints*5)
    Clamped to [60, 99].
    """
    rating_row = db_query("""
        SELECT AVG(r.rating) as avg_rating FROM Reviews r
        JOIN Bookings b ON r.booking_id = b.booking_id
        JOIN Services s ON b.service_id = s.service_id
        WHERE s.provider_id = %s
    """, (provider_id,), fetchone=True)
    avg_rating = float(rating_row['avg_rating']) if rating_row and rating_row['avg_rating'] else 4.0

    completion_row = db_query("""
        SELECT
          COUNT(*) as total,
          SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END) as completed
        FROM Bookings b
        JOIN Services s ON b.service_id = s.service_id
        WHERE s.provider_id = %s AND b.status IN ('Completed','Cancelled')
    """, (provider_id,), fetchone=True)
    total    = float(completion_row['total'] or 1) if completion_row else 1.0
    done     = float(completion_row['completed'] or 0) if completion_row else 0.0
    comp_rate = (done / total) * 100

    complaint_row = db_query("""
        SELECT COUNT(*) as cnt FROM Complaints c
        JOIN Bookings b ON c.booking_id = b.booking_id
        JOIN Services s ON b.service_id = s.service_id
        WHERE s.provider_id = %s
    """, (provider_id,), fetchone=True)
    complaints = (complaint_row['cnt'] or 0) if complaint_row else 0

    score = (avg_rating / 5 * 40) + (comp_rate / 100 * 40) + max(0, 20 - complaints * 5)
    score = max(60, min(99, round(score)))

    db_query("UPDATE Providers SET reliability_score = %s WHERE provider_id = %s",
             (score, provider_id), commit=True)
    return score

# --- ROUTES ---

@app.route('/api/init-check', methods=['GET'])
def init_check():
    conn = get_db_connection()
    if conn:
        conn.close()
        return jsonify({"status": "connected", "message": "Database connection successful!"})
    return jsonify({"status": "error", "message": "Could not connect to database."}), 500

@app.route("/api/areas")
def get_areas():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT DATABASE()")
    db = cursor.fetchone()

    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) AS cnt FROM Areas")
    count = cursor.fetchone()

    cursor.execute("SELECT * FROM Areas")
    rows = cursor.fetchall()

    return jsonify({
        "database": db,
        "tables": tables,
        "count": count,
        "rows": rows
    })

@app.route('/api/signup', methods=['POST'])
def signup():
    data = request.json

    # --- Validate required fields ---
    name         = (data.get('fullName') or '').strip()
    email        = (data.get('email') or '').strip().lower()
    password     = (data.get('password') or '')
    role         = (data.get('role') or '').strip()
    area_name    = (data.get('area') or '').strip()
    primary_service = data.get('primaryService')
    phone        = (data.get('phone') or '').strip()

    if not name:
        return jsonify({"error": "Full name is required.", "field": "fullName"}), 400
    if not email:
        return jsonify({"error": "Email address is required.", "field": "email"}), 400
    if not password or len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters.", "field": "password"}), 400
    if not role:
        return jsonify({"error": "Please select a role.", "field": "role"}), 400
    if not phone or len(phone) < 10:
        return jsonify({"error": "A valid 10-digit phone number is required.", "field": "phone"}), 400

    # --- Check for duplicate email BEFORE inserting ---
    existing = db_query("SELECT user_id FROM Users WHERE LOWER(email) = %s", (email,), fetchone=True)
    if existing:
        return jsonify({
            "error": "This email is already registered. Please login or use a different email.",
            "field": "email"
        }), 409

    # --- Resolve area ---
    area = db_query("SELECT area_id FROM Areas WHERE name = %s", (area_name,), fetchone=True)
    if not area:
        return jsonify({"error": "Invalid area selected.", "field": "area"}), 400

    area_id = area['area_id']

    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({"error": "Database connection failed."}), 500
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "INSERT INTO Users (name, email, phone, password, role, area_id) VALUES (%s, %s, %s, %s, %s, %s)",
            (name, email, phone, password, role, area_id)
        )
        user_id = cursor.lastrowid

        if role.lower() == 'provider':
            cursor.execute(
                "INSERT INTO Providers (user_id, primary_service, status) VALUES (%s, %s, %s)",
                (user_id, primary_service, 'Pending')
            )

        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"success": True, "user_id": user_id, "message": "Account created successfully! Redirecting to login..."})

    except mysql.connector.IntegrityError:
        # Safety-net: catches any race-condition duplicate inserts
        return jsonify({
            "error": "This email is already registered. Please login or use a different email.",
            "field": "email"
        }), 409
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')

    user = db_query(
        """SELECT u.*, u.name as fullName, a.name as area_name 
           FROM Users u 
           JOIN Areas a ON u.area_id = a.area_id 
           WHERE email = %s AND password = %s""",
        (email, password),
        fetchone=True
    )

    if user:
        # If provider, get extra info and check suspension
        if user['role'].lower() == 'provider':
            provider = db_query("SELECT * FROM Providers WHERE user_id = %s", (user['user_id'],), fetchone=True)
            if provider:
                # Block suspended providers from logging in
                if provider.get('status') == 'Suspended':
                    return jsonify({
                        "error": "Your account has been suspended. Please contact admin at support@trustfix.com."
                    }), 403

                user.update(provider)
                # Get services
                services = db_query("SELECT * FROM Services WHERE provider_id = %s", (provider['provider_id'],), fetchall=True)
                user['services'] = services if services else []

        # Store user in Flask session
        from flask import session
        session['user_id'] = user['user_id']
        session['role'] = user['role']
        
        return jsonify(user)
    
    return jsonify({"error": "Invalid credentials"}), 401

@app.route('/api/check-session', methods=['GET'])
def check_session():
    from flask import session
    user_id = session.get('user_id')
    if user_id:
        return get_user_profile(user_id)
    return jsonify({"logged_in": False, "error": "Not authenticated"}), 401

@app.route('/api/logout', methods=['POST'])
def api_logout():
    from flask import session
    session.clear()
    return jsonify({"success": True})

@app.route('/api/user/<int:id>', methods=['GET'])
def get_user_profile(id):
    user = db_query(
        """SELECT u.*, u.name as fullName, a.name as area_name 
           FROM Users u 
           JOIN Areas a ON u.area_id = a.area_id 
           WHERE user_id = %s""",
        (id,),
        fetchone=True
    )

    if user:
        if user['role'].lower() == 'provider':
            provider = db_query("SELECT * FROM Providers WHERE user_id = %s", (user['user_id'],), fetchone=True)
            if provider:
                if provider.get('status') == 'Suspended':
                    return jsonify({
                        "error": "Your account has been suspended. Please contact admin at support@trustfix.com.",
                        "suspended": True,
                        "logged_in": False
                    }), 403
                user.update(provider)
                services = db_query("SELECT * FROM Services WHERE provider_id = %s", (provider['provider_id'],), fetchall=True)
                user['services'] = services if services else []
        user['logged_in'] = True
        return jsonify(user)
    
    return jsonify({"error": "User not found", "logged_in": False}), 404

# --- PROVIDER / SERVICES ---

@app.route('/api/providers', methods=['GET'])
def get_providers():
    area_id = request.args.get('area_id')
    category = request.args.get('category')
    
    # Defined nearby area relationships based on ID
    NEARBY_MAP = {
        1: [2, 3, 6],   # Vijayanagar: Gokulam, Jayalakshmipuram, Lakshmipuram
        2: [1, 9],      # Gokulam: Vijayanagar, Yadavagiri
        3: [2, 9],      # Jayalakshmipuram: Gokulam, Yadavagiri
        4: [5, 10],     # Kuvempunagar: JP Nagar, Siddhartha Layout
        5: [4, 8],      # JP Nagar: Kuvempunagar, Hebbal
        6: [7, 3],      # Lakshmipuram: Nazarbad, Jayalakshmipuram
        7: [6, 8],      # Nazarbad: Lakshmipuram, Hebbal
        8: [5, 9],      # Hebbal: JP Nagar, Yadavagiri
        9: [2, 3],      # Yadavagiri: Gokulam, Jayalakshmipuram
        10: [4, 5]      # Siddhartha Layout: Kuvempunagar, JP Nagar
    }

    # 1. Base query for all approved providers in this category
    query = """
        SELECT s.*, p.reliability_score, u.name as providerName, u.email as providerEmail, a.name as area, u.area_id as provider_area_id
        FROM Services s
        JOIN Providers p ON s.provider_id = p.provider_id
        JOIN Users u ON p.user_id = u.user_id
        JOIN Areas a ON u.area_id = a.area_id
        WHERE p.status = 'Approved'
    """
    params = []
    if category and category != 'all':
        query += " AND LOWER(s.category) = LOWER(%s)"
        params.append(category)
        
    all_services = db_query(query, tuple(params), fetchall=True)
    if not all_services:
        return jsonify({"services": [], "fallback": False})

    # 2. Filtering and Categorization
    area_id_int = int(area_id) if area_id and area_id != 'all' else None
    
    local_services = []
    nearby_services = []
    other_services = []
    
    nearby_ids = NEARBY_MAP.get(area_id_int, []) if area_id_int else []
    
    for s in all_services:
        p_area_id = int(s['provider_area_id'])
        if area_id_int:
            if p_area_id == area_id_int:
                s['locationTag'] = 'Local'
                local_services.append(s)
            elif p_area_id in nearby_ids:
                s['locationTag'] = 'Nearby'
                nearby_services.append(s)
            else:
                s['locationTag'] = 'Other'
                other_services.append(s)
        else:
            s['locationTag'] = 'All'
            local_services.append(s)

    # Sort each group by reliability
    local_services.sort(key=lambda x: -x.get('reliability_score', 0))
    nearby_services.sort(key=lambda x: -x.get('reliability_score', 0))
    other_services.sort(key=lambda x: -x.get('reliability_score', 0))

    # 3. Determine Result Set
    final_services = []
    is_fallback = False
    message = ""
    
    if area_id_int:
        if local_services:
            final_services = local_services
        elif nearby_services:
            final_services = nearby_services
            is_fallback = True
            # Get current area name
            cur_area = db_query("SELECT name FROM Areas WHERE area_id = %s", (area_id_int,), fetchone=True)
            area_name = cur_area['name'] if cur_area else "your area"
            message = f"No providers available in {area_name} for this service. Showing results from nearby areas."
        else:
            final_services = other_services
            is_fallback = True
            message = "No providers found in your area or nearby. Showing results from all of Mysore."
    else:
        final_services = local_services # Actually all

    return jsonify({
        "services": final_services,
        "fallback": is_fallback,
        "message": message
    })

@app.route('/api/services', methods=['POST'])
def add_service():
    data = request.json
    provider_id = data.get('provider_id')
    title = data.get('title')
    category = data.get('category')
    price = data.get('price')
    description = data.get('description')
    duration_hours = int(data.get('duration_hours', 2))

    service_id = db_query(
        "INSERT INTO Services (provider_id, title, category, price, description, duration_hours) VALUES (%s, %s, %s, %s, %s, %s)",
        (provider_id, title, category, price, description, duration_hours),
        commit=True
    )
    return jsonify({"success": True, "service_id": service_id})

@app.route('/api/services/<int:id>', methods=['PUT'])
def edit_service(id):
    data = request.json
    title = data.get('title')
    category = data.get('category')
    price = data.get('price')
    description = data.get('description')
    duration_hours = int(data.get('duration_hours', 2))

    db_query(
        "UPDATE Services SET title = %s, category = %s, price = %s, description = %s, duration_hours = %s WHERE service_id = %s",
        (title, category, price, description, duration_hours, id),
        commit=True
    )
    return jsonify({"success": True})

@app.route('/api/services/<int:id>', methods=['DELETE'])
def delete_service(id):
    db_query("DELETE FROM Services WHERE service_id = %s", (id,), commit=True)
    return jsonify({"success": True})

# --- BOOKINGS ---

@app.route('/api/bookings', methods=['POST'])
def add_booking():
    data = request.json
    customer_id = data.get('customer_id')
    service_id = data.get('service_id')
    booking_date_str = data.get('date') # Format: 'YYYY-MM-DD HH:MM'
    
    # 1. Get service duration and provider_id
    svc = db_query("SELECT provider_id, category, duration_hours FROM Services WHERE service_id = %s", (service_id,), fetchone=True)
    if not svc:
        return jsonify({"error": "Service not found"}), 404
    provider_id = svc['provider_id']
    category = svc['category']
    duration_hours = svc['duration_hours']

    # Standardize format: ensure seconds are removed if present
    if len(booking_date_str) > 16:
        booking_date_str = booking_date_str[:16]
    bdt = datetime.datetime.strptime(booking_date_str, "%Y-%m-%d %H:%M")
    end_dt = bdt + datetime.timedelta(hours=duration_hours)

    # 2. Check for conflict
    conflict_query = """
        SELECT b.* FROM Bookings b 
        JOIN Services s ON b.service_id = s.service_id
        WHERE s.provider_id = %s
        AND b.status != 'Cancelled'
        AND b.booking_start_time < %s AND b.booking_end_time > %s
    """
    conflict = db_query(conflict_query, (provider_id, end_dt, bdt), fetchone=True)
    
    if conflict:
        start_str = conflict['booking_start_time'].strftime('%I:%M %p').lstrip('0')
        end_str = conflict['booking_end_time'].strftime('%I:%M %p').lstrip('0')
        msg = f"Provider is busy from {start_str} - {end_str}."
        # 3. Get alternatives: Other providers in same category
        alt_query = """
            SELECT s.*, u.name as providerName, a.name as area
            FROM Services s
            JOIN Providers p ON s.provider_id = p.provider_id
            JOIN Users u ON p.user_id = u.user_id
            JOIN Areas a ON u.area_id = a.area_id
            WHERE s.category = %s
            AND s.service_id != %s AND p.status = 'Approved'
            LIMIT 3
        """
        alternatives = db_query(alt_query, (category, service_id), fetchall=True)
        
        # Convert decimal prices to float for JSON compatibility
        for alt in (alternatives or []):
            if 'price' in alt:
                alt['price'] = float(alt['price'])
        
        # 4. Suggest real free slots for same provider
        date_only = bdt.strftime("%Y-%m-%d")
        now_hhmm = datetime.datetime.now().strftime("%H:%M") if date_only == datetime.date.today().isoformat() else "00:00"

        suggestions = []
        for s in WORK_SLOTS:
            if s > now_hhmm:
                if is_provider_free(provider_id, date_only, s, duration_hours):
                    suggestions.append(_fmt_slot(s))
            if len(suggestions) >= 4:
                break

        return jsonify({
            "error": "Busy",
            "message": msg,
            "alternatives": alternatives,
            "suggestions": suggestions
        }), 409

    # 5. No conflict, create booking
    query = "INSERT INTO Bookings (customer_id, service_id, booking_date, booking_start_time, booking_end_time, status) VALUES (%s, %s, %s, %s, %s, 'Pending')"
    result = db_query(query, (customer_id, service_id, booking_date_str, bdt, end_dt), commit=True)
    if result:
        return jsonify({"message": "Booking created successfully", "booking_id": result})
    return jsonify({"error": "Failed to create booking"}), 500

@app.route('/api/bookings/customer/<int:id>', methods=['GET'])
def get_customer_bookings(id):
    bookings = db_query(
        """SELECT b.*, s.title as service, u.name as providerName, s.price, s.duration_hours, a.name as area,
                  CASE WHEN b.status IN ('Accepted','Confirmed','Completed') THEN u.phone ELSE NULL END as providerPhone,
                  p.status as payment_status, p.amount as payment_amount, p.payment_method, p.created_at as payment_time
           FROM Bookings b
           JOIN Services s ON b.service_id = s.service_id
           JOIN Providers pr ON s.provider_id = pr.provider_id
           JOIN Users u ON pr.user_id = u.user_id
           JOIN Areas a ON u.area_id = a.area_id
           LEFT JOIN Payments p ON b.booking_id = p.booking_id
           WHERE b.customer_id = %s""",
        (id,),
        fetchall=True
    )
    return jsonify(bookings if bookings else [])

@app.route('/api/bookings/provider/<int:id>', methods=['GET'])
def get_provider_bookings(id):
    bookings = db_query(
        """SELECT b.*, s.title as service, u.name as customerName, u.email as customerEmail,
                  CASE WHEN b.status IN ('Accepted','Confirmed','Completed') THEN u.phone ELSE NULL END as customerPhone,
                  s.price, s.duration_hours, p.status as payment_status, p.amount as payment_amount, p.payment_method, p.created_at as payment_time
           FROM Bookings b
           JOIN Services s ON b.service_id = s.service_id
           JOIN Users u ON b.customer_id = u.user_id
           LEFT JOIN Payments p ON b.booking_id = p.booking_id
           WHERE s.provider_id = %s""",
        (id,),
        fetchall=True
    )
    return jsonify(bookings if bookings else [])

@app.route('/api/bookings/<int:id>/status', methods=['PUT'])
def update_booking_status(id):
    status = request.json.get('status')
    db_query("UPDATE Bookings SET status = %s WHERE booking_id = %s", (status, id), commit=True)

    # ── Real-time score update when booking is completed/cancelled ──
    if status in ('Completed', 'Cancelled', 'Rejected'):
        provider = db_query("""
            SELECT s.provider_id FROM Services s
            JOIN Bookings b ON b.service_id = s.service_id
            WHERE b.booking_id = %s
        """, (id,), fetchone=True)
        if provider:
            recalculate_provider_score(provider['provider_id'])

    return jsonify({"success": True, "status": status})

@app.route('/api/services/<int:id>/reviews', methods=['GET'])
def get_service_reviews(id):
    reviews = db_query("""
        SELECT r.*, u.name as customerName, s.title as serviceTitle
        FROM Reviews r
        JOIN Bookings b ON r.booking_id = b.booking_id
        JOIN Services s ON b.service_id = s.service_id
        JOIN Users u ON b.customer_id = u.user_id
        WHERE s.service_id = %s
        ORDER BY r.created_at DESC
    """, (id,), fetchall=True)
    return jsonify(reviews if reviews else [])

@app.route('/api/providers/<int:id>/reviews', methods=['GET'])
def get_provider_reviews(id):
    # Stats
    stats = db_query("""
        SELECT COUNT(*) as total_reviews, AVG(rating) as avg_rating
        FROM Reviews r
        JOIN Bookings b ON r.booking_id = b.booking_id
        JOIN Services s ON b.service_id = s.service_id
        WHERE s.provider_id = %s
    """, (id,), fetchone=True)
    
    # List
    reviews = db_query("""
        SELECT r.*, u.name as customerName, s.title as serviceTitle
        FROM Reviews r
        JOIN Bookings b ON r.booking_id = b.booking_id
        JOIN Services s ON b.service_id = s.service_id
        JOIN Users u ON b.customer_id = u.user_id
        WHERE s.provider_id = %s
        ORDER BY r.created_at DESC
    """, (id,), fetchall=True)
    
    return jsonify({
        "stats": {
            "total_reviews": stats['total_reviews'] if stats and stats['total_reviews'] else 0,
            "avg_rating": round(float(stats['avg_rating']), 1) if stats and stats['avg_rating'] else 0
        },
        "reviews": reviews if reviews else []
    })

@app.route('/api/providers/<int:id>/performance', methods=['GET'])
def get_provider_performance(id):
    # 1. Total Stats
    bookings = db_query("SELECT status, created_at FROM Bookings b JOIN Services s ON b.service_id = s.service_id WHERE s.provider_id = %s", (id,), fetchall=True)
    complaints = db_query("SELECT COUNT(*) as count FROM Complaints c JOIN Bookings b ON c.booking_id = b.booking_id JOIN Services s ON b.service_id = s.service_id WHERE s.provider_id = %s", (id,), fetchone=True)['count']
    reviews = db_query("SELECT rating, created_at FROM Reviews r JOIN Bookings b ON r.booking_id = b.booking_id JOIN Services s ON b.service_id = s.service_id WHERE s.provider_id = %s", (id,), fetchall=True)
    
    # Reliability score from provider table
    reliability = db_query("SELECT reliability_score FROM Providers WHERE provider_id = %s", (id,), fetchone=True)['reliability_score']
    
    # Jobs this month
    now = datetime.datetime.now()
    jobs_this_month = len([b for b in bookings if b['created_at'].month == now.month and b['created_at'].year == now.year])
    
    # Completion Rate
    finished = [b for b in bookings if b['status'] in ('Completed', 'Cancelled')]
    completed = [b for b in bookings if b['status'] == 'Completed']
    completion_rate = (len(completed) / len(finished) * 100) if finished else 100
    
    # Monthly Trend (Last 4 months)
    trend = []
    for i in range(4):
        month_date = now - datetime.timedelta(days=i*30)
        month_name = month_date.strftime("%b %Y")
        month_reviews = [r for r in reviews if r['created_at'].month == month_date.month and r['created_at'].year == month_date.year]
        avg = round(sum(r['rating'] for r in month_reviews) / len(month_reviews), 1) if month_reviews else 0
        trend.append({"month": month_name, "rating": avg})
        
    # Score Breakdown (Mock calculation based on real data)
    avg_rating = sum(r['rating'] for r in reviews) / len(reviews) if reviews else 0
    rating_comp = round((avg_rating / 5) * 40)
    completion_comp = round((completion_rate / 100) * 30)
    complaint_comp = max(0, 30 - (complaints * 5))
    
    return jsonify({
        "reliability": reliability,
        "jobs_month": jobs_this_month,
        "complaints": complaints,
        "completion_rate": round(completion_rate, 1),
        "trend": trend,
        "breakdown": {
            "rating": rating_comp,
            "completion": completion_comp,
            "complaint": complaint_comp
        }
    })

# --- REVIEWS & COMPLAINTS ---

@app.route('/api/reviews', methods=['POST'])
def add_review():
    from flask import session
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.json
    booking_id = data.get('booking_id')
    rating = data.get('rating')
    comment = data.get('comment')

    # 1. Validate booking (must exist, be completed, and belong to this customer)
    booking = db_query("""
        SELECT b.*, s.provider_id 
        FROM Bookings b
        JOIN Services s ON b.service_id = s.service_id
        WHERE b.booking_id = %s
    """, (booking_id,), fetchone=True)

    if not booking:
        return jsonify({"error": "Booking not found"}), 404
    
    if booking['customer_id'] != user_id:
        return jsonify({"error": "You can only review your own bookings"}), 403

    if booking['status'] != 'Completed':
        return jsonify({"error": "Only completed bookings can be reviewed"}), 400

    # 2. Prevent duplicate reviews
    existing = db_query("SELECT review_id FROM Reviews WHERE booking_id = %s", (booking_id,), fetchone=True)
    if existing:
        return jsonify({"error": "You have already reviewed this booking"}), 400
    
    # 3. Insert review
    db_query(
        "INSERT INTO Reviews (booking_id, rating, comment) VALUES (%s, %s, %s)",
        (booking_id, rating, comment),
        commit=True
    )

    # 4. Real-time score update
    new_score = recalculate_provider_score(booking['provider_id'])
    
    return jsonify({
        "success": True, 
        "message": "Review submitted successfully",
        "updated_score": new_score
    })

@app.route('/api/complaints', methods=['POST'])
def add_complaint():
    data = request.json
    booking_id = data.get('booking_id')
    description = data.get('description')
    
    db_query(
        "INSERT INTO Complaints (booking_id, description, status) VALUES (%s, %s, 'Open')",
        (booking_id, description),
        commit=True
    )
    return jsonify({"success": True})

@app.route('/api/complaints/customer/<int:id>', methods=['GET'])
def get_customer_complaints(id):
    complaints = db_query("""
        SELECT c.*, s.title as service, pu.name as providerName, b.booking_date
        FROM Complaints c
        JOIN Bookings b ON c.booking_id = b.booking_id
        JOIN Services s ON b.service_id = s.service_id
        JOIN Providers p ON s.provider_id = p.provider_id
        JOIN Users pu ON p.user_id = pu.user_id
        WHERE b.customer_id = %s
        ORDER BY c.created_at DESC
    """, (id,), fetchall=True)
    return jsonify(complaints if complaints else [])

@app.route('/api/reviews/customer/<int:id>', methods=['GET'])
def get_customer_reviews(id):
    reviews = db_query("""
        SELECT r.*, s.title as service, pu.name as providerName, b.booking_date
        FROM Reviews r
        JOIN Bookings b ON r.booking_id = b.booking_id
        JOIN Services s ON b.service_id = s.service_id
        JOIN Providers p ON s.provider_id = p.provider_id
        JOIN Users pu ON p.user_id = pu.user_id
        WHERE b.customer_id = %s
        ORDER BY r.created_at DESC
    """, (id,), fetchall=True)
    return jsonify(reviews if reviews else [])

@app.route('/api/user/update-area', methods=['PUT'])
def update_user_area():
    data = request.json
    user_id = data.get('user_id')
    area_id = data.get('area_id')
    
    db_query("UPDATE Users SET area_id = %s WHERE user_id = %s", (area_id, user_id), commit=True)
    return jsonify({"success": True})

# --- ADMIN ENDPOINTS ---

@app.route('/api/admin/stats', methods=['GET'])
def get_admin_stats():
    user_count = db_query("SELECT COUNT(*) as count FROM Users WHERE role='Customer'", fetchone=True)['count']
    provider_count = db_query("SELECT COUNT(*) as count FROM Providers WHERE status='Approved'", fetchone=True)['count']
    booking_count = db_query("SELECT COUNT(*) as count FROM Bookings", fetchone=True)['count']
    complaint_count = db_query("SELECT COUNT(*) as count FROM Complaints WHERE status = 'Open'", fetchone=True)['count']
    pending_verifications = db_query("SELECT COUNT(*) as count FROM Providers WHERE status = 'Pending'", fetchone=True)['count']
    # Flagged reviews = rating 1 or 2
    flagged_reviews = db_query("SELECT COUNT(*) as count FROM Reviews WHERE rating <= 2", fetchone=True)['count']
    
    # Completion Rate
    total_finished = db_query("SELECT COUNT(*) as count FROM Bookings WHERE status IN ('Completed', 'Cancelled')", fetchone=True)['count']
    completed = db_query("SELECT COUNT(*) as count FROM Bookings WHERE status = 'Completed'", fetchone=True)['count']
    completion_rate = (completed / total_finished * 100) if total_finished > 0 else 100

    return jsonify({
        "total_users": user_count,
        "active_providers": provider_count,
        "total_bookings": booking_count,
        "open_complaints": complaint_count,
        "pending_verifications": pending_verifications,
        "flagged_reviews": flagged_reviews,
        "completion_rate": round(completion_rate, 1)
    })

@app.route('/api/admin/activity', methods=['GET'])
def get_admin_activity():
    # Get 10 most recent actions
    # 1. New Users
    users = db_query("SELECT name as title, 'user' as type, created_at FROM Users WHERE role='Customer' ORDER BY created_at DESC LIMIT 5", fetchall=True)
    # 2. New Complaints
    complaints = db_query("SELECT 'New complaint filed' as title, 'warning' as type, created_at FROM Complaints ORDER BY created_at DESC LIMIT 5", fetchall=True)
    # 3. New Reviews
    reviews = db_query("SELECT 'New review submitted' as title, 'star' as type, created_at FROM Reviews ORDER BY created_at DESC LIMIT 5", fetchall=True)
    # 4. Bookings (Filtered by status to show relevant activity)
    bookings = db_query("""
        SELECT 
            CASE 
                WHEN status = 'Cancelled' THEN 'Booking cancelled'
                WHEN status = 'Completed' THEN 'Booking completed'
                ELSE 'New booking created'
            END as title,
            CASE 
                WHEN status = 'Cancelled' THEN 'cancel'
                WHEN status = 'Completed' THEN 'check_circle'
                ELSE 'event'
            END as type,
            created_at 
        FROM Bookings 
        ORDER BY created_at DESC LIMIT 10
    """, fetchall=True)
    
    combined = []
    for item in users: combined.append({**item, "icon": "person_add"})
    for item in complaints: combined.append({**item, "icon": "warning"})
    for item in reviews: combined.append({**item, "icon": "rate_review"})
    for item in bookings: combined.append({**item, "icon": item['type']})
    
    # Sort by created_at DESC
    combined.sort(key=lambda x: str(x['created_at']), reverse=True)
    return jsonify(combined[:10])

@app.route('/api/admin/users', methods=['GET'])
def get_all_users():
    users = db_query("""
        SELECT u.*, a.name as area_name, 
               (SELECT COUNT(*) FROM Bookings WHERE customer_id = u.user_id) as booking_count
        FROM Users u
        JOIN Areas a ON u.area_id = a.area_id
        WHERE u.role = 'Customer'
        ORDER BY u.created_at DESC
    """, fetchall=True)
    return jsonify(users)

@app.route('/api/admin/providers', methods=['GET'])
def get_all_admin_providers():
    providers = db_query("""
        SELECT p.*, u.name as providerName, u.email as providerEmail, a.name as area
        FROM Providers p
        JOIN Users u ON p.user_id = u.user_id
        JOIN Areas a ON u.area_id = a.area_id
        ORDER BY u.created_at DESC
    """, fetchall=True)
    return jsonify(providers)

@app.route('/api/admin/providers/<int:id>/status', methods=['PUT'])
def update_provider_status(id):
    status = request.json.get('status')
    db_query("UPDATE Providers SET status = %s WHERE provider_id = %s", (status, id), commit=True)
    return jsonify({"success": True})

@app.route('/api/payments', methods=['POST'])
def process_payment():
    data = request.json
    booking_id = data.get('booking_id')
    amount = data.get('amount')
    method = data.get('method') # UPI, Card, Cash
    
    # 1. Fetch booking details to validate rules
    booking = db_query("SELECT * FROM Bookings WHERE booking_id = %s", (booking_id,), fetchone=True)
    if not booking:
        return jsonify({"error": "Payment unavailable."}), 400
        
    if booking['status'] in ('Confirmed', 'Completed'):
        return jsonify({"error": "This booking has already been paid."}), 400
        
    if booking['status'] != 'Accepted':
        return jsonify({"error": "Payment unavailable."}), 400
        
    # 2. Determine payment status based on method
    # UPI & Card are immediate -> Completed. Cash after service -> Pending.
    pay_status = 'Completed' if method in ('UPI', 'Card') else 'Pending'
    
    payment_id = db_query(
        "INSERT INTO Payments (booking_id, amount, status, payment_method) VALUES (%s, %s, %s, %s)",
        (booking_id, amount, pay_status, method),
        commit=True
    )
    
    # 3. Update booking status to Confirmed
    db_query("UPDATE Bookings SET status = 'Confirmed' WHERE booking_id = %s", (booking_id,), commit=True)
    
    return jsonify({"success": True, "payment_id": payment_id, "status": pay_status})

@app.route('/api/payments/<int:booking_id>', methods=['GET'])
def get_payment_by_booking(booking_id):
    payment = db_query("SELECT * FROM Payments WHERE booking_id = %s", (booking_id,), fetchone=True)
    if payment:
        # Convert decimal to float
        if 'amount' in payment:
            payment['amount'] = float(payment['amount'])
        return jsonify(payment)
    return jsonify({"error": "No payment found for this booking"}), 404

@app.route('/api/admin/payments/summary', methods=['GET'])
def get_admin_payments_summary():
    total_tx = db_query("SELECT COUNT(*) as count FROM Payments", fetchone=True)['count']
    success_tx = db_query("SELECT COUNT(*) as count FROM Payments WHERE status = 'Completed'", fetchone=True)['count']
    pending_tx = db_query("SELECT COUNT(*) as count FROM Payments WHERE status = 'Pending'", fetchone=True)['count']
    failed_tx = db_query("SELECT COUNT(*) as count FROM Payments WHERE status = 'Failed'", fetchone=True)['count']
    
    revenue_row = db_query("SELECT SUM(amount) as total FROM Payments WHERE status = 'Completed'", fetchone=True)
    revenue_sum = float(revenue_row['total']) if revenue_row and revenue_row['total'] is not None else 0.0

    transactions = db_query("""
        SELECT p.payment_id, p.booking_id, p.amount, p.status, p.payment_method, p.created_at as transaction_time,
               s.title as serviceName, cu.name as customerName, pu.name as providerName, b.booking_date
        FROM Payments p
        JOIN Bookings b ON p.booking_id = b.booking_id
        JOIN Services s ON b.service_id = s.service_id
        JOIN Providers pr ON s.provider_id = pr.provider_id
        JOIN Users pu ON pr.user_id = pu.user_id
        JOIN Users cu ON b.customer_id = cu.user_id
        ORDER BY p.created_at DESC
    """, fetchall=True)

    # Convert decimal fields to float for JSON compatibility
    for tx in (transactions or []):
        if 'amount' in tx:
            tx['amount'] = float(tx['amount'])

    return jsonify({
        "total_transactions": total_tx,
        "successful_payments": success_tx,
        "pending_payments": pending_tx,
        "failed_payments": failed_tx,
        "revenue_summary": revenue_sum,
        "transactions": transactions if transactions else []
    })

@app.route('/api/provider-status/<int:provider_id>', methods=['GET'])
def get_provider_status_check(provider_id):
    """Lightweight endpoint for the provider dashboard to check live suspension status."""
    row = db_query("SELECT status FROM Providers WHERE provider_id = %s", (provider_id,), fetchone=True)
    if row:
        return jsonify({"provider_id": provider_id, "status": row['status']})
    return jsonify({"error": "Provider not found"}), 404


@app.route('/api/admin/bookings', methods=['GET'])
def get_all_bookings():
    bookings = db_query("""
        SELECT b.*, s.title as service, u.name as customerName, pu.name as providerName, s.price,
               (SELECT description FROM Complaints WHERE booking_id = b.booking_id LIMIT 1) as complaint,
               (SELECT rating FROM Reviews WHERE booking_id = b.booking_id LIMIT 1) as rating,
               (SELECT comment FROM Reviews WHERE booking_id = b.booking_id LIMIT 1) as review_comment
        FROM Bookings b
        JOIN Services s ON b.service_id = s.service_id
        JOIN Users u ON b.customer_id = u.user_id
        JOIN Providers p ON s.provider_id = p.provider_id
        JOIN Users pu ON p.user_id = pu.user_id
        ORDER BY b.booking_date DESC
    """, fetchall=True)
    return jsonify(bookings)

@app.route('/api/admin/reviews', methods=['GET'])
def get_all_admin_reviews():
    reviews = db_query("""
        SELECT r.*, u.name as customerName, pu.name as providerName, s.title as serviceTitle
        FROM Reviews r
        JOIN Bookings b ON r.booking_id = b.booking_id
        JOIN Users u ON b.customer_id = u.user_id
        JOIN Services s ON b.service_id = s.service_id
        JOIN Providers p ON s.provider_id = p.provider_id
        JOIN Users pu ON p.user_id = pu.user_id
        ORDER BY r.created_at DESC
    """, fetchall=True)
    return jsonify(reviews if reviews else [])

@app.route('/api/admin/complaints', methods=['GET'])
def get_all_admin_complaints():
    complaints = db_query("""
        SELECT c.*, u.name as customerName, pu.name as providerName, s.title as serviceTitle, b.booking_date
        FROM Complaints c
        JOIN Bookings b ON c.booking_id = b.booking_id
        JOIN Users u ON b.customer_id = u.user_id
        JOIN Services s ON b.service_id = s.service_id
        JOIN Providers p ON s.provider_id = p.provider_id
        JOIN Users pu ON p.user_id = pu.user_id
        ORDER BY c.created_at DESC
    """, fetchall=True)
    return jsonify(complaints if complaints else [])

@app.route('/api/admin/complaints/<int:id>/status', methods=['PUT'])
def update_complaint_status(id):
    status = request.json.get('status')
    db_query("UPDATE Complaints SET status = %s WHERE complaint_id = %s", (status, id), commit=True)
    return jsonify({"success": True})

# ─────────────────────────────────────────────────────────────────────────────
# SMART AVAILABILITY SYSTEM
# ─────────────────────────────────────────────────────────────────────────────

# Working hours: 08:00 – 19:00 in 1-hour steps
WORK_SLOTS = [f"{h:02d}:00" for h in range(8, 22)]

NEARBY_AREAS = {
    1:  [2, 3, 6],   # Vijayanagar  → Gokulam, Jayalakshmipuram, Lakshmipuram
    2:  [1, 9, 3],   # Gokulam      → Vijayanagar, Yadavagiri, Jayalakshmipuram
    3:  [2, 9, 6],   # Jayalakshmipuram
    4:  [5, 10, 7],  # Kuvempunagar
    5:  [4, 10, 8],  # JP Nagar
    6:  [3, 7, 1],   # Lakshmipuram
    7:  [6, 4, 8],   # Nazarbad
    8:  [5, 7, 9],   # Hebbal
    9:  [2, 3, 8],   # Yadavagiri
    10: [4, 5, 7],   # Siddhartha Layout
}

def is_provider_free(provider_id, date_str, time_str, duration_hours):
    """Check if the provider is free for the entire duration starting at time_str on date_str."""
    try:
        start_dt = datetime.datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
    except ValueError:
        try:
            start_dt = datetime.datetime.strptime(f"{date_str} {time_str[:5]}", "%Y-%m-%d %H:%M")
        except ValueError:
            return False
            
    end_dt = start_dt + datetime.timedelta(hours=int(duration_hours))
    
    # Check if end_dt goes beyond 22:00
    work_end_dt = datetime.datetime.strptime(f"{date_str} 22:00", "%Y-%m-%d %H:%M")
    if end_dt > work_end_dt:
        return False
        
    # Check for overlapping bookings
    conflict = db_query(
        "SELECT b.booking_id FROM Bookings b "
        "JOIN Services s ON b.service_id = s.service_id "
        "WHERE s.provider_id = %s AND b.status != 'Cancelled' "
        "AND b.booking_start_time < %s AND b.booking_end_time > %s",
        (provider_id, end_dt, start_dt),
        fetchone=True
    )
    return conflict is None

def get_booked_slots(provider_id, date_str):
    """Return list of 'HH:MM' strings that are blocked by bookings on this date."""
    bookings = db_query(
        "SELECT b.booking_start_time, b.booking_end_time FROM Bookings b "
        "JOIN Services s ON b.service_id = s.service_id "
        "WHERE s.provider_id = %s AND (DATE(b.booking_start_time) = %s OR DATE(b.booking_end_time) = %s) AND b.status != 'Cancelled'",
        (provider_id, date_str, date_str),
        fetchall=True
    )
    
    blocked = set()
    for b in (bookings or []):
        start_dt = b['booking_start_time']
        end_dt = b['booking_end_time']
        if not start_dt or not end_dt:
            continue
        
        # Check each work slot to see if it falls within the booking interval [start, end)
        for slot in WORK_SLOTS:
            slot_dt = datetime.datetime.strptime(f"{date_str} {slot}", "%Y-%m-%d %H:%M")
            if start_dt <= slot_dt < end_dt:
                blocked.add(slot)
                
    return sorted(list(blocked))

def get_provider_status(provider_id):
    """Return 'Available', 'Busy', or 'Partially Available' based on today's bookings, or busy status with end time."""
    import pytz
    ist = pytz.timezone('Asia/Kolkata')
    now = datetime.datetime.now(ist).replace(tzinfo=None)  # convert to naive matching database timezone
    
    ongoing = db_query(
        "SELECT b.booking_end_time FROM Bookings b "
        "JOIN Services s ON b.service_id = s.service_id "
        "WHERE s.provider_id = %s AND b.status = 'Confirmed' "
        "AND b.booking_start_time <= %s AND b.booking_end_time > %s",
        (provider_id, now, now),
        fetchone=True
    )
    if ongoing:
        end_time = ongoing['booking_end_time']
        end_str = end_time.strftime('%I:%M %p').lstrip('0')
        return f"Busy until {end_str}"
        
    today = datetime.date.today().isoformat()
    booked = get_booked_slots(provider_id, today)
    if len(booked) == 0:
        return "Available"
    elif len(booked) >= len(WORK_SLOTS):
        return "Busy"
    else:
        return "Partially Available"

def get_next_available_slot(provider_id, date_str):
    """Return the next free HH:MM slot on a given date, or None if fully booked."""
    booked = get_booked_slots(provider_id, date_str)
    for slot in WORK_SLOTS:
        if slot not in booked:
            return slot
    return None


# ── GET provider availability for a specific date ────────────────────────────
@app.route('/api/provider/<int:provider_id>/availability', methods=['GET'])
def get_provider_availability(provider_id):
    date_str = request.args.get('date')
    if not date_str:
        date_str = datetime.date.today().isoformat()

    booked = get_booked_slots(provider_id, date_str)
    slots = []
    for slot in WORK_SLOTS:
        slots.append({
            "time": slot,
            "status": "Booked" if slot in booked else "Available",
            "label": _fmt_slot(slot)
        })

    next_free = next((s["label"] for s in slots if s["status"] == "Available"), None)
    return jsonify({
        "provider_id": provider_id,
        "date": date_str,
        "slots": slots,
        "next_available": next_free,
        "status": get_provider_status(provider_id)
    })


# ── GET status for all providers (for card badges) ───────────────────────────
@app.route('/api/providers/status', methods=['GET'])
def get_all_provider_status():
    providers = db_query("SELECT provider_id FROM Providers WHERE status='Approved'", fetchall=True)
    result = {}
    for p in (providers or []):
        pid = p['provider_id']
        result[pid] = get_provider_status(pid)
    return jsonify(result)


# ── SMART BOOKING – replaces basic /api/bookings ─────────────────────────────
@app.route('/api/smart-book', methods=['POST'])
def smart_book():
    data        = request.json
    customer_id = data.get('customer_id')
    service_id  = data.get('service_id')
    date_str    = data.get('date')       # 'YYYY-MM-DD'
    time_str    = data.get('time')       # 'HH:MM'
    booking_dt  = f"{date_str} {time_str}"

    # ── 1. Validate not in the past ──────────────────────────────
    try:
        bdt = datetime.datetime.strptime(booking_dt, "%Y-%m-%d %H:%M")
        if bdt < datetime.datetime.now():
            return jsonify({"error": "Cannot book in the past."}), 400
    except ValueError:
        return jsonify({"error": "Invalid date/time format."}), 400

    # ── 2. Get provider_id and duration from service ──────────────────────────
    svc = db_query("SELECT * FROM Services WHERE service_id=%s", (service_id,), fetchone=True)
    if not svc:
        return jsonify({"error": "Service not found."}), 404
    provider_id = svc['provider_id']
    category    = svc['category']
    duration_hours = svc['duration_hours']
    booking_end = bdt + datetime.timedelta(hours=duration_hours)

    # ── 3. Check conflict ────────────────────────────────────────
    conflict_query = """
        SELECT b.booking_start_time, b.booking_end_time FROM Bookings b 
        JOIN Services s ON b.service_id = s.service_id
        WHERE s.provider_id = %s AND b.status != 'Cancelled'
        AND b.booking_start_time < %s AND b.booking_end_time > %s
    """
    conflict = db_query(conflict_query, (provider_id, booking_end, bdt), fetchone=True)
    if conflict:
        start_str = conflict['booking_start_time'].strftime('%I:%M %p').lstrip('0')
        end_str = conflict['booking_end_time'].strftime('%I:%M %p').lstrip('0')
        msg = f"Provider is busy from {start_str} - {end_str}."

        # ── 3a. Suggest alternate slots (same provider, same day) ──
        # Build list of booked+conflict times to exclude
        now_time = datetime.datetime.now().strftime("%H:%M") if date_str == datetime.date.today().isoformat() else "00:00"

        alt_slots = []
        for s in WORK_SLOTS:
            if s > now_time and s != time_str:
                if is_provider_free(provider_id, date_str, s, duration_hours):
                    alt_slots.append(_fmt_slot(s))

        # ── 3b. Also look for same-day slots on next 2 days ───────
        next_day_slots = []
        for delta in [1, 2]:
            nxt = (datetime.datetime.strptime(date_str, "%Y-%m-%d") +
                   datetime.timedelta(days=delta)).strftime("%Y-%m-%d")
            free = []
            for s in WORK_SLOTS:
                if is_provider_free(provider_id, nxt, s, duration_hours):
                    free.append(_fmt_slot(s))
            if free:
                next_day_slots.append({
                    "date": nxt,
                    "label": datetime.datetime.strptime(nxt, "%Y-%m-%d").strftime("%a, %d %b"),
                    "slots": free[:3]
                })

        # ── 3c. Find alternative providers (same cat, same area, free at that time) ──
        provider_area = db_query(
            "SELECT u.area_id FROM Users u JOIN Providers p ON p.user_id=u.user_id WHERE p.provider_id=%s",
            (provider_id,), fetchone=True
        )
        area_id = provider_area['area_id'] if provider_area else None

        alt_providers = _find_alt_providers(category, area_id, date_str, time_str, exclude_pid=provider_id)

        # ── 3d. If no alt providers in area, check nearby areas ──
        nearby_providers = []
        if not alt_providers and area_id and area_id in NEARBY_AREAS:
            for nearby_id in NEARBY_AREAS[area_id]:
                np = _find_alt_providers(category, nearby_id, date_str, time_str, exclude_pid=provider_id)
                nearby_providers.extend(np[:2])
                if len(nearby_providers) >= 4:
                    break

        return jsonify({
            "conflict": True,
            "message": msg,
            "alt_slots": alt_slots[:4],
            "next_day_slots": next_day_slots,
            "alt_providers": alt_providers,
            "nearby_providers": nearby_providers
        }), 409

    # ── 4. No conflict – create booking ──────────────────────────
    booking_id = db_query(
        "INSERT INTO Bookings (customer_id,service_id,booking_date,booking_start_time,booking_end_time,status) VALUES (%s,%s,%s,%s,%s,'Pending')",
        (customer_id, service_id, booking_dt, bdt, booking_end), commit=True
    )
    return jsonify({"success": True, "booking_id": booking_id,
                    "message": "Booking created successfully!"})


# ── NEARBY AREAS endpoint ─────────────────────────────────────────────────────
@app.route('/api/areas/nearby/<int:area_id>', methods=['GET'])
def get_nearby_areas(area_id):
    rows = db_query(
        "SELECT a.area_id, a.name FROM AreaConnections ac "
        "JOIN Areas a ON a.area_id=ac.nearby_area_id WHERE ac.area_id=%s",
        (area_id,), fetchall=True
    )
    return jsonify(rows if rows else [])


# ── HELPERS ───────────────────────────────────────────────────────────────────
def _fmt_slot(t):
    """Convert '14:00' -> '2:00 PM'  (cross-platform, no %-I)"""
    dt = datetime.datetime.strptime(t, "%H:%M")
    return dt.strftime("%I:%M %p").lstrip("0")

def _find_alt_providers(category, area_id, date_str, time_str, exclude_pid):
    """Find approved providers in the same category/area free at date+time."""
    rows = db_query("""
        SELECT p.provider_id, p.reliability_score, u.name as providerName,
               a.name as area, s.service_id, s.title, s.price, s.duration_hours
        FROM Providers p
        JOIN Users u ON u.user_id=p.user_id
        JOIN Areas a ON a.area_id=u.area_id
        JOIN Services s ON s.provider_id=p.provider_id
        WHERE p.status='Approved'
          AND LOWER(s.category)=LOWER(%s)
          AND u.area_id=%s
          AND p.provider_id != %s
    """, (category, area_id, exclude_pid), fetchall=True)

    free = []
    for r in (rows or []):
        if is_provider_free(r['provider_id'], date_str, time_str, r['duration_hours']):
            free.append({
                "provider_id":      r['provider_id'],
                "providerName":     r['providerName'],
                "area":             r['area'],
                "reliability_score": r['reliability_score'],
                "service_id":       r['service_id'],
                "title":            r['title'],
                "price":            float(r['price']),
                "duration_hours":   r['duration_hours']
            })
    return free


if __name__ == '__main__':
    app.run(debug=True, port=5000)
