-- ─── TrustFix: Availability & Nearby Area Tables ──────────────────────────
-- Run this ONCE against trustfix_db

USE trustfix_db;

-- 1. Provider Availability slots table
CREATE TABLE IF NOT EXISTS ProviderAvailability (
    availability_id INT AUTO_INCREMENT PRIMARY KEY,
    provider_id     INT  NOT NULL,
    slot_date       DATE NOT NULL,
    slot_time       TIME NOT NULL,
    status          ENUM('Available','Booked') DEFAULT 'Available',
    UNIQUE KEY uq_slot (provider_id, slot_date, slot_time),
    FOREIGN KEY (provider_id) REFERENCES Providers(provider_id) ON DELETE CASCADE
);

-- 2. Area connection map
CREATE TABLE IF NOT EXISTS AreaConnections (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    area_id        INT NOT NULL,
    nearby_area_id INT NOT NULL,
    UNIQUE KEY uq_conn (area_id, nearby_area_id),
    FOREIGN KEY (area_id)        REFERENCES Areas(area_id),
    FOREIGN KEY (nearby_area_id) REFERENCES Areas(area_id)
);

-- 3. Populate AreaConnections (based on Mysore geography)
INSERT IGNORE INTO AreaConnections (area_id, nearby_area_id) VALUES
-- Vijayanagar (1) neighbours
(1,2),(1,3),(1,6),
-- Gokulam (2)
(2,1),(2,9),(2,3),
-- Jayalakshmipuram (3)
(3,2),(3,9),(3,6),
-- Kuvempunagar (4)
(4,5),(4,10),(4,7),
-- JP Nagar (5)
(5,4),(5,10),(5,8),
-- Lakshmipuram (6)
(6,3),(6,7),(6,1),
-- Nazarbad (7)
(7,6),(7,4),(7,8),
-- Hebbal (8)
(8,5),(8,7),(8,9),
-- Yadavagiri (9)
(9,2),(9,3),(9,8),
-- Siddhartha Layout (10)
(10,4),(10,5),(10,7);
