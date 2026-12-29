# =============================================================================
# auth.py — Authentication, Registration & User Data Modules
# SmartPark: Campus Carpark Slot Finder & Reservation System
# Swinburne University of Technology Sarawak Campus
# Group 9 — FST10014 Software Development Project, S1 2026
#
# Responsibilities:
#   - Authenticate users against fixed admin accounts or users.txt
#   - Register new user accounts with full input validation
#   - Load and save user profiles (bio, status, VIP flag)
#   - Grant VIP subscription status
#   - Record payments and retrieve payment history
#   - Calculate parking fees based on duration and user tier
#   - Load, save, and clear VIP custom wallpaper paths
#
# External dependency note:
#   No external libraries are used in this module.
#   All data is stored in plain text files via file_handler.py.
# =============================================================================

import datetime
from config import (
    ADMIN_ACCOUNTS, USERS_FILE, PROFILES_FILE,
    PAYMENTS_FILE, WALLPAPERS_FILE, RATE_VIP, RATE_NORMAL,
)
from file_handler import read_file, append_file, write_file


# =============================================================================
# AUTHENTICATION
# =============================================================================

def authenticate_user(username, password):
    """
    Validate a login attempt against the fixed admin accounts or users.txt.

    Admin login:
      The three fixed admin accounts are stored in ADMIN_ACCOUNTS (config.py)
      and are never written to users.txt. This prevents them from being
      accidentally deleted or overwritten by the registration system.

    Regular user login:
      users.txt stores one account per line in the format:
        username,password,role

    Returns (True, role_string) on success, (False, "") on failure.
    """
    uid = username.strip()
    pwd = password.strip()

    # Check fixed admin accounts first
    if uid in ADMIN_ACCOUNTS:
        if ADMIN_ACCOUNTS[uid] == pwd:
            return True, "Admin"
        return False, ""  # admin ID found but wrong password

    # Fall through to regular user lookup in users.txt
    for line in read_file(USERS_FILE):
        parts = line.strip().split(",")
        if len(parts) == 3:
            u, p, role = parts
            if u.strip() == uid and p.strip() == pwd:
                return True, role.strip()

    return False, ""  # no matching account found


def username_exists(username):
    """
    Return True if the given username is already registered in users.txt.
    Used by register_user() to prevent duplicate accounts.
    Case-insensitive comparison to avoid 'Alice' and 'alice' coexisting.
    """
    for line in read_file(USERS_FILE):
        parts = line.strip().split(",")
        if parts and parts[0].strip().lower() == username.strip().lower():
            return True
    return False


def register_user(username, password, confirm, role):
    """
    Validate all sign-up fields and create a new user account.

    Validation rules (in order):
      1. All fields must be non-empty.
      2. Username: 3–20 characters, letters/digits/underscores only.
      3. Password: minimum 6 characters.
      4. Confirm password must match password exactly.
      5. Username must not already exist in users.txt.

    On success, appends "username,password,role" to users.txt.
    Returns (True, success_message) or (False, error_message).
    """
    username = username.strip()
    password = password.strip()
    confirm  = confirm.strip()

    # Rule 1: no empty fields
    if not username or not password or not confirm:
        return False, "All fields are required."

    # Rule 2: username format
    if len(username) < 3 or len(username) > 20:
        return False, "Username must be 3–20 characters."
    if not all(c.isalnum() or c == "_" for c in username):
        return False, "Username may only contain letters, numbers, and underscores."

    # Rule 3: password length
    if len(password) < 6:
        return False, "Password must be at least 6 characters."

    # Rule 4: password confirmation
    if password != confirm:
        return False, "Passwords do not match."

    # Rule 5: uniqueness
    if username_exists(username):
        return False, f"Username '{username}' is already taken."

    # All checks passed — save the new account
    append_file(USERS_FILE, f"{username},{password},{role}")
    return True, f"Account created! You can now log in as {username}."


