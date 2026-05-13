"""Generate IPRAS_ER_Diagram.png — a clean ER diagram for the project."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch
import matplotlib.patheffects as pe

# ── Palette ───────────────────────────────────────────────────────────────────
BG       = "#0D1B2A"
HEADER   = "#1B4F72"
HEADER2  = "#1A5E4A"   # 1-to-1 children
HEADER3  = "#5E2A1A"   # 1-to-N children
HEADER4  = "#233A5E"   # lookup
ATTR_BG  = "#0E2238"
LINE     = "#218BFF"
WHITE    = "#FFFFFF"
LIGHT    = "#ECF0F1"
MUTED    = "#7F8C8D"
ACCENT   = "#218BFF"
GOLD     = "#F39C12"
RED      = "#E74C3C"
GREEN    = "#27AE60"
PURPLE   = "#8E44AD"

fig, ax = plt.subplots(figsize=(22, 14))
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, 22)
ax.set_ylim(0, 14)
ax.axis("off")


# ── Helpers ───────────────────────────────────────────────────────────────────
def entity(ax, x, y, w, name, attrs, hcolor=HEADER,
           pk=None, fks=None):
    """Draw an entity box: coloured header + attribute list."""
    fks  = fks  or []
    row_h = 0.42
    h = row_h * (len(attrs) + 1) + 0.1

    # Shadow
    shadow = mpatches.FancyBboxPatch(
        (x + 0.06, y - h - 0.06), w, h,
        boxstyle="round,pad=0.04",
        linewidth=0, facecolor="#000000", alpha=0.4, zorder=1)
    ax.add_patch(shadow)

    # Body
    body = mpatches.FancyBboxPatch(
        (x, y - h), w, h,
        boxstyle="round,pad=0.04",
        linewidth=1.2, edgecolor=hcolor, facecolor=ATTR_BG, zorder=2)
    ax.add_patch(body)

    # Header bar
    header = mpatches.FancyBboxPatch(
        (x, y - row_h), w, row_h,
        boxstyle="round,pad=0.04",
        linewidth=0, facecolor=hcolor, zorder=3)
    ax.add_patch(header)

    ax.text(x + w / 2, y - row_h / 2, name,
            ha="center", va="center", fontsize=11,
            fontweight="bold", color=WHITE, zorder=4,
            fontfamily="monospace")

    for i, attr in enumerate(attrs):
        ay = y - row_h - (i + 0.6) * row_h
        is_pk = (attr == pk)
        is_fk = (attr in fks)
        prefix = "PK  " if is_pk else ("FK  " if is_fk else "      ")
        col    = GOLD if is_pk else (ACCENT if is_fk else LIGHT)
        fw     = "bold" if (is_pk or is_fk) else "normal"
        ax.text(x + 0.18, ay, prefix + attr,
                ha="left", va="center", fontsize=8.5,
                color=col, fontweight=fw,
                fontfamily="monospace", zorder=4)

    # divider under header
    ax.plot([x + 0.08, x + w - 0.08], [y - row_h, y - row_h],
            color=hcolor, linewidth=0.8, zorder=4)

    # return centre-bottom point for connection anchors
    cx = x + w / 2
    return {
        "top":    (cx, y),
        "bottom": (cx, y - h),
        "left":   (x,  y - h / 2),
        "right":  (x + w, y - h / 2),
        "center": (cx, y - h / 2),
    }


def rel_line(ax, p1, p2, label="", color=LINE,
             card_start="1", card_end="N", style="-"):
    """Draw a relationship line with cardinality labels."""
    x1, y1 = p1
    x2, y2 = p2
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(
                    arrowstyle="-",
                    color=color,
                    lw=1.5,
                    linestyle=style,
                    connectionstyle="arc3,rad=0.0"),
                zorder=1)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1
    length = (dx**2 + dy**2) ** 0.5
    if length == 0:
        return
    nx, ny = -dy / length, dx / length   # normal vector

    off = 0.22
    if label:
        ax.text(mx + nx * off, my + ny * off, label,
                ha="center", va="center", fontsize=8,
                color=MUTED, style="italic", zorder=5,
                bbox=dict(boxstyle="round,pad=0.15",
                          facecolor=BG, edgecolor="none", alpha=0.8))

    # cardinality near endpoints
    frac = 0.14
    for frac_pos, card in [(frac, card_start), (1 - frac, card_end)]:
        cx = x1 + frac_pos * dx
        cy = y1 + frac_pos * dy
        ax.text(cx + nx * 0.28, cy + ny * 0.28, card,
                ha="center", va="center", fontsize=9,
                color=GOLD, fontweight="bold", zorder=5)


# ── Entity definitions ────────────────────────────────────────────────────────
#
#  Layout (x, y = top-left corner of header)
#
#   Passport(1.5,13.0)   Passenger(8.1,13.5)   Visa(14.5,13.0)
#   SecurityCheck(1.5,9.2)                      RiskAssessment(13.2,9.5)
#                         TravelHistory(7.5,5.8)
#   RiskCountry(1.5,4.2)                        Flight(14.5,5.8)

W_NARROW = 3.8
W_MED    = 4.2
W_WIDE   = 4.8

pts = {}

pts["Passenger"] = entity(
    ax, 8.1, 13.5, W_WIDE, "Passenger",
    ["passenger_id", "first_name", "last_name",
     "date_of_birth", "gender", "nationality",
     "profile_image", "created_at"],
    hcolor=HEADER, pk="passenger_id")

pts["Passport"] = entity(
    ax, 1.5, 13.0, W_MED, "Passport",
    ["passport_id", "passenger_id",
     "passport_number", "issue_country",
     "issue_date", "expiry_date"],
    hcolor=HEADER2, pk="passport_id", fks=["passenger_id"])

pts["Visa"] = entity(
    ax, 14.5, 13.0, W_MED, "Visa",
    ["visa_id", "passenger_id",
     "visa_number", "visa_type",
     "issuing_country", "issue_date", "expiry_date"],
    hcolor=HEADER2, pk="visa_id", fks=["passenger_id"])

pts["SecurityCheck"] = entity(
    ax, 1.5, 9.2, W_MED, "SecurityCheck",
    ["check_id", "passenger_id", "check_date",
     "violation_count", "suspicious_activity_count",
     "overstay_count", "result", "remarks"],
    hcolor=HEADER3, pk="check_id", fks=["passenger_id"])

pts["RiskAssessment"] = entity(
    ax, 13.2, 9.5, W_WIDE, "RiskAssessment",
    ["risk_id", "passenger_id", "violation_count",
     "suspicious_activity_count", "overstay_count",
     "risky_country_count", "risk_score",
     "risk_label", "travel_eligibility", "assessed_at"],
    hcolor=HEADER3, pk="risk_id", fks=["passenger_id"])

pts["TravelHistory"] = entity(
    ax, 7.5, 5.8, W_WIDE, "TravelHistory",
    ["travel_id", "passenger_id", "passport_id",
     "flight_id", "travel_date",
     "country_visited", "travel_type"],
    hcolor="#3D235E", pk="travel_id",
    fks=["passenger_id", "passport_id", "flight_id"])

pts["Flight"] = entity(
    ax, 14.5, 5.8, W_MED, "Flight",
    ["flight_id", "flight_number", "airline_name",
     "departure_city", "arrival_city",
     "departure_time", "arrival_time"],
    hcolor=HEADER4, pk="flight_id")

pts["RiskCountry"] = entity(
    ax, 1.5, 4.2, W_NARROW, "RiskCountry",
    ["country_name"],
    hcolor=HEADER4, pk="country_name")


# ── Relationships ─────────────────────────────────────────────────────────────
# Passport — Passenger (1:1)
rel_line(ax, pts["Passport"]["right"], pts["Passenger"]["left"],
         card_start="1", card_end="1", color=GREEN)

# Visa — Passenger (1:1)
rel_line(ax, pts["Passenger"]["right"], pts["Visa"]["left"],
         card_start="1", card_end="1", color=GREEN)

# Passenger — SecurityCheck (1:N)  straight down-left
rel_line(ax,
         (pts["Passenger"]["left"][0], pts["Passenger"]["center"][1]),
         pts["SecurityCheck"]["right"],
         card_start="1", card_end="N", color=ACCENT)

# Passenger — RiskAssessment (1:1)  straight down-right
rel_line(ax,
         (pts["Passenger"]["right"][0], pts["Passenger"]["center"][1]),
         pts["RiskAssessment"]["left"],
         card_start="1", card_end="1", color=GREEN)

# Passenger — TravelHistory (1:N)  straight down through center
rel_line(ax,
         pts["Passenger"]["bottom"],
         pts["TravelHistory"]["top"],
         card_start="1", card_end="N", color=ACCENT)

# TravelHistory — Flight (N:1)
rel_line(ax, pts["TravelHistory"]["right"], pts["Flight"]["left"],
         card_start="N", card_end="1", color=ACCENT)

# RiskCountry — TravelHistory (trigger reference, dashed)
rel_line(ax,
         pts["RiskCountry"]["right"],
         (pts["TravelHistory"]["left"][0], pts["RiskCountry"]["center"][1]),
         label="trigger ref", card_start="", card_end="",
         color=MUTED, style="dashed")
# extend dashed line up to TravelHistory left side
rel_line(ax,
         (pts["TravelHistory"]["left"][0], pts["RiskCountry"]["center"][1]),
         pts["TravelHistory"]["left"],
         card_start="", card_end="",
         color=MUTED, style="dashed")


# ── Legend ────────────────────────────────────────────────────────────────────
legend_x, legend_y = 0.3, 2.6
ax.text(legend_x, legend_y, "LEGEND", fontsize=9, fontweight="bold",
        color=LIGHT, fontfamily="monospace")
items = [
    (HEADER,  "Core entity"),
    (HEADER2, "1-to-1 child (Passport / Visa)"),
    (HEADER3, "1-to-N child (SecurityCheck / RiskAssessment)"),
    ("#3D235E","Junction table (TravelHistory)"),
    (HEADER4, "Lookup / reference table"),
]
for i, (c, label) in enumerate(items):
    bx, by = legend_x, legend_y - 0.55 - i * 0.52
    box = mpatches.FancyBboxPatch((bx, by), 0.35, 0.33,
                                  boxstyle="round,pad=0.03",
                                  facecolor=c, edgecolor="none")
    ax.add_patch(box)
    ax.text(bx + 0.48, by + 0.165, label, fontsize=8.5,
            color=LIGHT, va="center", fontfamily="monospace")

# Cardinality note
note_y = legend_y - 0.55 - len(items) * 0.52 - 0.2
ax.text(legend_x, note_y, "Cardinality", fontsize=9,
        fontweight="bold", color=LIGHT, fontfamily="monospace")
for i, (card, desc, color) in enumerate([
    ("1 : 1", "One-to-one", GREEN),
    ("1 : N", "One-to-many", ACCENT),
    ("- - -", "Trigger reference (no FK)", MUTED),
]):
    ax.text(legend_x,       note_y - 0.5 - i * 0.48, card,
            fontsize=9, fontweight="bold", color=color,
            fontfamily="monospace")
    ax.text(legend_x + 0.9, note_y - 0.5 - i * 0.48, desc,
            fontsize=8.5, color=LIGHT, va="center",
            fontfamily="monospace")


# ── Title ─────────────────────────────────────────────────────────────────────
ax.text(11, 0.6, "IPRAS — Entity Relationship Diagram",
        ha="center", va="center", fontsize=16,
        fontweight="bold", color=WHITE, fontfamily="monospace",
        path_effects=[pe.withStroke(linewidth=3, foreground=BG)])
ax.text(11, 0.18, "International Passenger Risk Assessment System  ·  MySQL 8",
        ha="center", va="center", fontsize=9,
        color=MUTED, style="italic", fontfamily="monospace")


# ── Save ──────────────────────────────────────────────────────────────────────
plt.tight_layout(pad=0.3)
out = "IPRAS_ER_Diagram.png"
plt.savefig(out, dpi=250, bbox_inches="tight",
            facecolor=BG, edgecolor="none")
plt.close()
print(f"Saved: {out}")
