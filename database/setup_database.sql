-- IPRAS database setup
-- Run with: mysql -u root -p < database/setup_database.sql

DROP DATABASE IF EXISTS ipras_db;
CREATE DATABASE ipras_db;
USE ipras_db;

-- -------------------------------------------------------------------------
-- DDL: Tables
-- -------------------------------------------------------------------------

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

-- -------------------------------------------------------------------------
-- DML: Seed lookup data
-- -------------------------------------------------------------------------

INSERT INTO RiskCountry (country_name) VALUES
    ('Afghanistan'),
    ('Iran'),
    ('Iraq'),
    ('North Korea'),
    ('Somalia'),
    ('Syria'),
    ('Yemen');

-- -------------------------------------------------------------------------
-- Views
-- -------------------------------------------------------------------------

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

-- -------------------------------------------------------------------------
-- Triggers
-- -------------------------------------------------------------------------

DELIMITER $$

-- Initialise a zeroed RiskAssessment row whenever a new Passenger is
-- inserted, so every passenger always has a risk record from day one.
CREATE TRIGGER trg_init_risk_assessment
AFTER INSERT ON Passenger
FOR EACH ROW
INSERT INTO RiskAssessment
    (passenger_id, violation_count, suspicious_activity_count,
     overstay_count, risky_country_count, risk_score, risk_label, travel_eligibility)
VALUES
    (NEW.passenger_id, 0, 0, 0, 0, 0.00, 'Low', 'Allowed')$$

-- Recalculate the full risk score whenever a SecurityCheck row is inserted.
-- Reads cumulative totals from all SecurityCheck rows and distinct risky
-- countries from TravelHistory for this passenger.
CREATE TRIGGER trg_refresh_risk_on_security_check
AFTER INSERT ON SecurityCheck
FOR EACH ROW
BEGIN
    DECLARE v_violations  INT;
    DECLARE v_suspicious  INT;
    DECLARE v_overstays   INT;
    DECLARE v_risky       INT;
    DECLARE v_score       DECIMAL(3,2);
    DECLARE v_label       ENUM('Low','Medium','High','Critical');
    DECLARE v_eligibility VARCHAR(40);

    SELECT COALESCE(SUM(violation_count), 0),
           COALESCE(SUM(suspicious_activity_count), 0),
           COALESCE(SUM(overstay_count), 0)
    INTO   v_violations, v_suspicious, v_overstays
    FROM   SecurityCheck
    WHERE  passenger_id = NEW.passenger_id;

    SELECT COUNT(DISTINCT th.country_visited)
    INTO   v_risky
    FROM   TravelHistory th
    JOIN   RiskCountry rc ON LOWER(rc.country_name) = LOWER(th.country_visited)
    WHERE  th.passenger_id = NEW.passenger_id;

    SET v_score = LEAST(
        v_violations * 0.2 + v_suspicious * 0.2 + v_overstays * 0.2 + v_risky * 0.1,
        1.00
    );
    SET v_label = CASE
        WHEN v_score <= 0.30 THEN 'Low'
        WHEN v_score <= 0.60 THEN 'Medium'
        WHEN v_score <= 0.80 THEN 'High'
        ELSE 'Critical'
    END;
    SET v_eligibility = IF(v_score < 0.7, 'Allowed', 'Restricted');

    INSERT INTO RiskAssessment
        (passenger_id, violation_count, suspicious_activity_count, overstay_count,
         risky_country_count, risk_score, risk_label, travel_eligibility)
    VALUES
        (NEW.passenger_id, v_violations, v_suspicious, v_overstays,
         v_risky, v_score, v_label, v_eligibility)
    ON DUPLICATE KEY UPDATE
        violation_count           = v_violations,
        suspicious_activity_count = v_suspicious,
        overstay_count            = v_overstays,
        risky_country_count       = v_risky,
        risk_score                = v_score,
        risk_label                = v_label,
        travel_eligibility        = v_eligibility;
END$$

