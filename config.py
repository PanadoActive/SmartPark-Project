# =============================================================================
# config.py — Application-wide Configuration & Design Constants
# SmartPark: Campus Carpark Slot Finder & Reservation System
# Swinburne University of Technology Sarawak Campus
# Group 9 — FST10014 Software Development Project, S1 2026
#
# This module is imported by every other module.
# It contains NO logic — only constants and configuration values.
# Keeping all constants here means a single place to update if values change
# (e.g. adjusting VIP_PRICE or adding a new parking zone).
# =============================================================================


# =============================================================================
# DATA FILE PATHS
# All persistent data is stored in plain text files in the same directory.
# =============================================================================

PARKING_FILE     = "parking_data.txt"   # slot names and their current status
RESERVATION_FILE = "reservation.txt"    # all active booking records
USERS_FILE       = "users.txt"          # registered user accounts
REVIEWS_FILE     = "reviews.txt"        # user reviews and admin replies
PROFILES_FILE    = "profiles.txt"       # user bios, statuses, and VIP flags
PAYMENTS_FILE    = "payments.txt"       # payment transaction history
WALLPAPERS_FILE  = "wallpapers.txt"     # VIP user custom wallpaper paths

# Background music file (must be in the same folder as the scripts)
MUSIC_FILE  = "Lukrembo - Imagine (freetouse.com).mp3"
MUSIC_ALIAS = "smartpark_music"   # Windows MCI device alias for the open MP3


# =============================================================================
# BUSINESS RULES
# =============================================================================

# Zones available to all users (A, B, C) and the VIP-exclusive zone (D)
VALID_ZONES = ["A", "B", "C"]
VIP_ZONE    = "D"

# VIP subscription cost and parking rates
VIP_PRICE   = 25.00   # RM — charged per 6-month subscription period
RATE_NORMAL = 1.00    # RM per hour for standard (non-VIP) users
RATE_VIP    = 0.50    # RM per hour for VIP users (50% discount)

# Fixed admin accounts — stored here instead of users.txt so they cannot
# be accidentally deleted or overwritten by the registration system.
# Format: { admin_id_string: password_string }
ADMIN_ACCOUNTS = {
    "105808500": "admin1",
    "105808501": "admin2",
    "105808502": "admin3",
}

# Default slot layout written to parking_data.txt on first run.
# Each entry is "SlotName,Status". Zone D is VIP-only.
INITIAL_SLOTS = [
    "A1,Available", "A2,Available", "A3,Available", "A4,Available", "A5,Available",
    "B1,Available", "B2,Available", "B3,Available", "B4,Available", "B5,Available",
    "C1,Available", "C2,Available", "C3,Available", "C4,Available", "C5,Available",
    "D1,Available", "D2,Available", "D3,Available", "D4,Available", "D5,Available",
]


# =============================================================================
# COLOUR PALETTE — Neon Retro Campus Theme
# All colours are hex strings used directly in Tkinter widget configuration.
# =============================================================================

# Background layers (darkest to lightest)
C_VOID    = "#04070f"   # deepest background — window chrome, sidebar
C_BASE    = "#080f1e"   # main content area background
C_SURFACE = "#0d1830"   # card / panel surface
C_RAISED  = "#111f3a"   # slightly elevated element (input fields, table rows)
C_BORDER  = "#1a2f52"   # subtle divider lines
C_BORDER2 = "#2a4070"   # stronger border / accent outline

# Accent colours — used for zone highlights, buttons, and status indicators
C_CYAN    = "#00f5d4"   # Zone A, primary accent, active nav
C_MAGENTA = "#f500b8"   # Zone C, Smart Recommend page
C_GOLD    = "#ffd60a"   # Zone B, records, reviews, payments
C_CORAL   = "#ff4d6d"   # errors, cancel actions, admin role
C_LIME    = "#b5ff3e"   # success states, available slots
C_PURPLE  = "#a855f7"   # Zone D (VIP), VIP subscription page
C_ORANGE  = "#ff9500"   # peak hours page, peak bar highlight

# Text colours (light to dim)
C_TEXT    = "#e8f3ff"   # primary readable text
C_TEXT2   = "#7ca0cc"   # secondary / label text
C_TEXT3   = "#3d5a7a"   # disabled / hint text

# Per-zone accent and background colours used on the View Slots page
ZONE_COLORS = {"A": C_CYAN, "B": C_GOLD, "C": C_MAGENTA, "D": C_PURPLE}
ZONE_BG     = {"A": "#001a1a", "B": "#1a1400", "C": "#1a0014", "D": "#0f001a"}

# Role-based accent colours used in the login screen and top bar
ROLE_ACCENT = {"Student": C_CYAN, "Staff": C_GOLD, "Guest": C_PURPLE, "Admin": C_CORAL}


# =============================================================================
# TYPOGRAPHY — Font tuples for Tkinter
# Format: (family, size) or (family, size, style)
# =============================================================================

F_HERO   = ("Impact", 28, "bold")          # app title / hero text
F_TITLE  = ("Impact", 18)                  # page section titles
F_HEAD   = ("Trebuchet MS", 13, "bold")    # card headings
F_LABEL  = ("Consolas", 10)                # form field labels
F_BODY   = ("Consolas", 10)                # general body text
F_SMALL  = ("Consolas", 9)                 # hints, timestamps, status bar
F_BTN    = ("Trebuchet MS", 10, "bold")    # button labels
F_MONO   = ("Consolas", 10)                # monospaced input / table text
F_NUM    = ("Impact", 32)                  # large stat numbers on report cards
F_NUM_SM = ("Impact", 20)                  # medium stat numbers


# =============================================================================
# LAYOUT CONSTANTS — pixel dimensions for the main window chrome
# =============================================================================

SIDEBAR_W = 210   # width of the left navigation sidebar in pixels
TOP_H     = 54    # height of the top bar (branding + clock + user label)
STATUS_H  = 28    # height of the bottom status bar
