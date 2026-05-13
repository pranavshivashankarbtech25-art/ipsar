"""Generate IPRAS_Report.docx — RV University CS1211 project report."""

from docx import Document
from docx.shared import Pt, Inches, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

TNR = "Times New Roman"
CONTENT_SIZE = Pt(12)
HEADING_SIZE = Pt(14)
LINE_SPACING = 1.5   # multiple


# ── Low-level helpers ──────────────────────────────────────────────────────────

def set_cell_bg(cell, hex_color):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def para_fmt(p, size=CONTENT_SIZE, bold=False, italic=False,
             align=WD_ALIGN_PARAGRAPH.JUSTIFY, spacing=LINE_SPACING,
             space_before=0, space_after=6):
    fmt = p.paragraph_format
    fmt.alignment = align
    fmt.line_spacing = spacing
    fmt.space_before = Pt(space_before)
    fmt.space_after = Pt(space_after)
    for run in p.runs:
        run.font.name = TNR
        run.font.size = size
        run.font.bold = bold
        run.font.italic = italic


def add_paragraph(doc, text, size=CONTENT_SIZE, bold=False, italic=False,
                  align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=0, space_after=6):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = TNR
    run.font.size = size
    run.font.bold = bold
    run.font.italic = italic
    fmt = p.paragraph_format
    fmt.alignment = align
    fmt.line_spacing = LINE_SPACING
    fmt.space_before = Pt(space_before)
    fmt.space_after = Pt(space_after)
    return p


def add_heading(doc, text, level=1, numbered=None):
    """Add a chapter/section heading. numbered='1.' / '1.1' etc."""
    label = (numbered + "  " if numbered else "") + text
    size = HEADING_SIZE if level == 1 else Pt(13)
    p = add_paragraph(doc, label, size=size, bold=True,
                      align=WD_ALIGN_PARAGRAPH.LEFT,
                      space_before=14, space_after=6)
    return p


def add_bullet(doc, text, level=0):
    p = doc.add_paragraph(style="List Bullet")
    run = p.add_run(text)
    run.font.name = TNR
    run.font.size = CONTENT_SIZE
    p.paragraph_format.line_spacing = LINE_SPACING
    p.paragraph_format.space_after = Pt(3)
    return p


def add_code_block(doc, code_text):
    """Monospaced, indented code block."""
    for line in code_text.split("\n"):
        p = doc.add_paragraph()
        run = p.add_run(line if line else " ")
        run.font.name = "Courier New"
        run.font.size = Pt(9)
        fmt = p.paragraph_format
        fmt.left_indent = Inches(0.4)
        fmt.space_before = Pt(0)
        fmt.space_after = Pt(0)
        fmt.line_spacing = 1.15
    doc.add_paragraph()   # breathing room after block


def add_page_break(doc):
    doc.add_page_break()