-- When a new TravelHistory row is inserted for a high-risk country,
-- recalculate the passenger's risk score to reflect the new destination.
CREATE TRIGGER trg_update_risk_on_travel
AFTER INSERT ON TravelHistory
FOR EACH ROW
BEGIN
    DECLARE v_is_risky    INT DEFAULT 0;
    DECLARE v_violations  INT;
    DECLARE v_suspicious  INT;
    DECLARE v_overstays   INT;
    DECLARE v_risky       INT;
    DECLARE v_score       DECIMAL(3,2);
    DECLARE v_label       ENUM('Low','Medium','High','Critical');
    DECLARE v_eligibility VARCHAR(40);

    SELECT COUNT(*) INTO v_is_risky
    FROM   RiskCountry
    WHERE  LOWER(country_name) = LOWER(NEW.country_visited);

    IF v_is_risky > 0 THEN
        SELECT COUNT(DISTINCT th.country_visited) INTO v_risky
        FROM   TravelHistory th
        JOIN   RiskCountry rc ON LOWER(rc.country_name) = LOWER(th.country_visited)
        WHERE  th.passenger_id = NEW.passenger_id;

        SELECT COALESCE(SUM(violation_count), 0),
               COALESCE(SUM(suspicious_activity_count), 0),
               COALESCE(SUM(overstay_count), 0)
        INTO   v_violations, v_suspicious, v_overstays
        FROM   SecurityCheck
        WHERE  passenger_id = NEW.passenger_id;

        SET v_score = LEAST(
            v_violations * 0.2 + v_suspicious * 0.2 + v_overstays * 0.2 + v_risky * 0.1,
            1.00
        );
        SET v_label = CASE
            WHEN v_score <= 0.30 THEN 'Low'
            WHEN v_score <= 0.60 THEN 'Medium'
            WHEN v_score <= 0.80 THEN 'High'
            ELSE 'Critical'
        END;
        SET v_eligibility = IF(v_score < 0.7, 'Allowed', 'Restricted');

        INSERT INTO RiskAssessment
            (passenger_id, violation_count, suspicious_activity_count, overstay_count,
             risky_country_count, risk_score, risk_label, travel_eligibility)
        VALUES
            (NEW.passenger_id, v_violations, v_suspicious, v_overstays,
             v_risky, v_score, v_label, v_eligibility)
        ON DUPLICATE KEY UPDATE
            risky_country_count = v_risky,
            risk_score          = v_score,
            risk_label          = v_label,
            travel_eligibility  = v_eligibility;
    END IF;
END$$

DELIMITER ;

-- -------------------------------------------------------------------------
-- Stored Procedures
-- -------------------------------------------------------------------------

-- Log a security check for a passenger and let the trigger recalculate risk.
-- Raises SQLSTATE 45000 if the passenger does not exist.
CREATE PROCEDURE sp_add_security_check(
    IN p_passenger_id  INT,
    IN p_violations    INT,
    IN p_suspicious    INT,
    IN p_overstays     INT,
    IN p_result        VARCHAR(60),
    IN p_remarks       VARCHAR(255)
)
BEGIN
    IF NOT EXISTS (SELECT 1 FROM Passenger WHERE passenger_id = p_passenger_id) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Passenger not found';
    END IF;

    INSERT INTO SecurityCheck
        (passenger_id, check_date, violation_count, suspicious_activity_count,
         overstay_count, result, remarks)
    VALUES
        (p_passenger_id, CURDATE(), p_violations, p_suspicious,
         p_overstays, p_result, p_remarks);
    -- trg_refresh_risk_on_security_check fires automatically after the INSERT
END$$

DELIMITER ;

-- -------------------------------------------------------------------------
-- User
-- -------------------------------------------------------------------------

CREATE USER IF NOT EXISTS 'ipras_user'@'localhost' IDENTIFIED BY 'password';
GRANT ALL PRIVILEGES ON ipras_db.* TO 'ipras_user'@'localhost';
FLUSH PRIVILEGES;
