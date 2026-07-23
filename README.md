# TrustFix

**TrustFix** is a full-stack local service marketplace that connects customers with verified service providers across Mysore. Built using **Flask**, **MySQL**, **HTML/CSS/JavaScript**, the platform provides a seamless experience for booking local services while offering powerful management tools for providers and administrators.

🌐 **Live Demo:** https://trustfix-tiut.onrender.com

---

## ✨ Features

### 👤 Customer
- User registration and secure login
- Browse verified service providers
- Area-based provider recommendations
- Smart booking with availability checking
- View and manage bookings
- Secure payment workflow
- Submit reviews and complaints
- Track booking history

### 🔧 Service Provider
- Provider registration and approval workflow
- Manage offered services
- Accept or reject bookings
- Real-time availability tracking
- Performance dashboard
- Reliability score calculation
- Customer review management

### 👨‍💼 Admin
- Dashboard with platform analytics
- Manage customers and providers
- Approve or suspend providers
- Monitor bookings
- Review complaints
- View platform payments
- Track reviews and provider performance

---

# 🚀 Tech Stack

### Backend
- Python
- Flask
- Flask-CORS
- MySQL Connector

### Frontend
- HTML5
- CSS3
- JavaScript (Vanilla)

### Database
- MySQL (Railway)

### Deployment
- Render (Backend & Static Files)
- Railway (Managed MySQL Database)

---

# 📂 Project Structure

```
TrustFix/
│
├── app.py
├── db_config.py
├── requirements.txt
├── Procfile
├── runtime.txt
├── trustfix_db.sql
│
├── js/
├── css/
│
├── index.html
├── signup.html
├── login.html
├── browse.html
├── customer-dashboard.html
├── provider-dashboard.html
├── admin-dashboard.html
│
├── test_login.py
├── test_availability.py
│
└── README.md
```

---

# ⚙️ Installation

## 1. Clone the repository

```bash
git clone https://github.com/<your-username>/TrustFix.git
cd TrustFix
```

---

## 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

### Windows

```bash
venv\Scripts\activate
```

### macOS/Linux

```bash
source venv/bin/activate
```

---

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Configure Environment Variables

Create a `.env` file in the project root.

```env
DB_HOST=your_host
DB_PORT=3306
DB_NAME=railway
DB_USER=your_username
DB_PASSWORD=your_password
```

---

## 5. Import Database

```bash
mysql -u root -p < trustfix_db.sql
```

---

## 6. Run the application

```bash
python app.py
```

Visit:

```
http://localhost:5000
```

---

# 🌐 Deployment

The project is deployed using:

- **Render** for the Flask application
- **Railway** for the MySQL database

Live URL:

```
https://trustfix-tiut.onrender.com
```

---

# 📌 Core API Endpoints

| Method | Endpoint | Description |
|---------|----------|-------------|
| GET | `/api/health` | Health Check |
| GET | `/api/areas` | Fetch supported areas |
| POST | `/api/signup` | Register user |
| POST | `/api/login` | Login |
| GET | `/api/providers` | Browse providers |
| POST | `/api/bookings` | Book a service |
| GET | `/api/bookings/customer/<id>` | Customer bookings |
| GET | `/api/bookings/provider/<id>` | Provider bookings |
| POST | `/api/reviews` | Submit review |
| POST | `/api/complaints` | Submit complaint |
| GET | `/api/admin/stats` | Dashboard statistics |

---

# 🧪 Running Tests

```bash
python test_login.py
python test_availability.py
```

---

# 📸 Screenshots

Add screenshots here:

- Landing Page
- Customer Dashboard
- Provider Dashboard
- Admin Dashboard
- Booking Flow

---

# 🔒 Future Improvements

- Password hashing using **bcrypt**
- JWT authentication
- Email verification
- OTP-based password reset
- Google Maps integration
- Real-time notifications
- Image upload for providers
- Recommendation system using Machine Learning
- Docker support
- CI/CD pipeline

---

# 👩‍💻 Author

**Harshita Kaki**

Third Year AIML Student

---

# ⭐ If you found this project useful, consider giving it a star!