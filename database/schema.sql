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
