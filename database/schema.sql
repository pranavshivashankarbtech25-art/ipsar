DROP DATABASE IF EXISTS ipras_db;
CREATE DATABASE ipras_db;
USE ipras_db;

CREATE TABLE Passenger (
    passenger_id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    date_of_birth DATE NOT NULL,
    gender ENUM('Male', 'Female', 'Other') NOT NULL,
    nationality VARCHAR(80) NOT NULL,
    profile_image VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE Passport (
    passport_id INT AUTO_INCREMENT PRIMARY KEY,
    passenger_id INT NOT NULL UNIQUE,
    passport_number VARCHAR(30) NOT NULL UNIQUE,
    issue_country VARCHAR(80) NOT NULL,
    issue_date DATE NOT NULL,
    expiry_date DATE NOT NULL,
    FOREIGN KEY (passenger_id) REFERENCES Passenger(passenger_id) ON DELETE CASCADE
);

CREATE TABLE Visa (
    visa_id INT AUTO_INCREMENT PRIMARY KEY,
    passenger_id INT NOT NULL UNIQUE,
    visa_number VARCHAR(30) NOT NULL UNIQUE,
    visa_type VARCHAR(40) NOT NULL,
    issuing_country VARCHAR(80) NOT NULL,
    issue_date DATE NOT NULL,
    expiry_date DATE NOT NULL,
    FOREIGN KEY (passenger_id) REFERENCES Passenger(passenger_id) ON DELETE CASCADE
);

CREATE TABLE Flight (
    flight_id INT AUTO_INCREMENT PRIMARY KEY,
    flight_number VARCHAR(20) NOT NULL UNIQUE,
    airline_name VARCHAR(80) NOT NULL,
    departure_city VARCHAR(80) NOT NULL,
    arrival_city VARCHAR(80) NOT NULL,
    departure_time DATETIME NOT NULL,
    arrival_time DATETIME NOT NULL
);

CREATE TABLE TravelHistory (
    travel_id INT AUTO_INCREMENT PRIMARY KEY,
    passenger_id INT NOT NULL,
    passport_id INT NOT NULL,
    flight_id INT NOT NULL,
    travel_date DATE NOT NULL,
    country_visited VARCHAR(80) NOT NULL,
    travel_type ENUM('Arrival', 'Departure', 'Transit') NOT NULL,
    FOREIGN KEY (passenger_id) REFERENCES Passenger(passenger_id) ON DELETE CASCADE,
    FOREIGN KEY (passport_id) REFERENCES Passport(passport_id) ON DELETE CASCADE,
    FOREIGN KEY (flight_id) REFERENCES Flight(flight_id) ON DELETE RESTRICT
);

CREATE TABLE RiskCountry (
    country_name VARCHAR(80) PRIMARY KEY
);

CREATE TABLE SecurityCheck (
    check_id INT AUTO_INCREMENT PRIMARY KEY,
    passenger_id INT NOT NULL,
    check_date DATE NOT NULL,
    violation_count INT NOT NULL DEFAULT 0,
    suspicious_activity_count INT NOT NULL DEFAULT 0,
    overstay_count INT NOT NULL DEFAULT 0,
    result VARCHAR(60) NOT NULL,
    remarks VARCHAR(255),
    FOREIGN KEY (passenger_id) REFERENCES Passenger(passenger_id) ON DELETE CASCADE
);

CREATE TABLE RiskAssessment (
    risk_id INT AUTO_INCREMENT PRIMARY KEY,
    passenger_id INT NOT NULL UNIQUE,
    violation_count INT NOT NULL DEFAULT 0,
    suspicious_activity_count INT NOT NULL DEFAULT 0,
    overstay_count INT NOT NULL DEFAULT 0,
    risky_country_count INT NOT NULL DEFAULT 0,
    risk_score DECIMAL(3,2) NOT NULL,
    risk_label ENUM('Low', 'Medium', 'High', 'Critical') NOT NULL,
    travel_eligibility VARCHAR(40) NOT NULL,
    assessed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (passenger_id) REFERENCES Passenger(passenger_id) ON DELETE CASCADE
);

INSERT INTO RiskCountry (country_name) VALUES
('Afghanistan'),
('Iran'),
('Iraq'),
('North Korea'),
('Somalia'),
('Syria'),
('Yemen');

-- VIEWS

CREATE VIEW v_passenger_profile AS
SELECT
    p.passenger_id,
    p.first_name,
    p.last_name,
    p.date_of_birth,
    p.gender,
    p.nationality,
    p.profile_image,
    pp.passport_id,
    pp.passport_number,
    pp.issue_country  AS passport_issue_country,
    pp.issue_date     AS passport_issue_date,
    pp.expiry_date    AS passport_expiry_date,
    v.visa_id,
    v.visa_number,
    v.visa_type,
    v.issuing_country AS visa_issuing_country,
    v.issue_date      AS visa_issue_date,
    v.expiry_date     AS visa_expiry_date,
    ra.risk_id,
    ra.violation_count,
    ra.suspicious_activity_count,
    ra.overstay_count,
    ra.risky_country_count,
    ra.risk_score,
    ra.risk_label,
    ra.travel_eligibility
FROM Passenger p
LEFT JOIN Passport pp       ON pp.passenger_id = p.passenger_id
LEFT JOIN Visa v            ON v.passenger_id  = p.passenger_id
LEFT JOIN RiskAssessment ra ON ra.passenger_id = p.passenger_id;

CREATE VIEW v_high_risk_passengers AS
SELECT * FROM v_passenger_profile
WHERE risk_label IN ('High', 'Critical');

CREATE VIEW v_dashboard_stats AS
SELECT
    COUNT(*)                                                             AS total_passengers,
    SUM(CASE WHEN risk_label IN ('High', 'Critical') THEN 1 ELSE 0 END) AS high_risk_count,
    ROUND(AVG(risk_score), 2)                                           AS average_risk
FROM v_passenger_profile;
