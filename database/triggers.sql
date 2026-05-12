-- TRIGGERS
-- Parsed by setup_database.py using $$ as the statement delimiter.

-- Initialise a zeroed RiskAssessment row whenever a new Passenger is inserted,
-- so every passenger always has a risk record from the moment they are created.
CREATE TRIGGER trg_init_risk_assessment
AFTER INSERT ON Passenger
FOR EACH ROW
INSERT INTO RiskAssessment
    (passenger_id, violation_count, suspicious_activity_count,
     overstay_count, risky_country_count, risk_score, risk_label, travel_eligibility)
VALUES
    (NEW.passenger_id, 0, 0, 0, 0, 0.00, 'Low', 'Allowed')$$

-- Recalculate the full risk score whenever a SecurityCheck row is inserted.
-- Reads the cumulative totals from all SecurityCheck rows for the passenger
-- and the count of distinct risky countries from TravelHistory.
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
-- recalculate the passenger's risk score to reflect the new risky destination.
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
