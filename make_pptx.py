"""Generate IPRAS DBMS project presentation (IPRAS_Presentation.pptx).

Slide structure
---------------
1.  Title
2.  Introduction
3.  Problem Statement
4.  Objectives
5.  Database Design — ER Diagram
6.  Database Design — Schema & Normalization
7.  Implementation — DDL
8.  Implementation — DML & Joins
9.  Implementation — Views
10. Implementation — Triggers
11. Implementation — Transactions & Stored Procedure
12. Results and Discussion
13. Conclusion
14. Future Enhancements
15. References
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

# ── Palette ───────────────────────────────────────────────────────────────────
NAVY    = RGBColor(0x0D, 0x1B, 0x2A)
BLUE    = RGBColor(0x1B, 0x4F, 0x72)
ACCENT  = RGBColor(0x21, 0x8B, 0xFF)
WHITE   = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT   = RGBColor(0xEC, 0xF0, 0xF1)
MUTED   = RGBColor(0x7F, 0x8C, 0x8D)
GOLD    = RGBColor(0xF3, 0x9C, 0x12)
RED     = RGBColor(0xE7, 0x4C, 0x3C)
GREEN   = RGBColor(0x27, 0xAE, 0x60)
PURPLE  = RGBColor(0x8E, 0x44, 0xAD)
TEAL    = RGBColor(0x16, 0xA0, 0x85)
CODE_BG = RGBColor(0x1E, 0x1E, 0x2E)
PANEL   = RGBColor(0x0E, 0x22, 0x38)
DARK    = RGBColor(0x0A, 0x14, 0x1E)

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


# ── Primitive helpers ─────────────────────────────────────────────────────────
def rect(slide, x, y, w, h, fill):
    s = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    s.line.fill.background()
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    return s

def txt(slide, text, x, y, w, h, size=14, bold=False, italic=False,
        color=WHITE, align=PP_ALIGN.LEFT, wrap=True):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tb.word_wrap = wrap
    tf = tb.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.size  = Pt(size)
    r.font.bold  = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb

def para(tf, text, size=13, bold=False, italic=False, color=WHITE,
         align=PP_ALIGN.LEFT, level=0):
    p = tf.add_paragraph()
    p.alignment = align
    p.level = level
    r = p.add_run()
    r.text = text
    r.font.size  = Pt(size)
    r.font.bold  = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return p

def code(slide, body, x, y, w, h):
    rect(slide, x, y, w, h, CODE_BG)
    tb = slide.shapes.add_textbox(Inches(x+.18), Inches(y+.12),
                                  Inches(w-.28), Inches(h-.22))
    tb.word_wrap = True
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = body
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
    return tf

def pill(slide, label, x, y, color=ACCENT):
    w = max(len(label)*0.105 + 0.3, 1.0)
    rect(slide, x, y, w, 0.3, color)
    txt(slide, label, x+0.1, y+0.03, w-0.12, 0.26,
        size=10.5, bold=True, color=WHITE)
    return w


# ── Slide template ────────────────────────────────────────────────────────────
def base(title, subtitle=None):
    """Dark background, left accent stripe, title + divider."""
    slide = prs.slides.add_slide(BLANK)
    rect(slide, 0, 0, 13.33, 7.5, NAVY)
    rect(slide, 0, 0, 0.07, 7.5, ACCENT)
    txt(slide, title, 0.33, 0.2, 12.7, 0.7, size=26, bold=True, color=WHITE)
    if subtitle:
        txt(slide, subtitle, 0.33, 0.85, 12.7, 0.38,
            size=13, italic=True, color=ACCENT)
    rect(slide, 0.33, 1.28, 12.7, 0.045, ACCENT)
    return slide

def card(slide, x, y, w, h, header, header_color=BLUE, body_color=PANEL):
    rect(slide, x, y, w, h, body_color)
    rect(slide, x, y, w, 0.4, header_color)
    txt(slide, header, x+0.15, y+0.06, w-0.25, 0.32,
        size=12.5, bold=True, color=WHITE)
    tb = slide.shapes.add_textbox(Inches(x+.15), Inches(y+.48),
                                  Inches(w-.25), Inches(h-.58))
    tb.word_wrap = True
    tf = tb.text_frame
    tf.word_wrap = True
    return tf


# ═══════════════════════════════════════════════════════════════════════════════
# 1. TITLE
# ═══════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(BLANK)
rect(slide, 0, 0, 13.33, 7.5, NAVY)
rect(slide, 0, 0, 13.33, 0.07, ACCENT)
rect(slide, 0, 7.43, 13.33, 0.07, ACCENT)
rect(slide, 4.66, 1.55, 4.0, 0.07, ACCENT)

txt(slide, "IPRAS", 0, 1.75, 13.33, 1.5,
    size=90, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
txt(slide, "International Passenger Risk Assessment System",
    0.5, 3.35, 12.33, 0.65, size=21, color=LIGHT, align=PP_ALIGN.CENTER)
rect(slide, 4.66, 4.1, 4.0, 0.07, GOLD)
txt(slide, "DBMS Project  ·  Flask + MySQL  ·  Raw SQL",
    0, 4.3, 13.33, 0.45, size=15, italic=True, color=ACCENT, align=PP_ALIGN.CENTER)
txt(slide, "Database Management Systems",
    0, 6.6, 13.33, 0.38, size=12, color=MUTED, align=PP_ALIGN.CENTER)


# ═══════════════════════════════════════════════════════════════════════════════
# 2. INTRODUCTION
# ═══════════════════════════════════════════════════════════════════════════════
slide = base("Introduction",
             "What is IPRAS and why does it need a database?")

# Left prose
tf = card(slide, 0.33, 1.38, 7.8, 3.7, "Background & Motivation", BLUE)
for t, b in [
    ("Modern border agencies screen thousands of passengers daily across "
     "multiple entry points — airports, seaports, and land crossings.", False),
    ("", False),
    ("Risk data is fragmented: passport records live in one system, visa "
     "history in another, past security violations in a third. Manual "
     "cross-referencing is slow and error-prone.", False),
    ("", False),
    ("IPRAS centralises all passenger risk data in a single relational "
     "database, automating risk scoring and surfacing high-risk travellers "
     "to officers in real time.", False),
]:
    para(tf, t, size=12.5, bold=b, color=LIGHT)

tf2 = card(slide, 0.33, 5.22, 7.8, 2.05, "Technology Stack", TEAL)
items = [
    ("Backend",   "Python 3 · Flask 3.1"),
    ("Database",  "MySQL 8  · Raw SQL (no ORM)"),
    ("Frontend",  "Jinja2 templates · Bootstrap 5"),
    ("Dev tools", "mysql client · Faker (seed data)"),
]
for label, val in items:
    p = tf2.add_paragraph()
    r1 = p.add_run(); r1.text = f"{label}: "; r1.font.bold = True
    r1.font.size = Pt(12); r1.font.color.rgb = GOLD
    r2 = p.add_run(); r2.text = val
    r2.font.size = Pt(12); r2.font.color.rgb = LIGHT

# Right entity quick-list
tf3 = card(slide, 8.38, 1.38, 4.62, 5.89, "System at a Glance", BLUE)
for t, b, c in [
    ("8 relational tables", False, LIGHT),
    ("3 database views",    False, LIGHT),
    ("3 triggers",          False, LIGHT),
    ("1 stored procedure",  False, LIGHT),
    ("",                    False, LIGHT),
    ("Web routes",          True,  ACCENT),
    ("/         Search dashboard",    False, LIGHT),
    ("/passengers  Paginated list",   False, LIGHT),
    ("/alerts      High-risk watchlist", False, LIGHT),
    ("/add         Register passenger", False, LIGHT),
    ("/add_check   Log security check", False, LIGHT),
    ("/update      Edit records",      False, LIGHT),
    ("",                    False, LIGHT),
    ("APIs",                True,  ACCENT),
    ("/api/passengers   JSON list",    False, LIGHT),
    ("/api/autocomplete AJAX search",  False, LIGHT),
]:
    para(tf3, t, size=11.5, bold=b, color=c)


# ═══════════════════════════════════════════════════════════════════════════════
# 3. PROBLEM STATEMENT
# ═══════════════════════════════════════════════════════════════════════════════
slide = base("Problem Statement")

tf = card(slide, 0.33, 1.38, 12.67, 2.35, "The Challenge", RED)
para(tf,
     "Border security agencies lack a unified system to assess passenger risk in real time. "
     "Violation histories, visa overstays, and travel to high-risk countries are stored across "
     "disconnected systems, making it impossible to compute an accurate, up-to-date risk score "
     "at the moment a passenger checks in.",
     size=13.5, color=LIGHT)
para(tf, "", size=11)
para(tf,
     "Without automation, risk assessments are manual, inconsistent, and delayed — "
     "creating security gaps that a centralised DBMS solution can close.",
     size=13.5, color=LIGHT)

problems = [
    (RED,    "Fragmented Data",
     "Passenger, passport, visa, and security records scattered across isolated systems."),
    (GOLD,   "Manual Risk Scoring",
     "Officers calculate risk by hand — inconsistent and slow under high passenger volumes."),
    (BLUE,   "No Audit Trail",
     "No single log of which officer ran which check on which passenger and when."),
    (PURPLE, "No Real-Time Alerts",
     "High-risk passengers are not automatically flagged — they may pass unnoticed."),
]
for i, (color, title, detail) in enumerate(problems):
    x = 0.33 + i * 3.18
    rect(slide, x, 3.88, 3.05, 3.38, PANEL)
    rect(slide, x, 3.88, 3.05, 0.07, color)
    txt(slide, title,  x+.15, 4.02, 2.8, 0.4, size=13, bold=True, color=color)
    txt(slide, detail, x+.15, 4.5,  2.8, 2.6, size=11.5, color=LIGHT, wrap=True)


# ═══════════════════════════════════════════════════════════════════════════════
# 4. OBJECTIVES
# ═══════════════════════════════════════════════════════════════════════════════
slide = base("Objectives",
             "What IPRAS is designed to achieve")

objectives = [
    (ACCENT, "01", "Centralise Records",
     "Store passenger, passport, visa, flight, travel history, and security check "
     "data in a single normalised relational database."),
    (GREEN,  "02", "Automate Risk Scoring",
     "Use database triggers to recalculate a passenger's risk score automatically "
     "whenever a security check or high-risk travel entry is added."),
    (GOLD,   "03", "Enforce Data Integrity",
     "Apply primary keys, foreign keys, UNIQUE constraints, ENUM types, and "
     "ON DELETE CASCADE / RESTRICT to guarantee consistent, valid data at all times."),
    (PURPLE, "04", "Provide Real-Time Alerts",
     "Surface passengers with High or Critical risk scores on a live watchlist "
     "powered by the v_high_risk_passengers database view."),
    (TEAL,   "05", "Support CRUD Operations",
     "Allow officers to register new passengers, update travel documents, "
     "log additional security checks, and delete records safely through a web interface."),
    (RED,    "06", "Demonstrate Advanced SQL",
     "Showcase DDL, DML, multi-table joins, views, triggers, transactions with "
     "SAVEPOINT, and a stored procedure within a realistic application context."),
]

for i, (color, num, title, detail) in enumerate(objectives):
    col, row = i % 2, i // 2
    x = 0.33 + col * 6.52
    y = 1.42 + row * 1.98
    rect(slide, x, y, 6.25, 1.88, PANEL)
    rect(slide, x, y, 0.07, 1.88, color)
    txt(slide, num,   x+.22, y+.2,  0.8, 0.55, size=24, bold=True, color=color)
    txt(slide, title, x+1.0, y+.2,  5.0, 0.45, size=14, bold=True, color=WHITE)
    txt(slide, detail,x+.22, y+.72, 5.8, 1.05, size=11.5, color=LIGHT, wrap=True)


# ═══════════════════════════════════════════════════════════════════════════════
# 5. DATABASE DESIGN — ER Diagram
# ═══════════════════════════════════════════════════════════════════════════════
slide = base("Database Design — ER Diagram",
             "Entities, attributes, and relationships")

# Entity boxes
entities = [
    ("Passenger",      4.9,  0.82, 3.5, 0.72, BLUE),
    ("Passport",       0.8,  2.45, 2.8, 0.62, TEAL),
    ("Visa",           8.4,  2.45, 2.5, 0.62, TEAL),
    ("RiskAssessment", 5.0,  4.25, 3.1, 0.62, RED),
    ("SecurityCheck",  0.8,  4.25, 2.8, 0.62, GOLD),
    ("TravelHistory",  8.5,  4.25, 2.5, 0.62, PURPLE),
    ("Flight",         8.5,  5.85, 2.5, 0.62, BLUE),
    ("RiskCountry",    1.1,  5.85, 2.5, 0.62, MUTED),
]
for label, x, y, w, h, color in entities:
    rect(slide, x, y, w, h, color)
    txt(slide, label, x, y+0.08, w, h-0.1,
        size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

# Relationship badges
rels = [
    ("1 : 1", 2.7,  1.88, ACCENT),
    ("1 : 1", 7.5,  1.88, ACCENT),
    ("1 : 1", 5.6,  3.62, GREEN),
    ("1 : N", 2.55, 3.62, GOLD),
    ("1 : N", 8.5,  3.62, PURPLE),
    ("N : 1", 8.65, 5.2,  BLUE),
]
for t, x, y, c in rels:
    pill(slide, t, x, y, c)

# Attribute note under Passenger
txt(slide,
    "PK passenger_id  |  first_name · last_name · date_of_birth · gender · nationality · profile_image · created_at",
    3.9, 1.56, 6.2, 0.32, size=9, italic=True, color=MUTED)

# Legend
rect(slide, 0.33, 6.7, 12.67, 0.58, DARK)
legend = [(BLUE,"Core table"),(TEAL,"1-to-1 child"),(GOLD,"1-to-N child"),
          (RED,"Risk record"),(PURPLE,"Junction"),(MUTED,"Lookup")]
for i,(c,l) in enumerate(legend):
    x = 0.6 + i*2.05
    rect(slide, x, 6.83, 0.22, 0.22, c)
    txt(slide, l, x+0.28, 6.8, 1.7, 0.28, size=10.5, color=LIGHT)


# ═══════════════════════════════════════════════════════════════════════════════
# 6. DATABASE DESIGN — Schema & Normalization
# ═══════════════════════════════════════════════════════════════════════════════
slide = base("Database Design — Schema & Normalization")

tables = [
    ("Passenger",
     "passenger_id PK · first_name · last_name · date_of_birth\n"
     "gender ENUM · nationality · profile_image · created_at TIMESTAMP"),
    ("Passport",
     "passport_id PK · passenger_id FK UNIQUE · passport_number UNIQUE\n"
     "issue_country · issue_date · expiry_date"),
    ("Visa",
     "visa_id PK · passenger_id FK UNIQUE · visa_number UNIQUE\n"
     "visa_type · issuing_country · issue_date · expiry_date"),
    ("Flight",
     "flight_id PK · flight_number UNIQUE · airline_name\n"
     "departure_city · arrival_city · departure_time · arrival_time"),
    ("TravelHistory",
     "travel_id PK · passenger_id FK · passport_id FK\n"
     "flight_id FK(RESTRICT) · travel_date · country_visited · travel_type ENUM"),
    ("SecurityCheck",
     "check_id PK · passenger_id FK · check_date\n"
     "violation_count · suspicious_activity_count · overstay_count · result · remarks"),
    ("RiskAssessment",
     "risk_id PK · passenger_id FK UNIQUE · violation/suspicious/overstay/risky counts\n"
     "risk_score DECIMAL(3,2) · risk_label ENUM · travel_eligibility · assessed_at"),
    ("RiskCountry",
     "country_name PK  (lookup — no outgoing FKs)"),
]
for i, (name, fields) in enumerate(tables):
    col, row = i%2, i//2
    x = 0.33 + col*6.52
    y = 1.38 + row*1.45
    rect(slide, x, y, 6.25, 1.35, PANEL)
    rect(slide, x, y, 6.25, 0.38, BLUE)
    txt(slide, name,   x+.15, y+.06, 5.9, 0.3,  size=12.5, bold=True, color=WHITE)
    txt(slide, fields, x+.15, y+.44, 5.9, 0.82, size=10.5, color=LIGHT, wrap=True)

# Normalisation footer
rect(slide, 0.33, 7.1, 12.67, 0.3, DARK)
txt(slide,
    "1NF: atomic columns, no repeating groups  ·  "
    "2NF: all PKs are single-column — no partial dependencies  ·  "
    "3NF: risk data isolated in RiskAssessment — no transitive dependencies",
    0.5, 7.13, 12.3, 0.26, size=9.5, italic=True, color=ACCENT)


# ═══════════════════════════════════════════════════════════════════════════════
# 7. IMPLEMENTATION — DDL
# ═══════════════════════════════════════════════════════════════════════════════
slide = base("Implementation — DDL",
             "Data Definition Language: CREATE · ALTER · DROP")

code(slide, (
    "-- Fresh database setup\n"
    "DROP DATABASE IF EXISTS ipras_db;\n"
    "CREATE DATABASE ipras_db;\n"
    "USE ipras_db;\n\n"
    "-- Core entity with ENUM and TIMESTAMP default\n"
    "CREATE TABLE Passenger (\n"
    "    passenger_id INT AUTO_INCREMENT PRIMARY KEY,\n"
    "    first_name   VARCHAR(50)  NOT NULL,\n"
    "    gender       ENUM('Male','Female','Other') NOT NULL,\n"
    "    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP\n"
    ");\n\n"
    "-- 1-to-1 child with CASCADE delete\n"
    "CREATE TABLE Passport (\n"
    "    passport_id     INT AUTO_INCREMENT PRIMARY KEY,\n"
    "    passenger_id    INT NOT NULL UNIQUE,\n"
    "    passport_number VARCHAR(30) NOT NULL UNIQUE,\n"
    "    FOREIGN KEY (passenger_id)\n"
    "        REFERENCES Passenger(passenger_id)\n"
    "        ON DELETE CASCADE\n"
    ");\n\n"
    "-- Junction table with RESTRICT (Flight rows protected)\n"
    "CREATE TABLE TravelHistory (\n"
    "    flight_id INT NOT NULL,\n"
    "    FOREIGN KEY (flight_id)\n"
    "        REFERENCES Flight(flight_id) ON DELETE RESTRICT\n"
    ");\n\n"
    "-- Runtime migration: add column if absent\n"
    "ALTER TABLE Passenger\n"
    "    ADD COLUMN profile_image VARCHAR(255);"
), 0.33, 1.38, 6.8, 5.9)

tf = card(slide, 7.38, 1.38, 5.62, 5.9, "DDL Features Used", BLUE)
sections = [
    ("CREATE DATABASE / TABLE", GREEN, [
        "8 tables created from a single SQL file",
        "Executed via:  mysql -u root -p < setup_database.sql",
    ]),
    ("Constraints", GOLD, [
        "PRIMARY KEY (auto-increment on every table)",
        "FOREIGN KEY with ON DELETE CASCADE (6 tables)",
        "ON DELETE RESTRICT — TravelHistory → Flight",
        "UNIQUE (passport_number, visa_number, flight_number)",
        "NOT NULL, DEFAULT, ENUM, DECIMAL(3,2)",
    ]),
    ("DROP DATABASE", RED, [
        "Ensures a clean slate on every fresh setup",
    ]),
    ("ALTER TABLE", ACCENT, [
        "Runtime migration: adds profile_image column",
        "if it is missing from an existing database",
    ]),
]
for header, color, bullets in sections:
    p = tf.add_paragraph()
    r = p.add_run(); r.text = header
    r.font.size = Pt(12.5); r.font.bold = True; r.font.color.rgb = color
    for b in bullets:
        para(tf, f"  • {b}", size=11.5, color=LIGHT)
    tf.add_paragraph()


# ═══════════════════════════════════════════════════════════════════════════════
# 8. IMPLEMENTATION — DML & Joins
# ═══════════════════════════════════════════════════════════════════════════════
slide = base("Implementation — DML & Joins",
             "INSERT · SELECT · UPDATE · DELETE · LEFT JOIN · INNER JOIN")

code(slide, (
    "-- INSERT with upsert pattern\n"
    "INSERT INTO RiskAssessment\n"
    "    (passenger_id, risk_score, risk_label, travel_eligibility)\n"
    "VALUES (%s, %s, %s, %s)\n"
    "ON DUPLICATE KEY UPDATE\n"
    "    risk_score = VALUES(risk_score),\n"
    "    risk_label = VALUES(risk_label);\n\n"
    "-- UPDATE three tables atomically\n"
    "UPDATE Passenger SET first_name=%s WHERE passenger_id=%s;\n"
    "UPDATE Passport  SET passport_number=%s WHERE passenger_id=%s;\n"
    "UPDATE Visa      SET visa_number=%s WHERE passenger_id=%s;\n\n"
    "-- DELETE — CASCADE removes all children\n"
    "DELETE FROM Passenger WHERE passenger_id = %s;\n\n"
    "-- 4-table LEFT JOIN (base of v_passenger_profile)\n"
    "SELECT p.passenger_id, p.first_name,\n"
    "       pp.passport_number, v.visa_type,\n"
    "       ra.risk_score, ra.risk_label\n"
    "FROM   Passenger p\n"
    "LEFT JOIN Passport       pp ON pp.passenger_id = p.passenger_id\n"
    "LEFT JOIN Visa            v ON  v.passenger_id = p.passenger_id\n"
    "LEFT JOIN RiskAssessment ra ON ra.passenger_id = p.passenger_id;\n\n"
    "-- INNER JOIN — count risky-country visits\n"
    "SELECT COUNT(DISTINCT th.country_visited)\n"
    "FROM   TravelHistory th\n"
    "JOIN   RiskCountry rc\n"
    "       ON LOWER(rc.country_name) = LOWER(th.country_visited)\n"
    "WHERE  th.passenger_id = %s;"
), 0.33, 1.38, 7.1, 5.9)

tf = card(slide, 7.68, 1.38, 5.32, 5.9, "Key Points", BLUE)
for t, b, c in [
    ("DML Operations", True, ACCENT),
    ("INSERT — passenger, passport, visa, flight,", False, LIGHT),
    ("  travel history, security check records", False, LIGHT),
    ("SELECT — with LIKE, LIMIT/OFFSET, aggregation", False, LIGHT),
    ("UPDATE — three tables in one transaction", False, LIGHT),
    ("DELETE — single row; FK CASCADE cleans up", False, LIGHT),
    ("ON DUPLICATE KEY — upsert for risk re-calc", False, LIGHT),
    ("", False, LIGHT),
    ("Joins", True, ACCENT),
    ("LEFT JOIN (4 tables)", True, GOLD),
    ("  NULL-safe: passengers without passport", False, LIGHT),
    ("  or visa still appear in results", False, LIGHT),
    ("INNER JOIN (trigger)", True, GOLD),
    ("  TravelHistory ⋈ RiskCountry", False, LIGHT),
    ("  counts distinct risky destinations", False, LIGHT),
    ("LEFT JOIN (detail page)", True, GOLD),
    ("  TravelHistory ⋈ Flight", False, LIGHT),
    ("  enriches travel records with flight data", False, LIGHT),
]:
    para(tf, t, size=12 if b else 11.5, bold=b, color=c)


# ═══════════════════════════════════════════════════════════════════════════════
# 9. IMPLEMENTATION — Views
# ═══════════════════════════════════════════════════════════════════════════════
slide = base("Implementation — Views",
             "Three views — JOIN logic lives in the DB, not in Python")

views = [
    ("v_passenger_profile", BLUE,
     "Wraps the 4-table LEFT JOIN (Passenger → Passport → Visa → RiskAssessment). "
     "All passenger-read routes query this view, eliminating repeated JOIN code.",
     "SELECT * FROM v_passenger_profile\nWHERE passenger_id = %s"),
    ("v_high_risk_passengers", RED,
     "Filters v_passenger_profile to rows where risk_label IN ('High','Critical'). "
     "Demonstrates a view built on another view. Powers the /alerts watchlist page.",
     "SELECT * FROM v_high_risk_passengers\nORDER BY risk_score DESC"),
    ("v_dashboard_stats", GREEN,
     "Aggregation view returning one row: total_passengers, high_risk_count, "
     "average_risk. The dashboard query becomes a simple SELECT *.",
     "SELECT * FROM v_dashboard_stats"),
]
for i, (name, color, desc, q) in enumerate(views):
    y = 1.42 + i * 1.97
    rect(slide, 0.33, y, 12.67, 1.87, PANEL)
    rect(slide, 0.33, y, 12.67, 0.42, color)
    txt(slide, name, 0.5, y+0.06, 8.5, 0.34, size=14, bold=True, color=WHITE)
    txt(slide, desc, 0.5, y+0.52, 8.3, 1.22, size=11.5, color=LIGHT, wrap=True)
    code(slide, q, 9.1, y+0.48, 3.75, 1.28)


# ═══════════════════════════════════════════════════════════════════════════════
# 10. IMPLEMENTATION — Triggers
# ═══════════════════════════════════════════════════════════════════════════════
slide = base("Implementation — Triggers",
             "Automatic risk recalculation — no Python call required")

code(slide, (
    "-- Trigger 2: full recalc on SecurityCheck INSERT\n"
    "CREATE TRIGGER trg_refresh_risk_on_security_check\n"
    "AFTER INSERT ON SecurityCheck\n"
    "FOR EACH ROW\n"
    "BEGIN\n"
    "  DECLARE v_violations INT;\n"
    "  DECLARE v_score      DECIMAL(3,2);\n\n"
    "  SELECT COALESCE(SUM(violation_count), 0)\n"
    "  INTO   v_violations\n"
    "  FROM   SecurityCheck\n"
    "  WHERE  passenger_id = NEW.passenger_id;\n\n"
    "  SET v_score = LEAST(\n"
    "      v_violations * 0.2\n"
    "    + v_suspicious * 0.2\n"
    "    + v_overstays  * 0.2\n"
    "    + v_risky      * 0.1, 1.00);\n\n"
    "  INSERT INTO RiskAssessment (...)\n"
    "  ON DUPLICATE KEY UPDATE\n"
    "      risk_score = v_score, ...;\n"
    "END"
), 0.33, 1.38, 6.3, 5.9)

triggers = [
    (GREEN,  "trg_init_risk_assessment",
     "AFTER INSERT ON Passenger",
     "Creates a zeroed RiskAssessment row (score 0.00, label Low) for every new "
     "passenger — ensures every record always has a risk entry from day one."),
    (GOLD,   "trg_refresh_risk_on_security_check",
     "AFTER INSERT ON SecurityCheck",
     "Full recalculation: sums all SecurityCheck rows (violations, suspicious, "
     "overstays) and counts distinct risky-country visits from TravelHistory. "
     "Upserts RiskAssessment via ON DUPLICATE KEY UPDATE."),
    (RED,    "trg_update_risk_on_travel",
     "AFTER INSERT ON TravelHistory",
     "Fires only if country_visited matches a RiskCountry entry. Immediately "
     "updates risky_country_count and recomputes the risk score."),
]
for i, (color, name, event, desc) in enumerate(triggers):
    y = 1.42 + i * 1.85
    rect(slide, 6.88, y, 6.12, 1.75, PANEL)
    rect(slide, 6.88, y, 0.07, 1.75, color)
    txt(slide, name,  7.05, y+0.1,  5.8, 0.38, size=12.5, bold=True, color=WHITE)
    txt(slide, event, 7.05, y+0.48, 5.8, 0.28, size=11,   color=color, italic=True)
    txt(slide, desc,  7.05, y+0.8,  5.8, 0.85, size=11,   color=LIGHT, wrap=True)

rect(slide, 0.33, 7.12, 12.67, 0.3, DARK)
txt(slide,
    "Formula (all triggers):  score = min( violations×0.20 + suspicious×0.20 + overstays×0.20 + risky_countries×0.10,  1.00 )",
    0.5, 7.15, 12.3, 0.25, size=10, italic=True, color=ACCENT)


# ═══════════════════════════════════════════════════════════════════════════════
# 11. IMPLEMENTATION — Transactions & Stored Procedure
# ═══════════════════════════════════════════════════════════════════════════════
slide = base("Implementation — Transactions & Stored Procedure",
             "START TRANSACTION · SAVEPOINT · sp_add_security_check")

code(slide, (
    "-- Stored procedure with validation\n"
    "CREATE PROCEDURE sp_add_security_check(\n"
    "    IN p_passenger_id INT,\n"
    "    IN p_violations   INT, ...)\n"
    "BEGIN\n"
    "    IF NOT EXISTS (\n"
    "        SELECT 1 FROM Passenger\n"
    "        WHERE passenger_id = p_passenger_id) THEN\n"
    "        SIGNAL SQLSTATE '45000'\n"
    "            SET MESSAGE_TEXT = 'Passenger not found';\n"
    "    END IF;\n"
    "    INSERT INTO SecurityCheck (...);\n"
    "    -- trigger fires automatically\n"
    "END\n\n"
    "-- Transaction with SAVEPOINT\n"
    "cursor.execute('START TRANSACTION')\n\n"
    "INSERT Passenger  -- trg_init fires\n"
    "INSERT Passport\n"
    "INSERT Visa\n"
    "CALL sp_add_security_check(...)  -- trg_refresh fires\n\n"
    "cursor.execute('SAVEPOINT flight_insert')\n"
    "try:\n"
    "    INSERT Flight\n"
    "    INSERT TravelHistory  -- trg_travel fires if risky\n"
    "except Error:\n"
    "    cursor.execute(\n"
    "        'ROLLBACK TO SAVEPOINT flight_insert')\n"
    "    # passenger still commits\n\n"
    "connection.commit()"
), 0.33, 1.38, 6.55, 5.9)

tf = card(slide, 7.13, 1.38, 5.87, 2.85, "Stored Procedure", PURPLE)
for t, b, c in [
    ("sp_add_security_check validates the passenger", False, LIGHT),
    ("exists before inserting. If not found, raises", False, LIGHT),
    ("SQLSTATE 45000 with a custom error message.", False, LIGHT),
    ("", False, LIGHT),
    ("Called via cursor.callproc() from Flask:", False, LIGHT),
    ("  • /add  — during new passenger registration", False, LIGHT),
    ("  • /add_check/<id>  — standalone check form", False, LIGHT),
]:
    para(tf, t, size=12, bold=b, color=c)

tf2 = card(slide, 7.13, 4.37, 5.87, 2.91, "Transaction Design", TEAL)
for t, b, c in [
    ("START TRANSACTION — explicit in both /add", False, LIGHT),
    ("and /update routes for full ACID guarantees.", False, LIGHT),
    ("", False, LIGHT),
    ("SAVEPOINT flight_insert — flight creation is", False, LIGHT),
    ("optional; a duplicate flight_number rolls back", False, LIGHT),
    ("only that section. The passenger, passport,", False, LIGHT),
    ("visa, and security check still commit.", False, LIGHT),
    ("", False, LIGHT),
    ("ROLLBACK — outer except catches any failure", False, LIGHT),
    ("and discards the entire transaction.", False, LIGHT),
]:
    para(tf2, t, size=12, bold=b, color=c)


# ═══════════════════════════════════════════════════════════════════════════════
# 12. RESULTS AND DISCUSSION
# ═══════════════════════════════════════════════════════════════════════════════
slide = base("Results and Discussion",
             "Outputs, analysis, and observed behaviour")

panels = [
    ("Risk Scoring Output", BLUE,
     "score = min(V×0.2 + S×0.2 + O×0.2 + R×0.1, 1.0)\n\n"
     "Low     ≤ 0.30 → travel Allowed\n"
     "Medium  ≤ 0.60 → travel Allowed\n"
     "High    ≤ 0.80 → travel Restricted\n"
     "Critical > 0.80 → travel Restricted\n\n"
     "Score updates instantly via trigger on\n"
     "every SecurityCheck or TravelHistory insert.",
     0.33),
    ("Dashboard Statistics", TEAL,
     "v_dashboard_stats returns in one query:\n\n"
     "  • Total passengers registered\n"
     "  • Count with High / Critical rating\n"
     "  • Average risk score across all records\n\n"
     "Top-5 highest-risk passengers displayed\n"
     "on every dashboard load with live scores.",
     4.63),
    ("High-Risk Watchlist", RED,
     "v_high_risk_passengers filters at DB level.\n\n"
     "/alerts page lists all passengers with\n"
     "risk_label IN ('High', 'Critical').\n\n"
     "Travel eligibility shown per passenger:\n"
     "  Allowed  (score < 0.70)\n"
     "  Restricted  (score ≥ 0.70)\n\n"
     "Watchlist updates with no app restart.",
     8.93),
]
for title, color, body, x in panels:
    rect(slide, x, 1.38, 4.08, 4.5, PANEL)
    rect(slide, x, 1.38, 4.08, 0.42, color)
    txt(slide, title, x+.15, 1.44, 3.8, 0.34, size=13, bold=True, color=WHITE)
    txt(slide, body,  x+.15, 1.9,  3.8, 3.82, size=12, color=LIGHT, wrap=True)

# Discussion row
rect(slide, 0.33, 6.02, 12.67, 1.35, PANEL)
txt(slide, "Discussion", 0.5, 6.1, 12.3, 0.38, size=13, bold=True, color=ACCENT)
txt(slide,
    "The trigger-driven pipeline eliminates the possibility of a stale risk score — any insert to SecurityCheck or TravelHistory "
    "immediately updates RiskAssessment in the same transaction. The SAVEPOINT design proves that partial rollback "
    "is achievable without sacrificing the core passenger record. Views decouple query logic from application code, "
    "meaning schema changes only require updating the view definition rather than every Python route.",
    0.5, 6.48, 12.3, 0.78, size=11.5, color=LIGHT, wrap=True)


# ═══════════════════════════════════════════════════════════════════════════════
# 13. CONCLUSION
# ═══════════════════════════════════════════════════════════════════════════════
slide = base("Conclusion")

tf = card(slide, 0.33, 1.38, 12.67, 2.15, "Summary", BLUE)
para(tf,
     "IPRAS demonstrates a fully relational database design for a real-world border security scenario. "
     "All six required SQL features — DDL, DML, joins, views, triggers, and transactions — are implemented "
     "in a coherent, working Flask web application backed by MySQL.",
     size=13, color=LIGHT)
para(tf, "", size=11)
para(tf,
     "The system automatically maintains data integrity and risk accuracy through database-layer automation, "
     "reducing reliance on application code and making correctness guarantees enforceable at the schema level.",
     size=13, color=LIGHT)

achievements = [
    (GREEN,  "✓", "Normalised schema up to 3NF with 8 interlinked tables"),
    (GREEN,  "✓", "Automated risk pipeline — triggers keep scores always current"),
    (GREEN,  "✓", "Views centralise join logic — no duplicated SQL in Python"),
    (GREEN,  "✓", "SAVEPOINT transactions — partial failure handled gracefully"),
    (GREEN,  "✓", "Stored procedure with SQLSTATE error signalling"),
    (GREEN,  "✓", "Full CRUD web interface with live high-risk watchlist"),
]
for i, (color, icon, text) in enumerate(achievements):
    col, row = i%2, i//2
    x = 0.33 + col*6.52
    y = 3.72 + row*0.92
    rect(slide, x, y, 6.25, 0.82, PANEL)
    rect(slide, x, y, 0.07, 0.82, color)
    txt(slide, icon, x+.18, y+.18, 0.4, 0.5, size=18, bold=True, color=color)
    txt(slide, text, x+.65, y+.2,  5.4, 0.5, size=12.5, color=LIGHT)


# ═══════════════════════════════════════════════════════════════════════════════
# 14. FUTURE ENHANCEMENTS
# ═══════════════════════════════════════════════════════════════════════════════
slide = base("Future Enhancements")

enhancements = [
    (ACCENT, "Role-Based Access Control",
     "Introduce Officer and Admin roles with separate MySQL users and GRANT permissions. "
     "Officers log checks; admins manage the RiskCountry list and delete records."),
    (GOLD,   "Stored Procedure for Full Passenger Intake",
     "Wrap the entire add-passenger flow (Passenger + Passport + Visa + SecurityCheck) "
     "in a single stored procedure to further reduce application-layer code."),
    (GREEN,  "Scheduled Risk Expiry",
     "Use a MySQL EVENT (scheduled job) to automatically downgrade risk scores after a "
     "defined period of clean travel history — keeping the watchlist relevant."),
    (PURPLE, "Full-Text Search",
     "Replace LIKE-based name search with MySQL FULLTEXT indexes for faster, "
     "fuzzy-matching passenger lookup across large datasets."),
    (TEAL,   "Audit Log Table",
     "Add an AuditLog table populated by AFTER UPDATE / AFTER DELETE triggers to "
     "record every change with a timestamp and officer ID for compliance."),
    (RED,    "ER Diagram Integration",
     "Generate and embed a live ER diagram from INFORMATION_SCHEMA on the admin "
     "dashboard to give operators a real-time view of the schema."),
]
for i, (color, title, detail) in enumerate(enhancements):
    col, row = i%2, i//2
    x = 0.33 + col*6.52
    y = 1.42 + row*1.95
    rect(slide, x, y, 6.25, 1.85, PANEL)
    rect(slide, x, y, 0.07, 1.85, color)
    txt(slide, title,  x+.22, y+.15, 5.85, 0.42, size=13, bold=True, color=color)
    txt(slide, detail, x+.22, y+.62, 5.85, 1.1,  size=11.5, color=LIGHT, wrap=True)


# ═══════════════════════════════════════════════════════════════════════════════
# 15. REFERENCES
# ═══════════════════════════════════════════════════════════════════════════════
slide = base("References")

refs = [
    ("[1]", "MySQL 8.0 Reference Manual — Triggers, Views, Stored Procedures, Transactions.",
            "Oracle Corporation. https://dev.mysql.com/doc/refman/8.0/en/"),
    ("[2]", "Flask Documentation — Routing, Templates, Request Handling.",
            "Pallets Projects. https://flask.palletsprojects.com/"),
    ("[3]", "mysql-connector-python — Python driver for MySQL, callproc() API.",
            "Oracle Corporation. https://dev.mysql.com/doc/connector-python/en/"),
    ("[4]", "Bootstrap 5 — Frontend component library used for the web interface.",
            "The Bootstrap Authors. https://getbootstrap.com/"),
    ("[5]", "Faker — Python library for generating realistic seed data.",
            "joke2k. https://faker.readthedocs.io/"),
    ("[6]", "Ramakrishnan, R. & Gehrke, J. — Database Management Systems, 3rd ed.",
            "McGraw-Hill, 2003. (Schema design and normalization theory)"),
    ("[7]", "python-pptx — Python library for creating PowerPoint presentations.",
            "Steve Canny. https://python-pptx.readthedocs.io/"),
]

for i, (num, title, source) in enumerate(refs):
    y = 1.42 + i * 0.77
    rect(slide, 0.33, y, 12.67, 0.7, PANEL)
    txt(slide, num,    0.48, y+.15, 0.5,  0.42, size=12.5, bold=True, color=ACCENT)
    txt(slide, title,  1.02, y+.05, 11.7, 0.32, size=12.5, bold=False, color=WHITE)
    txt(slide, source, 1.02, y+.38, 11.7, 0.26, size=10.5, italic=True, color=MUTED)


# ── Save ──────────────────────────────────────────────────────────────────────
out = "IPRAS_Presentation.pptx"
prs.save(out)
print(f"Saved: {out}  ({len(prs.slides)} slides)")