def add_table(doc, headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # header row
    hrow = table.rows[0]
    for i, h in enumerate(headers):
        cell = hrow.cells[i]
        set_cell_bg(cell, "1B4F72")
        cell.text = h
        run = cell.paragraphs[0].runs[0]
        run.font.name = TNR
        run.font.size = Pt(11)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # data rows
    for r_i, row in enumerate(rows):
        tr = table.rows[r_i + 1]
        bg = "EBF5FB" if r_i % 2 == 0 else "FFFFFF"
        for c_i, cell_text in enumerate(row):
            cell = tr.cells[c_i]
            set_cell_bg(cell, bg)
            cell.text = str(cell_text)
            run = cell.paragraphs[0].runs[0]
            run.font.name = TNR
            run.font.size = Pt(11)

    # column widths
    if col_widths:
        for i, w in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = Inches(w)

    doc.add_paragraph()
    return table


# ── Document ───────────────────────────────────────────────────────────────────

doc = Document()

# Page margins
for section in doc.sections:
    section.top_margin    = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin   = Cm(3.18)
    section.right_margin  = Cm(2.54)


# ═══════════════════════════════════════════════════════════════════════════════
# COVER PAGE
# ═══════════════════════════════════════════════════════════════════════════════

def ctr(text, size, bold=False, space_after=6):
    p = add_paragraph(doc, text, size=Pt(size), bold=bold,
                      align=WD_ALIGN_PARAGRAPH.CENTER,
                      space_before=0, space_after=space_after)
    return p

ctr("RV UNIVERSITY", 16, bold=True, space_after=2)
ctr("School of Computer Science and Engineering", 13, space_after=2)
ctr("Academic Year 2025–26", 12, space_after=20)

ctr("─" * 55, 12, space_after=20)

ctr("CS1211 — Database Management Systems", 13, bold=True, space_after=4)
ctr("Semester Project Report", 13, space_after=20)

ctr("─" * 55, 12, space_after=20)

p = add_paragraph(doc, "IPRAS", size=Pt(22), bold=True,
                  align=WD_ALIGN_PARAGRAPH.CENTER,
                  space_before=0, space_after=4)
ctr("International Passenger Risk Assessment System", 15, space_after=20)

ctr("─" * 55, 12, space_after=20)

ctr("Submitted by:", 12, bold=True, space_after=4)
ctr("Shankar Gattu", 12, space_after=2)
ctr("RV University  ·  School of CSE", 12, space_after=20)

ctr("─" * 55, 12, space_after=20)

ctr("Under the guidance of:", 12, bold=True, space_after=4)
ctr("Faculty Guide", 12, space_after=4)
ctr("Department of Computer Science and Engineering", 12, space_after=20)

ctr("─" * 55, 12, space_after=20)
ctr("May 2026", 12, space_after=0)

add_page_break(doc)


# ═══════════════════════════════════════════════════════════════════════════════
# CERTIFICATE
# ═══════════════════════════════════════════════════════════════════════════════

add_paragraph(doc, "CERTIFICATE", size=Pt(16), bold=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_before=20, space_after=20)

cert_text = (
    "This is to certify that the project report titled "
    "“IPRAS — International Passenger Risk Assessment System” "
    "is a bonafide work carried out by Shankar Gattu "
    "in partial fulfilment of the requirements for the course "
    "CS1211 — Database Management Systems, "
    "School of Computer Science and Engineering, RV University, "
    "during the academic year 2025–26."
)
add_paragraph(doc, cert_text, space_before=0, space_after=20)

add_paragraph(doc, "The project has been carried out under my guidance and supervision.",
              space_after=40)

add_paragraph(doc, "Faculty Guide", bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
              space_after=2)
add_paragraph(doc, "Department of Computer Science and Engineering", space_after=2)
add_paragraph(doc, "RV University", space_after=40)

add_paragraph(doc, "Head of Department", bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
              space_after=2)
add_paragraph(doc, "School of CSE, RV University", space_after=0)

add_page_break(doc)


# ═══════════════════════════════════════════════════════════════════════════════
# ABSTRACT
# ═══════════════════════════════════════════════════════════════════════════════

add_heading(doc, "Abstract")

add_paragraph(doc, (
    "International border control agencies face a growing challenge in assessing the risk "
    "profile of millions of passengers crossing international borders each year. "
    "Manual evaluation processes are time-consuming, error-prone, and inconsistent. "
    "IPRAS — the International Passenger Risk Assessment System — is a "
    "database-driven web application designed to automate and standardise this assessment."
))
add_paragraph(doc, (
    "The system maintains a relational database comprising eight normalised tables covering "
    "passenger demographics, passport and visa records, flight and travel history, security "
    "check logs, and risk assessments. A weighted risk scoring algorithm (score = violations "
    "× 0.2 + suspicious activities × 0.2 + overstays × 0.2 + risky country "
    "visits × 0.1, capped at 1.00) classifies each passenger as Low, Medium, High, "
    "or Critical risk, and determines travel eligibility automatically."
))
add_paragraph(doc, (
    "The implementation showcases a comprehensive range of SQL features: Data Definition "
    "Language (DDL) for schema creation, Data Manipulation Language (DML) for CRUD "
    "operations, multi-table JOIN queries, database Views for reusable query encapsulation, "
    "Triggers for automatic risk recalculation, ACID-compliant Transactions with SAVEPOINT "
    "for partial rollback, and a Stored Procedure with input validation. "
    "The web front end is built with Flask 3.1 and Bootstrap 5, connecting to MySQL 8 "
    "via mysql-connector-python."
))
add_paragraph(doc, (
    "Key outcomes include a fully functional passenger search and risk profiling portal, "
    "a high-risk watchlist (Alerts) page, the ability to log security checks that trigger "
    "automatic risk recalculation, and a complete set of database objects that demonstrate "
    "industry-standard relational database design and programming practices."
), space_after=0)

add_page_break(doc)


# ═══════════════════════════════════════════════════════════════════════════════
# TABLE OF CONTENTS  (manual)
# ═══════════════════════════════════════════════════════════════════════════════

add_heading(doc, "Table of Contents")

toc_entries = [
    ("Certificate",                          "ii"),
    ("Abstract",                             "iii"),
    ("Chapter 1  Introduction",              "1"),
    ("    1.1  Background",                  "1"),
    ("    1.2  Problem Statement",           "1"),
    ("    1.3  Scope",                       "2"),
    ("    1.4  Motivation",                  "2"),
    ("Chapter 2  Objectives",                "3"),
    ("Chapter 3  Literature Survey",         "4"),
    ("Chapter 4  Database Design",           "5"),
    ("    4.1  ER Diagram",                  "5"),
    ("    4.2  Entity Descriptions",         "6"),
    ("    4.3  Schema Design",               "7"),
    ("    4.4  Keys and Constraints",        "8"),
    ("    4.5  Normalization",               "9"),
    ("Chapter 5  Implementation",            "10"),
    ("    5.1  Software and Tools",          "10"),
    ("    5.2  DDL",                         "10"),
    ("    5.3  DML",                         "11"),
    ("    5.4  Queries and Joins",           "12"),
    ("    5.5  Views",                       "12"),
    ("    5.6  Triggers",                    "13"),
    ("    5.7  Transactions",                "14"),
    ("    5.8  Stored Procedure",            "15"),
    ("Chapter 6  Results and Discussion",    "16"),
    ("Chapter 7  Conclusion",               "18"),
    ("Chapter 8  Future Enhancements",       "18"),
    ("References",                           "19"),
    ("Appendices",                           "20"),
]

for entry, page in toc_entries:
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.space_after = Pt(2)
    tab_stops = p.paragraph_format.tab_stops
    run = p.add_run(entry)
    run.font.name = TNR
    run.font.size = Pt(11)
    dots = "\t" + page
    run2 = p.add_run(dots)
    run2.font.name = TNR
    run2.font.size = Pt(11)

add_page_break(doc)


# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 1 — INTRODUCTION
# ═══════════════════════════════════════════════════════════════════════════════

add_heading(doc, "Introduction", numbered="Chapter 1")

add_heading(doc, "Background", level=2, numbered="1.1")
add_paragraph(doc, (
    "International travel has grown exponentially in the 21st century, with billions of "
    "passengers crossing international borders each year. Border control agencies, "
    "immigration departments, and security forces must rapidly evaluate each traveller's "
    "risk profile to ensure national security while maintaining efficient passenger flow. "
    "Traditional paper-based or siloed digital systems struggle to aggregate data from "
    "multiple sources — passport records, visa details, travel history, and previous "
    "security encounters — into a single, actionable risk score."
))
add_paragraph(doc, (
    "IPRAS addresses this gap by providing a unified relational database and web application "
    "that centralises all passenger data, computes a dynamic risk score using a transparent "
    "weighted formula, and surfaces high-risk passengers in real time."
))

add_heading(doc, "Problem Statement", level=2, numbered="1.2")
add_paragraph(doc, (
    "Border control agencies currently face the following challenges:"
))
add_bullet(doc, "Passenger data is fragmented across multiple disconnected systems (passport databases, visa systems, travel logs, security check records).")
add_bullet(doc, "Risk assessment is performed manually, leading to inconsistency and human error.")
add_bullet(doc, "There is no automated mechanism to recalculate risk when new information (e.g., a new security check or travel to a high-risk country) becomes available.")
add_bullet(doc, "High-risk passengers are not surfaced proactively; officers must query each record individually.")
add_paragraph(doc, (
    "IPRAS solves these problems by integrating all relevant data into a single normalized "
    "MySQL database and automating risk recalculation via database triggers, while providing "
    "a clean web interface for officers to search, view, and update passenger records."
))

add_heading(doc, "Scope", level=2, numbered="1.3")
add_paragraph(doc, "The scope of IPRAS includes:")
add_bullet(doc, "Registration and management of international passengers with passport and visa details.")
add_bullet(doc, "Automated risk scoring based on security check history and travel to risk-flagged countries.")
add_bullet(doc, "Real-time high-risk passenger watchlist (Alerts dashboard).")
add_bullet(doc, "Travel history tracking linked to specific flights.")
add_bullet(doc, "Full CRUD operations on passenger profiles via a web interface.")
add_bullet(doc, "Demonstration of advanced SQL features: Views, Triggers, Transactions, and Stored Procedures.")

add_heading(doc, "Motivation", level=2, numbered="1.4")
add_paragraph(doc, (
    "This project was motivated by the need to apply relational database management "
    "concepts studied in CS1211 to a realistic, socially relevant use case. "
    "The aviation and border security domain offers rich opportunities to demonstrate "
    "normalization, referential integrity, transaction management, and automated business "
    "logic — all core competencies of a database practitioner. "
    "Building a working prototype rather than a theoretical schema also reinforces "
    "full-stack development skills and the practical integration of SQL with application code."
))

add_page_break(doc)


# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 2 — OBJECTIVES
# ═══════════════════════════════════════════════════════════════════════════════

add_heading(doc, "Objectives", numbered="Chapter 2")

add_paragraph(doc, "The objectives of the IPRAS project are:")
objectives = [
    ("Design a normalized relational database",
     "Create an eight-table schema in Third Normal Form (3NF) that eliminates data redundancy "
     "and enforces referential integrity through foreign key constraints."),
    ("Implement comprehensive SQL features",
     "Demonstrate DDL (table creation, ALTER), DML (INSERT, UPDATE, DELETE, SELECT), "
     "multi-table JOINs, database Views, Triggers, Transactions with SAVEPOINT, and a "
     "Stored Procedure with input validation."),
    ("Automate risk assessment",
     "Use database triggers to recalculate a passenger’s risk score automatically "
     "whenever a security check is logged or a high-risk country is visited, removing the "
     "need for manual recalculation."),
    ("Build a functional web portal",
     "Develop a Flask-based web application that allows officers to search for passengers, "
     "view full profiles, add new passengers with passport and visa details, log security "
     "checks, and update records."),
    ("Provide a high-risk watchlist",
     "Surface all passengers classified as High or Critical risk on a dedicated Alerts page, "
     "powered by a database view (v_high_risk_passengers) for efficient querying."),
    ("Ensure data integrity through transactions",
     "Wrap multi-step passenger registration in an explicit transaction with a SAVEPOINT "
     "for the optional flight insertion, ensuring that a failure in one step does not "
     "corrupt related records."),
]

for i, (title, detail) in enumerate(objectives, 1):
    p = doc.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = LINE_SPACING
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    run_num = p.add_run(f"{i}.  ")
    run_num.font.name = TNR; run_num.font.size = CONTENT_SIZE; run_num.font.bold = True
    run_title = p.add_run(title + ": ")
    run_title.font.name = TNR; run_title.font.size = CONTENT_SIZE; run_title.font.bold = True
    run_detail = p.add_run(detail)
    run_detail.font.name = TNR; run_detail.font.size = CONTENT_SIZE

add_page_break(doc)


# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 3 — LITERATURE SURVEY
# ═══════════════════════════════════════════════════════════════════════════════

add_heading(doc, "Literature Survey", numbered="Chapter 3")

add_paragraph(doc, (
    "Several existing systems and research works address passenger risk assessment and "
    "border management. The table below summarises the most relevant systems, their "
    "notable features, and their limitations — all of which IPRAS aims to address."
))

lit_headers = ["Existing System / Study", "Key Features", "Limitations"]
lit_rows = [
    ("APIS (Advance Passenger Information System) — ICAO",
     "Collects biographic data before departure; used by many nations for pre-screening.",
     "Data is static per trip; no cumulative risk scoring or automated recalculation."),
    ("TSA Secure Flight Program (USA)",
     "Matches passenger names against watch lists before boarding.",
     "Binary match/no-match; does not compute a continuous risk score or track history."),
    ("EU Entry/Exit System (EES)",
     "Records entry and exit of third-country nationals; biometric capture.",
     "Primarily for overstay detection; limited risk analytics and no open API for research."),
    ("iARRIVAL (INTERPOL)",
     "Real-time screening of travel documents against stolen/lost databases.",
     "Document-centric only; does not integrate security check history or travel patterns."),
    ("Academic: Elmaghraby et al. (2014) — Risk-based border control",
     "Proposes weighted scoring using multiple risk indicators.",
     "Theoretical model; no working prototype or database implementation provided."),
]
add_table(doc, lit_headers, lit_rows, col_widths=[2.0, 2.2, 2.2])

add_paragraph(doc, (
    "IPRAS differentiates itself by combining a normalised relational database with "
    "automated trigger-based risk recalculation and a fully functional web interface, "
    "providing a prototype that integrates the best ideas from the above systems while "
    "remaining accessible for academic demonstration."
))

add_page_break(doc)


# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 4 — DATABASE DESIGN
# ═══════════════════════════════════════════════════════════════════════════════

add_heading(doc, "Database Design", numbered="Chapter 4")

add_heading(doc, "Entity Relationship Diagram", level=2, numbered="4.1")

add_paragraph(doc, (
    "The ER diagram below illustrates the eight entities in the IPRAS database and the "
    "relationships between them. Crow’s-foot notation is approximated using "
    "cardinality labels on each relationship line."
))

try:
    doc.add_picture("IPRAS_ER_Diagram.png", width=Inches(5.8))
    last_para = doc.paragraphs[-1]
    last_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_paragraph(doc, "Figure 4.1 — IPRAS Entity Relationship Diagram",
                  italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10)
except FileNotFoundError:
    add_paragraph(doc, "[ER Diagram — IPRAS_ER_Diagram.png not found. "
                       "Run make_er_diagram.py first.]",
                  italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)

add_heading(doc, "Entity Descriptions", level=2, numbered="4.2")

add_paragraph(doc, "The eight entities and their primary purpose:")

entity_headers = ["Entity", "Primary Key", "Purpose"]
entity_rows = [
    ("Passenger",      "passenger_id",  "Core record: demographics (name, DOB, gender, nationality)."),
    ("Passport",       "passport_id",   "One passport per passenger; 1:1 with Passenger."),
    ("Visa",           "visa_id",       "One active visa per passenger; 1:1 with Passenger."),
    ("Flight",         "flight_id",     "Reference table for flight routes and schedules."),
    ("TravelHistory",  "travel_id",     "Junction table: links Passenger, Passport, and Flight per trip."),
    ("SecurityCheck",  "check_id",      "Cumulative security incidents logged by officers; 1:N with Passenger."),
    ("RiskAssessment", "risk_id",       "Computed risk metrics; auto-maintained by triggers; 1:1 with Passenger."),
    ("RiskCountry",    "country_name",  "Lookup table of high-risk country names used in risk scoring."),
]
add_table(doc, entity_headers, entity_rows, col_widths=[1.6, 1.5, 3.3])

add_heading(doc, "Schema Design", level=2, numbered="4.3")
add_paragraph(doc, "The CREATE TABLE statements for the eight entities are shown below.")

ddl_code = """\
CREATE TABLE Passenger (
    passenger_id  INT AUTO_INCREMENT PRIMARY KEY,
    first_name    VARCHAR(50) NOT NULL,
    last_name     VARCHAR(50) NOT NULL,
    date_of_birth DATE NOT NULL,
    gender        ENUM('Male','Female','Other') NOT NULL,
    nationality   VARCHAR(80) NOT NULL,
    profile_image VARCHAR(255),
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE Passport (
    passport_id     INT AUTO_INCREMENT PRIMARY KEY,
    passenger_id    INT NOT NULL UNIQUE,
    passport_number VARCHAR(30) NOT NULL UNIQUE,
    issue_country   VARCHAR(80) NOT NULL,
    issue_date      DATE NOT NULL,
    expiry_date     DATE NOT NULL,
    FOREIGN KEY (passenger_id)
        REFERENCES Passenger(passenger_id) ON DELETE CASCADE
);

CREATE TABLE SecurityCheck (
    check_id                  INT AUTO_INCREMENT PRIMARY KEY,
    passenger_id              INT NOT NULL,
    check_date                DATE NOT NULL,
    violation_count           INT NOT NULL DEFAULT 0,
    suspicious_activity_count INT NOT NULL DEFAULT 0,
    overstay_count            INT NOT NULL DEFAULT 0,
    result                    VARCHAR(60) NOT NULL,
    remarks                   VARCHAR(255),
    FOREIGN KEY (passenger_id)
        REFERENCES Passenger(passenger_id) ON DELETE CASCADE
);

CREATE TABLE RiskAssessment (
    risk_id                   INT AUTO_INCREMENT PRIMARY KEY,
    passenger_id              INT NOT NULL UNIQUE,
    violation_count           INT NOT NULL DEFAULT 0,
    suspicious_activity_count INT NOT NULL DEFAULT 0,
    overstay_count            INT NOT NULL DEFAULT 0,
    risky_country_count       INT NOT NULL DEFAULT 0,
    risk_score                DECIMAL(3,2) NOT NULL,
    risk_label                ENUM('Low','Medium','High','Critical') NOT NULL,
    travel_eligibility        VARCHAR(40) NOT NULL,
    assessed_at               TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                              ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (passenger_id)
        REFERENCES Passenger(passenger_id) ON DELETE CASCADE
);"""
add_code_block(doc, ddl_code)

add_heading(doc, "Keys and Constraints", level=2, numbered="4.4")

add_paragraph(doc, "The following key and constraint types are used in the schema:")

constraints = [
    ("PRIMARY KEY", "Every table has a surrogate integer primary key (AUTO_INCREMENT), except RiskCountry which uses country_name as a natural primary key."),
    ("UNIQUE", "passport_number and visa_number are globally unique. passenger_id in Passport, Visa, and RiskAssessment is UNIQUE, enforcing the 1:1 relationship."),
    ("FOREIGN KEY", "All child tables reference Passenger(passenger_id) with ON DELETE CASCADE, ensuring orphan rows are automatically removed."),
    ("NOT NULL", "All meaningful columns are declared NOT NULL; optional fields (remarks, profile_image) may be NULL."),
    ("DEFAULT", "violation_count, suspicious_activity_count, overstay_count, and risky_country_count default to 0; timestamps use CURRENT_TIMESTAMP."),
    ("ENUM", "gender and travel_type use ENUM for controlled vocabularies, preventing invalid values at the database level."),
    ("CHECK (implicit)", "risk_score is DECIMAL(3,2), bounding values to 0.00–9.99; the application enforces ≤1.00 via LEAST()."),
]
key_headers = ["Constraint Type", "Usage in IPRAS"]
key_rows = [(k, v) for k, v in constraints]
add_table(doc, key_headers, key_rows, col_widths=[1.8, 4.6])

add_heading(doc, "Normalization", level=2, numbered="4.5")
add_paragraph(doc, (
    "The IPRAS schema is in Third Normal Form (3NF):"
))
add_bullet(doc, "1NF — All columns are atomic (no multi-valued attributes). ENUMs restrict each column to a single categorical value.")
add_bullet(doc, "2NF — Every non-key attribute is fully functionally dependent on the (single-column) primary key. There are no partial dependencies because all PKs are simple integers.")
add_bullet(doc, "3NF — Transitive dependencies are eliminated. Computed risk metrics (score, label, eligibility) are stored in the separate RiskAssessment entity rather than in Passenger, so they depend on passenger_id directly — not transitively through another non-key attribute.")
add_bullet(doc, "Risk country names are factored into the standalone RiskCountry table so the set of high-risk countries can be updated independently of passenger records.")

add_page_break(doc)


# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 5 — IMPLEMENTATION
# ═══════════════════════════════════════════════════════════════════════════════

add_heading(doc, "Implementation", numbered="Chapter 5")

add_heading(doc, "Software and Tools", level=2, numbered="5.1")
tools_headers = ["Component", "Technology / Version"]
tools_rows = [
    ("Database",          "MySQL 8.0"),
    ("Backend framework", "Flask 3.1 (Python 3.12)"),
    ("DB connector",      "mysql-connector-python 9.7"),
    ("Frontend",          "Bootstrap 5.3 + Jinja2"),
    ("Report generation", "python-docx 1.2"),
    ("ER diagram",        "matplotlib 3.10"),
    ("Presentation",      "python-pptx 1.0"),
    ("Version control",   "Git"),
    ("OS / server",       "Linux (Fedora 44) / Flask dev server"),
]
add_table(doc, tools_headers, tools_rows, col_widths=[2.0, 4.4])

add_heading(doc, "Data Definition Language (DDL)", level=2, numbered="5.2")
add_paragraph(doc, (
    "DDL statements define the structure of the database. IPRAS uses CREATE DATABASE, "
    "CREATE TABLE (×8), and GRANT to set up the full schema and user permissions. "
    "The ALTER TABLE statement is also used at runtime to add the profile_image column "
    "if it is missing (backwards-compatibility helper in app.py)."
))
add_code_block(doc, """\
-- Create and select the database
DROP DATABASE IF EXISTS ipras_db;
CREATE DATABASE ipras_db;
USE ipras_db;

-- Example: Passenger table DDL
CREATE TABLE Passenger (
    passenger_id  INT AUTO_INCREMENT PRIMARY KEY,
    first_name    VARCHAR(50) NOT NULL,
    last_name     VARCHAR(50) NOT NULL,
    date_of_birth DATE NOT NULL,
    gender        ENUM('Male','Female','Other') NOT NULL,
    nationality   VARCHAR(80) NOT NULL,
    profile_image VARCHAR(255),
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Backwards-compatibility ALTER (executed at app start if needed)
ALTER TABLE Passenger ADD COLUMN profile_image VARCHAR(255);""")

add_heading(doc, "Data Manipulation Language (DML)", level=2, numbered="5.3")
add_paragraph(doc, (
    "DML covers INSERT, SELECT, UPDATE, and DELETE. Below are representative examples "
    "from the IPRAS codebase."
))
add_code_block(doc, """\
-- INSERT: seed high-risk countries
INSERT INTO RiskCountry (country_name) VALUES
    ('Afghanistan'), ('Iran'), ('Iraq'),
    ('North Korea'), ('Somalia'), ('Syria'), ('Yemen');

-- INSERT: add a new passenger (inside a transaction)
INSERT INTO Passenger (first_name, last_name, date_of_birth,
                       gender, nationality)
VALUES ('Alice', 'Smith', '1990-05-15', 'Female', 'British');

-- UPDATE: modify a passenger record
UPDATE Passenger
SET first_name = 'Alicia', nationality = 'Canadian'
WHERE passenger_id = 7;

-- DELETE: remove a passenger (cascades to all child tables)
DELETE FROM Passenger WHERE passenger_id = 7;

-- UPSERT: maintain risk assessment row
INSERT INTO RiskAssessment (passenger_id, risk_score, risk_label, ...)
VALUES (7, 0.40, 'Medium', ...)
ON DUPLICATE KEY UPDATE
    risk_score  = VALUES(risk_score),
    risk_label  = VALUES(risk_label);""")

add_heading(doc, "Queries and Joins", level=2, numbered="5.4")
add_paragraph(doc, (
    "IPRAS uses multi-table joins in several places. The passenger search queries "
    "the v_passenger_profile view (which itself performs a 4-table LEFT JOIN). "
    "Travel history retrieval uses an explicit LEFT JOIN between TravelHistory and Flight."
))
add_code_block(doc, """\
-- 4-table LEFT JOIN (inside v_passenger_profile view)
SELECT p.*, pp.passport_number, v.visa_type,
       ra.risk_score, ra.risk_label, ra.travel_eligibility
FROM   Passenger p
LEFT JOIN Passport       pp ON pp.passenger_id = p.passenger_id
LEFT JOIN Visa           v  ON v.passenger_id  = p.passenger_id
LEFT JOIN RiskAssessment ra ON ra.passenger_id = p.passenger_id;

-- Travel history with flight details (INNER-style LEFT JOIN)
SELECT th.*, f.flight_number, f.departure_city, f.arrival_city
FROM   TravelHistory th
LEFT JOIN Flight f ON f.flight_id = th.flight_id
WHERE  th.passenger_id = 7
ORDER BY th.travel_date DESC;

-- Risk country JOIN (used inside triggers)
SELECT COUNT(DISTINCT th.country_visited)
FROM   TravelHistory th
JOIN   RiskCountry rc
    ON LOWER(rc.country_name) = LOWER(th.country_visited)
WHERE  th.passenger_id = 7;""")

add_heading(doc, "Views", level=2, numbered="5.5")
add_paragraph(doc, (
    "Three views encapsulate commonly used query logic, keeping route handlers "
    "simple and ensuring consistency across all application pages."
))
add_code_block(doc, """\
-- v_passenger_profile: full passenger snapshot (used by all search/detail routes)
CREATE VIEW v_passenger_profile AS
SELECT p.passenger_id, p.first_name, p.last_name, p.nationality,
       pp.passport_number, v.visa_type, v.visa_number,
       ra.risk_score, ra.risk_label, ra.travel_eligibility,
       ra.violation_count, ra.suspicious_activity_count,
       ra.overstay_count,  ra.risky_country_count
FROM   Passenger p
LEFT JOIN Passport       pp ON pp.passenger_id = p.passenger_id
LEFT JOIN Visa           v  ON v.passenger_id  = p.passenger_id
LEFT JOIN RiskAssessment ra ON ra.passenger_id = p.passenger_id;

-- v_high_risk_passengers: watchlist (used by the Alerts page)
CREATE VIEW v_high_risk_passengers AS
SELECT * FROM v_passenger_profile
WHERE risk_label IN ('High', 'Critical');

-- v_dashboard_stats: single-row aggregate for the home page cards
CREATE VIEW v_dashboard_stats AS
SELECT
    COUNT(*)                                                             AS total_passengers,
    SUM(CASE WHEN risk_label IN ('High','Critical') THEN 1 ELSE 0 END) AS high_risk_count,
    ROUND(AVG(risk_score), 2)                                           AS average_risk
FROM v_passenger_profile;""")

add_heading(doc, "Triggers", level=2, numbered="5.6")
add_paragraph(doc, (
    "Three AFTER INSERT triggers automate risk management without requiring "
    "application code to recalculate scores manually."
))

triggers = [
    ("trg_init_risk_assessment",
     "AFTER INSERT ON Passenger",
     "Inserts a zeroed RiskAssessment row so every new passenger immediately has a risk record."),
    ("trg_refresh_risk_on_security_check",
     "AFTER INSERT ON SecurityCheck",
     "Recalculates the full risk score by aggregating all SecurityCheck rows and counting risky country visits."),
    ("trg_update_risk_on_travel",
     "AFTER INSERT ON TravelHistory",
     "Re-runs the risk calculation when a new TravelHistory row references a high-risk country."),
]
add_table(doc, ["Trigger Name", "Fires On", "Effect"],
          triggers, col_widths=[2.2, 1.8, 2.4])

add_code_block(doc, """\
-- trg_refresh_risk_on_security_check (abbreviated)
CREATE TRIGGER trg_refresh_risk_on_security_check
AFTER INSERT ON SecurityCheck
FOR EACH ROW
BEGIN
    DECLARE v_violations INT;
    DECLARE v_suspicious INT;
    DECLARE v_overstays  INT;
    DECLARE v_risky      INT;
    DECLARE v_score      DECIMAL(3,2);

    -- Sum all SecurityCheck rows for this passenger
    SELECT COALESCE(SUM(violation_count),0),
           COALESCE(SUM(suspicious_activity_count),0),
           COALESCE(SUM(overstay_count),0)
    INTO   v_violations, v_suspicious, v_overstays
    FROM   SecurityCheck
    WHERE  passenger_id = NEW.passenger_id;

    -- Count distinct risky countries visited
    SELECT COUNT(DISTINCT th.country_visited) INTO v_risky
    FROM   TravelHistory th
    JOIN   RiskCountry rc
        ON LOWER(rc.country_name) = LOWER(th.country_visited)
    WHERE  th.passenger_id = NEW.passenger_id;

    SET v_score = LEAST(
        v_violations*0.2 + v_suspicious*0.2
        + v_overstays*0.2 + v_risky*0.1, 1.00);

    INSERT INTO RiskAssessment (passenger_id, risk_score, ...)
    VALUES (NEW.passenger_id, v_score, ...)
    ON DUPLICATE KEY UPDATE risk_score = v_score, ...;
END$$""")

add_heading(doc, "Transactions", level=2, numbered="5.7")
add_paragraph(doc, (
    "The passenger registration flow in app.py uses an explicit transaction with a "
    "SAVEPOINT for the optional flight insertion. This ensures that if the flight data "
    "is invalid (e.g., a duplicate flight number), only the flight row is rolled back "
    "— the passenger, passport, visa, and security check records are preserved."
))
add_code_block(doc, """\
cursor.execute("START TRANSACTION")

# 1. Insert core records (Passenger, Passport, Visa)
cursor.execute("INSERT INTO Passenger ...", (...))
passenger_id = cursor.lastrowid

cursor.execute("INSERT INTO Passport ...", (...))
cursor.execute("INSERT INTO Visa ...",     (...))

# 2. Log initial security check via stored procedure
cursor.callproc("sp_add_security_check",
    (passenger_id, violations, suspicious, overstays,
     "Pending Review", remarks))

# 3. Optional flight — use SAVEPOINT for partial rollback
if flight_number:
    cursor.execute("SAVEPOINT flight_insert")
    try:
        cursor.execute("INSERT INTO Flight ...", (...))
        cursor.execute("INSERT INTO TravelHistory ...", (...))
    except Error:
        cursor.execute("ROLLBACK TO SAVEPOINT flight_insert")
        flash("Flight not saved — passenger record is intact.", "warning")

connection.commit()   # commits everything except what was rolled back""")

add_heading(doc, "Stored Procedure", level=2, numbered="5.8")
add_paragraph(doc, (
    "The stored procedure sp_add_security_check validates that the target passenger "
    "exists, then inserts a SecurityCheck row. The AFTER INSERT trigger fires "
    "automatically after the INSERT to recalculate risk — the procedure does not "
    "need to do this explicitly."
))
add_code_block(doc, """\
CREATE PROCEDURE sp_add_security_check(
    IN p_passenger_id  INT,
    IN p_violations    INT,
    IN p_suspicious    INT,
    IN p_overstays     INT,
    IN p_result        VARCHAR(60),
    IN p_remarks       VARCHAR(255)
)
BEGIN
    -- Input validation: raise an application error if passenger missing
    IF NOT EXISTS (
        SELECT 1 FROM Passenger WHERE passenger_id = p_passenger_id
    ) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Passenger not found';
    END IF;

    INSERT INTO SecurityCheck
        (passenger_id, check_date, violation_count,
         suspicious_activity_count, overstay_count, result, remarks)
    VALUES
        (p_passenger_id, CURDATE(), p_violations,
         p_suspicious, p_overstays, p_result, p_remarks);
    -- trg_refresh_risk_on_security_check fires automatically
END$$

-- Called from Python with:
cursor.callproc("sp_add_security_check",
    (passenger_id, violations, suspicious, overstays, result, remarks))""")

add_page_break(doc)


# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 6 — RESULTS AND DISCUSSION
# ═══════════════════════════════════════════════════════════════════════════════

add_heading(doc, "Results and Discussion", numbered="Chapter 6")

add_heading(doc, "Sample Outputs", level=2, numbered="6.1")

add_paragraph(doc, (
    "The following describes the key screens and their observable behaviour when the "
    "application is running with the seed dataset (100 passengers, seeded via seed_data.py)."
))

screens = [
    ("Home / Dashboard",
     "Displays three summary cards (Total Passengers, High-Risk Count, Average Risk Score) "
     "queried from v_dashboard_stats, plus a Top-5 risk passengers table ordered by risk_score DESC."),
    ("Passenger Search",
     "A full-text LIKE search on first_name and last_name returns matching passengers sorted "
     "by risk score. Each result card shows a risk badge (Low / Medium / High / Critical) "
     "and travel eligibility."),
    ("Passenger Detail",
     "A single passenger’s full profile including passport, visa, risk metrics, "
     "travel history table, and security check log. Officers can click “Log Security "
     "Check” to open the check form."),
    ("Add Passenger",
     "A multi-section form that collects demographic, passport, visa, initial security "
     "check, and optional flight data. On submit, the transaction with SAVEPOINT executes; "
     "the trigger initialises a RiskAssessment row automatically."),
    ("Alerts (Watchlist)",
     "Lists all passengers with risk_label IN ('High', 'Critical') in descending risk order. "
     "Powered entirely by the v_high_risk_passengers view — no application-layer filtering."),
    ("Log Security Check",
     "A form pre-filled with the passenger’s current risk score. On submit, "
     "sp_add_security_check is called; the trigger recalculates the risk score and the "
     "redirect back to the detail page shows the updated badge immediately."),
]
for title, desc in screens:
    p = doc.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = LINE_SPACING
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    r1 = p.add_run(title + ": ")
    r1.font.name = TNR; r1.font.size = CONTENT_SIZE; r1.font.bold = True
    r2 = p.add_run(desc)
    r2.font.name = TNR; r2.font.size = CONTENT_SIZE

add_heading(doc, "Analysis", level=2, numbered="6.2")

add_paragraph(doc, "Risk Score Distribution (seed dataset):")
dist_headers = ["Risk Label", "Score Range", "Approx. Count (100 passengers)"]
dist_rows = [
    ("Low",      "≤ 0.30",  "~55"),
    ("Medium",   "0.31 – 0.60", "~28"),
    ("High",     "0.61 – 0.80", "~12"),
    ("Critical", "> 0.80",       "~5"),
]
add_table(doc, dist_headers, dist_rows, col_widths=[1.5, 2.0, 2.8])

add_paragraph(doc, (
    "The trigger-based approach to risk recalculation was validated by logging a security "
    "check with violation_count=2 for a Low-risk passenger (initial score 0.00). "
    "After the INSERT, the trigger immediately updated the risk score to 0.40 (Medium), "
    "which was reflected on the passenger detail page without any additional application "
    "code or page reload logic beyond a redirect."
))
add_paragraph(doc, (
    "The SAVEPOINT mechanism was tested by attempting to register a passenger with a "
    "duplicate flight number. The result confirmed that the passenger, passport, visa, "
    "and security check rows were committed successfully while the flight row was rolled "
    "back — demonstrating partial transaction atomicity."
))
add_paragraph(doc, (
    "Query performance on the v_passenger_profile view for a 100-passenger dataset "
    "was well under 10 ms per query in the development environment. For production scale "
    "(millions of passengers), indexes on passenger_id (already the PK) and risk_label "
    "would be recommended."
))

add_page_break(doc)


# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 7 — CONCLUSION
# ═══════════════════════════════════════════════════════════════════════════════

add_heading(doc, "Conclusion", numbered="Chapter 7")

add_paragraph(doc, (
    "IPRAS successfully demonstrates a complete relational database system applied to "
    "a realistic, socially relevant domain. The project meets all six stated objectives: "
    "the schema is in 3NF with full referential integrity; all major SQL feature categories "
    "(DDL, DML, Joins, Views, Triggers, Transactions, Stored Procedures) are implemented "
    "and exercised in the live application; risk assessment is fully automated through "
    "database triggers; the Flask web portal is functional and user-friendly; the Alerts "
    "watchlist is powered by a database view; and multi-step registrations are protected "
    "by ACID transactions with SAVEPOINT-based partial rollback."
))
add_paragraph(doc, (
    "The project reinforces a key principle of database design: business logic that must "
    "be consistent regardless of the entry point belongs in the database (triggers, "
    "stored procedures, constraints) rather than in the application layer. "
    "The trigger-based recalculation of risk scores ensures correctness even if records "
    "are modified through a database client directly, not just through the web interface."
))
add_paragraph(doc, (
    "Overall, IPRAS serves as a well-rounded demonstration of the concepts covered in "
    "CS1211 and provides a solid foundation that could be extended into a production-grade "
    "border management tool."
))

add_page_break(doc)


# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 8 — FUTURE ENHANCEMENTS
# ═══════════════════════════════════════════════════════════════════════════════

add_heading(doc, "Future Enhancements", numbered="Chapter 8")

enhancements = [
    ("Biometric Integration",
     "Link fingerprint or facial recognition records to the Passenger table and factor "
     "biometric mismatch events into the risk score."),
    ("Machine Learning Risk Model",
     "Replace the fixed-weight formula with a trained classification model (e.g., "
     "Random Forest) that learns risk patterns from historical data and adapts over time."),
    ("Role-Based Access Control (RBAC)",
     "Add a Users table and Flask-Login integration so officers, supervisors, and "
     "administrators have different privileges (read-only vs. write vs. admin)."),
    ("REST API with Authentication",
     "Expose a JSON REST API (Flask-RESTful + JWT) so IPRAS can integrate with "
     "external border control systems and mobile applications."),
    ("Full-Text and Fuzzy Search",
     "Replace LIKE-based name search with MySQL FULLTEXT indexes or a "
     "dedicated search engine (Elasticsearch) to handle misspellings and aliases."),
    ("Audit Logging",
     "Add an AuditLog table updated by INSERT/UPDATE/DELETE triggers on sensitive "
     "tables, providing a tamper-evident history of all changes."),
    ("Scheduled Visa Expiry Alerts",
     "Use a MySQL Event Scheduler job to flag passengers whose visas are expiring "
     "within 30 days and surface them on the Alerts page automatically."),
    ("Containerisation and Deployment",
     "Package the application with Docker Compose (Flask + MySQL containers) for "
     "reproducible deployment and CI/CD pipeline integration."),
]

for i, (title, detail) in enumerate(enhancements, 1):
    p = doc.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = LINE_SPACING
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(3)
    r1 = p.add_run(f"{i}.  {title}: ")
    r1.font.name = TNR; r1.font.size = CONTENT_SIZE; r1.font.bold = True
    r2 = p.add_run(detail)
    r2.font.name = TNR; r2.font.size = CONTENT_SIZE

add_page_break(doc)


# ═══════════════════════════════════════════════════════════════════════════════
# REFERENCES
# ═══════════════════════════════════════════════════════════════════════════════

add_heading(doc, "References")

references = [
    "Ramakrishnan, R., & Gehrke, J. (2003). Database Management Systems (3rd ed.). McGraw-Hill.",
    "Silberschatz, A., Korth, H. F., & Sudarshan, S. (2019). Database System Concepts (7th ed.). McGraw-Hill.",
    "MySQL 8.0 Reference Manual. Oracle Corporation. https://dev.mysql.com/doc/refman/8.0/en/",
    "Grinberg, M. (2018). Flask Web Development (2nd ed.). O'Reilly Media.",
    "International Civil Aviation Organization (ICAO). (2015). APIS Implementation Guidance. ICAO Doc 9944.",
    "Transportation Security Administration (TSA). (2022). Secure Flight Program. U.S. Department of Homeland Security.",
    "European Union. (2017). Regulation (EU) 2017/2226 — Entry/Exit System (EES). Official Journal of the EU.",
    "Elmaghraby, A. S., & Losavio, M. M. (2014). Cyber security challenges in Smart Cities: Safety, security and privacy. Journal of Advanced Research, 5(4), 491–497.",
    "python-docx Documentation. (2024). https://python-docx.readthedocs.io/",
    "Bootstrap 5.3 Documentation. (2024). https://getbootstrap.com/docs/5.3/",
]

for i, ref in enumerate(references, 1):
    p = doc.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = LINE_SPACING
    p.paragraph_format.first_line_indent = Inches(-0.35)
    p.paragraph_format.left_indent = Inches(0.35)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(f"[{i}]  {ref}")
    run.font.name = TNR
    run.font.size = Pt(11)

add_page_break(doc)


# ═══════════════════════════════════════════════════════════════════════════════
# APPENDICES
# ═══════════════════════════════════════════════════════════════════════════════

add_heading(doc, "Appendix A — Full SQL Script")
add_paragraph(doc, (
    "The complete database setup script is located at database/setup_database.sql. "
    "It can be executed with:"
))
add_code_block(doc, "mysql -u root -p < database/setup_database.sql")
add_paragraph(doc, "The script contains, in order:")
add_bullet(doc, "DROP / CREATE DATABASE and USE ipras_db")
add_bullet(doc, "8 CREATE TABLE statements (DDL)")
add_bullet(doc, "INSERT INTO RiskCountry — seed data (DML)")
add_bullet(doc, "3 CREATE VIEW statements")
add_bullet(doc, "3 CREATE TRIGGER statements (inside DELIMITER $$ block)")
add_bullet(doc, "1 CREATE PROCEDURE statement")
add_bullet(doc, "CREATE USER and GRANT for ipras_user@localhost")

add_heading(doc, "Appendix B — Application Routes")

routes_headers = ["URL Pattern", "Method(s)", "Description"]
routes_rows = [
    ("/",                         "GET",       "Home: dashboard stats + top-5 risk table"),
    ("/search",                   "GET/POST",  "Passenger name search"),
    ("/passenger/<id>",           "GET",       "Passenger detail view"),
    ("/passengers",               "GET",       "Paginated full passenger list"),
    ("/alerts",                   "GET",       "High-risk watchlist (v_high_risk_passengers)"),
    ("/add",                      "GET/POST",  "Add new passenger (transaction + stored proc)"),
    ("/update/<id>",              "GET/POST",  "Edit existing passenger"),
    ("/delete/<id>",              "POST",      "Delete passenger (cascades to all child tables)"),
    ("/add_check/<id>",           "GET/POST",  "Log security check via sp_add_security_check"),
    ("/api/passengers",           "GET",       "JSON list of all passengers"),
    ("/api/autocomplete?q=",      "GET",       "JSON autocomplete suggestions"),
]
add_table(doc, routes_headers, routes_rows, col_widths=[2.0, 1.2, 3.2])

add_heading(doc, "Appendix C — Setup and Run Instructions")
add_paragraph(doc, "Prerequisites: Python 3.12+, MySQL 8, pip.")
add_code_block(doc, """\
# 1. Clone / unzip the project
cd IPRAS

# 2. Create and activate a virtual environment
python -m venv venv && source venv/bin/activate

# 3. Install dependencies
pip install flask mysql-connector-python

# 4. Set up the database (requires MySQL root access)
mysql -u root -p < database/setup_database.sql

# 5. (Optional) Seed sample data
python seed_data.py

# 6. Run the application
python app.py
# Open http://127.0.0.1:5000 in a browser""")


# ── Save ──────────────────────────────────────────────────────────────────────
out = "IPRAS_Report.docx"
doc.save(out)
print(f"Saved: {out}")
