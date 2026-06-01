-- TrustFix Database Setup
-- Mysore Local Services Marketplace
-- Version: 1.0

CREATE DATABASE IF NOT EXISTS trustfix_db;
USE trustfix_db;

-- 1. Areas Table
CREATE TABLE Areas (
    area_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    city VARCHAR(50) DEFAULT 'Mysore'
);

-- 2. Users Table
CREATE TABLE Users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role ENUM('Customer', 'Provider', 'Admin') NOT NULL,
    area_id INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (area_id) REFERENCES Areas(area_id)
);

-- 3. Providers Table
CREATE TABLE Providers (
    provider_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    primary_service VARCHAR(50) NOT NULL,
    status ENUM('Approved', 'Pending', 'Rejected', 'Suspended') DEFAULT 'Pending',
    reliability_score INT DEFAULT 85,
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE
);

-- 4. Services Table
CREATE TABLE Services (
    service_id INT AUTO_INCREMENT PRIMARY KEY,
    provider_id INT NOT NULL,
    title VARCHAR(150) NOT NULL,
    category ENUM('Plumbing', 'Electrical', 'Cleaning', 'Carpentry', 'Gardening', 'Cooking', 'Car Wash') NOT NULL,
    description TEXT,
    price DECIMAL(10, 2) NOT NULL,
    availability VARCHAR(100) DEFAULT 'Available',
    duration_hours INT DEFAULT 2,
    FOREIGN KEY (provider_id) REFERENCES Providers(provider_id) ON DELETE CASCADE
);

-- 5. Bookings Table
CREATE TABLE Bookings (
    booking_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    service_id INT NOT NULL,
    status ENUM('Pending', 'Confirmed', 'Completed', 'Cancelled') DEFAULT 'Pending',
    booking_date DATETIME NOT NULL,
    booking_start_time DATETIME,
    booking_end_time DATETIME,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES Users(user_id),
    FOREIGN KEY (service_id) REFERENCES Services(service_id)
);

-- 6. Reviews Table
CREATE TABLE Reviews (
    review_id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT NOT NULL,
    rating INT CHECK (rating BETWEEN 1 AND 5),
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (booking_id) REFERENCES Bookings(booking_id)
);

-- 7. Complaints Table
CREATE TABLE Complaints (
    complaint_id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT NOT NULL,
    description TEXT NOT NULL,
    status ENUM('Open', 'In Progress', 'Resolved') DEFAULT 'Open',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (booking_id) REFERENCES Bookings(booking_id)
);

-- 8. Payments Table
CREATE TABLE Payments (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    status ENUM('Pending', 'Completed', 'Failed') DEFAULT 'Pending',
    payment_method ENUM('UPI', 'Card', 'Cash') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (booking_id) REFERENCES Bookings(booking_id)
);

-- Indexes for Performance
CREATE INDEX idx_area_id ON Users(area_id);
CREATE INDEX idx_service_category ON Services(category);
CREATE INDEX idx_booking_status ON Bookings(status);

-- ═══ DATA SEEDING ═══

-- 1. Insert Areas
-- 1. Insert Areas
INSERT INTO Areas (name) VALUES 
('Vijayanagar'), ('Gokulam'), ('Jayalakshmipuram'), ('Kuvempunagar'), ('JP Nagar'), 
('Lakshmipuram'), ('Nazarbad'), ('Hebbal'), ('Yadavagiri'), ('Siddhartha Layout');

-- 2. Insert Admin
INSERT INTO Users (name, email, password, role, area_id) VALUES 
('System Admin', 'admin@trustfix.com', 'admin123', 'Admin', 7); -- Nazarbad area (ID: 7)

-- 3. Bulk Data Seeding Strategy
-- Note: Generating providers across the new areas.

-- Sample Providers for Vijayanagar (ID: 1)
INSERT INTO Users (name, email, password, role, area_id) VALUES 
('Rajesh Kumar', 'rajesh.v1@trustfix.com', 'password', 'Provider', 1),
('Suresh Raina', 'suresh.v1@trustfix.com', 'password', 'Provider', 1),
('Amit Shah', 'amit.v1@trustfix.com', 'password', 'Provider', 1),
('Priya Singh', 'priya.v1@trustfix.com', 'password', 'Provider', 1);

INSERT INTO Providers (user_id, primary_service, status, reliability_score) VALUES 
(2, 'Electrical', 'Approved', 92),
(3, 'Plumbing', 'Approved', 88),
(4, 'Cleaning', 'Approved', 95),
(5, 'Carpentry', 'Approved', 84);

INSERT INTO Services (provider_id, title, category, description, price) VALUES 
(1, 'Fan & Light Repair', 'Electrical', 'Professional electrical services for home', 450.00),
(2, 'Pipe Leak Repair', 'Plumbing', 'Emergency plumbing and leak fixing', 350.00),
(3, 'Full House Cleaning', 'Cleaning', 'Deep cleaning service for apartments', 1200.00),
(4, 'Furniture Repair', 'Carpentry', 'Woodwork and furniture restoration', 600.00);

-- Sample Providers for Kuvempunagar (ID: 4)
INSERT INTO Users (name, email, password, role, area_id) VALUES 
('Naveen Patnaik', 'naveen.k@trustfix.com', 'password', 'Provider', 4),
('Sunita Williams', 'sunita.k@trustfix.com', 'password', 'Provider', 4);

INSERT INTO Providers (user_id, primary_service, status, reliability_score) VALUES 
(6, 'Gardening', 'Approved', 90),
(7, 'Cooking', 'Approved', 94);

INSERT INTO Services (provider_id, title, category, description, price) VALUES 
(5, 'Lawn Maintenance', 'Gardening', 'Trimming, weeding and garden care', 800.00),
(6, 'Home Catering', 'Cooking', 'Daily meal preparation and special events', 1500.00);

-- Sample Providers for Gokulam (ID: 2)
INSERT INTO Users (name, email, password, role, area_id) VALUES 
('Rahul Dravid', 'rahul.g@trustfix.com', 'password', 'Provider', 2);

INSERT INTO Providers (user_id, primary_service, status, reliability_score) VALUES 
(8, 'Car Wash', 'Approved', 96);

INSERT INTO Services (provider_id, title, category, description, price) VALUES 
(7, 'Premium Car Detailing', 'Car Wash', 'Interior and exterior detailing at your door', 900.00);

-- ═══ SAMPLE BOOKINGS ═══
INSERT INTO Users (name, email, password, role, area_id) VALUES 
('Meera Krishnan', 'meera@example.com', 'password', 'Customer', 1); -- Customer in Vijayanagar

INSERT INTO Bookings (customer_id, service_id, status, booking_date) VALUES 
(9, 1, 'Completed', '2026-04-24 10:00:00'),
(9, 2, 'Confirmed', '2026-04-28 14:00:00');

-- ═══ SAMPLE REVIEWS ═══
INSERT INTO Reviews (booking_id, rating, comment) VALUES 
(1, 5, 'Excellent service by Rajesh. Highly recommended!');

-- ═══ SAMPLE COMPLAINTS ═══
INSERT INTO Complaints (booking_id, description, status) VALUES 
(1, 'None', 'Resolved');

-- ═══ SAMPLE PAYMENTS ═══
INSERT INTO Payments (booking_id, amount, status, payment_method) VALUES 
(1, 450.00, 'Completed', 'UPI');