# =============================================================================
# PROFILE MODULE
# profiles.txt stores one profile per line:
#   username,pic_path,bio,status,is_vip
#
# Commas inside bio and status are replaced with semicolons before saving
# so the CSV structure is preserved without needing a full CSV parser.
# The is_vip field is "1" for VIP subscribers and "0" otherwise.
# =============================================================================

def load_profile(username):
    """
    Return the profile dict for the given username.
    If no profile row exists yet, return a dict with safe default values
    so callers never need to handle a missing profile case.
    """
    for line in read_file(PROFILES_FILE):
        parts = line.strip().split(",", 4)
        if parts and parts[0].strip().lower() == username.strip().lower():
            return {
                "username": parts[0],
                "pic_path": parts[1] if len(parts) > 1 else "",
                "bio":      parts[2].replace(";", ",") if len(parts) > 2 else "",
                "status":   parts[3].replace(";", ",") if len(parts) > 3 else "Available",
                "is_vip":   parts[4].strip() == "1"   if len(parts) > 4 else False,
            }
    # No profile found — return defaults
    return {"username": username, "pic_path": "", "bio": "",
            "status": "Available", "is_vip": False}


def save_profile(username, pic_path, bio, status):
    """
    Save or update the profile for username in profiles.txt.
    The existing is_vip flag is always preserved — this function never
    changes VIP status. Use grant_vip() to upgrade a user to VIP.
    """
    existing    = load_profile(username)
    is_vip_flag = "1" if existing["is_vip"] else "0"

    # Escape commas in free-text fields to keep the CSV format intact
    safe_bio    = bio.strip().replace(",", ";")
    safe_status = status.strip().replace(",", ";")
    safe_pic    = pic_path.strip().replace(",", ";")
    new_line    = f"{username},{safe_pic},{safe_bio},{safe_status},{is_vip_flag}\n"

    lines   = read_file(PROFILES_FILE)
    updated = False
    for i, line in enumerate(lines):
        parts = line.strip().split(",", 4)
        if parts and parts[0].strip().lower() == username.strip().lower():
            lines[i] = new_line  # replace the existing row
            updated  = True
            break
    if not updated:
        lines.append(new_line)  # no existing row — append a new one
    write_file(PROFILES_FILE, lines)


def is_vip(username):
    """
    Return True if the user currently holds an active VIP subscription.
    Reads the is_vip flag from profiles.txt via load_profile().
    """
    return load_profile(username)["is_vip"]


def grant_vip(username):
    """
    Upgrade a user to VIP by setting their is_vip flag to "1".
    Ensures a profile row exists first (creates one with defaults if needed),
    then directly flips the flag in the file without changing other fields.
    """
    # Ensure a profile row exists before trying to flip the flag
    prof = load_profile(username)
    save_profile(username, prof["pic_path"], prof["bio"], prof["status"])

    # Now flip the is_vip field to "1"
    lines = read_file(PROFILES_FILE)
    for i, line in enumerate(lines):
        parts = line.strip().split(",", 4)
        if parts and parts[0].strip().lower() == username.strip().lower():
            while len(parts) < 5:
                parts.append("")  # pad to 5 fields if the row is short
            parts[4] = "1"
            lines[i] = ",".join(parts[:5]) + "\n"
            break
    write_file(PROFILES_FILE, lines)


# =============================================================================
# PAYMENT MODULE
# payments.txt stores one transaction per line:
#   payment_id,username,type,amount,description,timestamp
#
# payment_id : sequential identifier, e.g. PAY001
# type       : "reservation" or "vip_subscription"
# amount     : float formatted to 2 decimal places
# description: human-readable summary (commas replaced with semicolons)
# timestamp  : "YYYY-MM-DD HH:MM"
# =============================================================================

def get_next_payment_id():
    """
    Generate the next sequential payment ID (PAY001, PAY002, ...).
    Based on the current number of non-empty lines in payments.txt.
    """
    lines = [l for l in read_file(PAYMENTS_FILE) if l.strip()]
    return f"PAY{len(lines) + 1:03d}"


