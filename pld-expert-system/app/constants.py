"""
PLD-EXPERT: Central Design Tokens & Application Constants
All colors, spacing, typography sizes, and domain string constants
are defined here. No magic strings or raw color hex codes should
appear in any other module.
"""

# ==============================================================
# LIGHT PREMIUM INDUSTRIAL COLOR PALETTE
# Based on ISA-101 semantic color guidelines
# ==============================================================

class Color:
    # Backgrounds
    APP_BG          = "#F5F6F8"   # Application background (off-white)
    CARD_SURFACE    = "#FFFFFF"   # White card surface
    SIDEBAR_BG      = "#1A2332"   # Dark navy sidebar
    HEADER_BG       = "#FFFFFF"   # Top header bar

    # Primary Brand
    PRIMARY         = "#1B5FA8"   # Engineering blue — primary action
    PRIMARY_HOVER   = "#154E8E"   # Primary hover state
    PRIMARY_LIGHT   = "#EBF2FC"   # Primary tint (selected rows, highlights)

    # Sidebar
    SIDEBAR_TEXT        = "#9AAFC4"   # Inactive nav item text
    SIDEBAR_TEXT_ACTIVE = "#FFFFFF"   # Active nav item text
    SIDEBAR_ACTIVE_BG   = "#2563EB"   # Active nav item background
    SIDEBAR_HOVER_BG    = "#243447"   # Hover nav item background
    SIDEBAR_SECTION     = "#5B7494"   # Section label text

    # Semantic Status (ISA-101 compliant)
    STATUS_NORMAL   = "#1A7A4A"   # NORMAL — deep engineering green
    STATUS_NORMAL_BG= "#EAF6EF"   # NORMAL background tint
    STATUS_WARNING  = "#C47A15"   # WARNING — deep amber (no neon)
    STATUS_WARNING_BG="#FEF3E2"   # WARNING background tint
    STATUS_FAULT    = "#C0392B"   # FAULT / CRITICAL — dark red
    STATUS_FAULT_BG = "#FDECEA"   # FAULT background tint
    STATUS_INFO     = "#2471A3"   # INFORMATION — steel blue
    STATUS_INFO_BG  = "#EAF3FB"   # INFO background tint
    STATUS_INACTIVE = "#8C7A89"   # OFFLINE / UNKNOWN — muted gray
    STATUS_INACTIVE_BG="#F2F2F2"  # INACTIVE background tint

    # Text Hierarchy
    TEXT_PRIMARY    = "#1A2332"   # Page titles, critical labels
    TEXT_SECONDARY  = "#4A5568"   # Body text, descriptions
    TEXT_MUTED      = "#6C7A89"   # Timestamps, metadata
    TEXT_ON_DARK    = "#FFFFFF"   # Text on dark backgrounds

    # Borders & Dividers
    BORDER          = "#DDE1E7"   # Standard card border
    BORDER_STRONG   = "#B0BEC5"   # Emphasized border
    DIVIDER         = "#ECEFF1"   # Section dividers

    # Evidence Score Colors
    EVIDENCE_STRONG = "#C47A15"   # +3 Strong evidence (amber)
    EVIDENCE_MEDIUM = "#2471A3"   # +2 Medium evidence (blue)
    EVIDENCE_WEAK   = "#6C7A89"   # +1 Weak evidence (gray)
    EVIDENCE_CONTRA = "#C0392B"   # -2 Contradiction (red)

    # Buttons
    BTN_PRIMARY_BG      = "#1B5FA8"
    BTN_PRIMARY_HOVER   = "#154E8E"
    BTN_SECONDARY_BG    = "#FFFFFF"
    BTN_SECONDARY_BORDER= "#DDE1E7"
    BTN_DANGER_BG       = "#C0392B"
    BTN_DANGER_HOVER    = "#A93226"


# ==============================================================
# SPACING SYSTEM — 8px Grid
# ==============================================================

class Spacing:
    XS  = 4    # Extra small
    SM  = 8    # Small
    MD  = 16   # Medium
    LG  = 24   # Large (card padding)
    XL  = 32   # Extra large (page margin)
    XXL = 48   # Section gap

    CARD_PADDING    = 24
    CARD_RADIUS     = 10
    CARD_BORDER     = 1
    SIDEBAR_WIDTH   = 232
    HEADER_HEIGHT   = 56
    NAV_ITEM_HEIGHT = 40
    CARD_GAP        = 16
    SECTION_GAP     = 24


# ==============================================================
# TYPOGRAPHY
# ==============================================================

class Font:
    FAMILY      = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Roboto', Arial, sans-serif"

    SIZE_XS     = 11   # Metadata, timestamps
    SIZE_SM     = 12   # Supporting text, badges
    SIZE_BASE   = 13   # Body text (default)
    SIZE_MD     = 14   # Card body, labels
    SIZE_LG     = 15   # Card title
    SIZE_XL     = 18   # Section title
    SIZE_2XL    = 22   # Page title
    SIZE_METRIC = 30   # KPI metric


# ==============================================================
# TICKET / MAINTENANCE STATUS
# ==============================================================

class TicketStatus:
    OPEN          = "OPEN"
    IN_PROGRESS   = "IN_PROGRESS"
    WAITING_PARTS = "WAITING_PARTS"
    RESOLVED      = "RESOLVED"

    ALL = [OPEN, IN_PROGRESS, WAITING_PARTS, RESOLVED]

    LABELS_EN = {
        OPEN:          "Open",
        IN_PROGRESS:   "In Progress",
        WAITING_PARTS: "Waiting Parts",
        RESOLVED:      "Resolved",
    }
    LABELS_AR = {
        OPEN:          "مفتوحة",
        IN_PROGRESS:   "قيد المعالجة",
        WAITING_PARTS: "انتظار قطع",
        RESOLVED:      "تم الحل",
    }

    STATUS_COLORS = {
        OPEN:          Color.STATUS_FAULT,
        IN_PROGRESS:   Color.STATUS_INFO,
        WAITING_PARTS: Color.STATUS_WARNING,
        RESOLVED:      Color.STATUS_NORMAL,
    }


# ==============================================================
# CONFIDENCE / SEVERITY CONSTANTS
# ==============================================================

class Confidence:
    HIGH   = "HIGH"
    MEDIUM = "MEDIUM"
    LOW    = "LOW"

    COLORS = {
        HIGH:   Color.STATUS_NORMAL,
        MEDIUM: Color.STATUS_WARNING,
        LOW:    Color.STATUS_FAULT,
    }

    THRESHOLDS = {
        HIGH:   85.0,
        MEDIUM: 60.0,
    }


# ==============================================================
# APPLICATION METADATA
# ==============================================================

class App:
    NAME        = "PLD-EXPERT"
    VERSION     = "2.4"
    EDITION     = "Industrial Edition"
    ORG_NAME    = "IndustrialAI"
    DB_FILENAME = "pld_expert.db"
    MIN_WIDTH   = 1024
    MIN_HEIGHT  = 700
    DEF_WIDTH   = 1280
    DEF_HEIGHT  = 800