def record_payment(username, pay_type, amount, description):
    """
    Append a new payment record to payments.txt.
    Called after a successful reservation or VIP subscription purchase.
    Returns the generated payment ID string.
    """
    pid       = get_next_payment_id()
    ts        = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    safe_desc = description.replace(",", ";")  # escape commas in description
    append_file(PAYMENTS_FILE,
                f"{pid},{username},{pay_type},{amount:.2f},{safe_desc},{ts}")
    return pid


def get_user_payments(username):
    """
    Return all payment records for the given username as a list of dicts.
    Used on the Profile page to display the user's payment history.
    """
    result = []
    for line in read_file(PAYMENTS_FILE):
        parts = line.strip().split(",", 5)
        if len(parts) >= 6 and parts[1].strip().lower() == username.strip().lower():
            result.append({
                "id":          parts[0],
                "username":    parts[1],
                "type":        parts[2],
                "amount":      parts[3],
                "description": parts[4].replace(";", ","),  # restore commas
                "time":        parts[5],
            })
    return result


def calculate_fee(start_time, end_time, vip_user):
    """
    Calculate the parking fee for a given time window.

    The fee is based on duration in hours multiplied by the applicable rate:
      - VIP users pay RATE_VIP  (RM 0.50/hour — 50% discount)
      - Normal users pay RATE_NORMAL (RM 1.00/hour)

    Both times must be in "HH:MM" format.
    Returns (hours: float, fee: float).
    Returns (0, 0.0) if either time string cannot be parsed.
    """
    try:
        t_start = datetime.datetime.strptime(start_time, "%H:%M")
        t_end   = datetime.datetime.strptime(end_time,   "%H:%M")
        diff    = t_end - t_start
        hours   = diff.seconds / 3600          # convert seconds to fractional hours
        rate    = RATE_VIP if vip_user else RATE_NORMAL
        fee     = round(hours * rate, 2)        # round to 2 decimal places (RM)
        return hours, fee
    except ValueError:
        return 0, 0.0  # invalid time format — caller handles this case


# =============================================================================
# WALLPAPER MODULE  (VIP feature)
# wallpapers.txt stores one entry per line:
#   username,image_path
#
# Only VIP users can set a custom wallpaper. The image is loaded by gui.py
# using Pillow (PIL) and blended with the dark background at 35% opacity.
# If Pillow is not installed, the wallpaper feature is silently skipped.
# =============================================================================

def load_wallpaper_path(username):
    """
    Return the saved wallpaper image path for the given user.
    Returns an empty string if no wallpaper has been set.
    """
    for line in read_file(WALLPAPERS_FILE):
        parts = line.strip().split(",", 1)
        if len(parts) == 2 and parts[0].strip().lower() == username.strip().lower():
            return parts[1].strip()
    return ""


def save_wallpaper_path(username, path):
    """
    Save or update the wallpaper image path for a user in wallpapers.txt.
    If an entry already exists for this user, it is replaced in-place.
    Otherwise a new line is appended.
    """
    new_line = f"{username},{path.strip()}\n"
    lines    = read_file(WALLPAPERS_FILE)
    updated  = False
    for i, line in enumerate(lines):
        parts = line.strip().split(",", 1)
        if parts and parts[0].strip().lower() == username.strip().lower():
            lines[i] = new_line  # replace existing entry
            updated  = True
            break
    if not updated:
        lines.append(new_line)  # no existing entry — append
    write_file(WALLPAPERS_FILE, lines)


def clear_wallpaper(username):
    """
    Remove the wallpaper entry for a user from wallpapers.txt.
    Called when the user clicks 'Remove Wallpaper' on the Settings page.
    """
    lines = read_file(WALLPAPERS_FILE)
    # Keep every line except the one belonging to this user
    lines = [l for l in lines
             if l.strip().split(",", 1)[0].strip().lower() != username.strip().lower()]
    write_file(WALLPAPERS_FILE, lines)
