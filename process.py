# =============================================================================
# process.py — Core Business Logic & Data Processing
# SmartPark: Campus Carpark Slot Finder & Reservation System
# Swinburne University of Technology Sarawak Campus
# Group 9 — FST10014 Software Development Project, S1 2026
#
# Responsibilities:
#   - Slot availability queries (count, find, list)
#   - Booking conflict / time-overlap detection  ← HD improvement
#   - Reservation creation and cancellation
#   - Record retrieval for users and admins
#   - Smart zone recommendation algorithm
#   - Peak hour analysis (per day-of-week)
#   - Review submission, loading, and admin replies
#
# HD Improvement Note:
#   The real Swinburne campus parking system has no time-overlap detection —
#   two users could book the same physical slot at the same time.
#   check_slot_time_conflict() solves this by scanning all existing reservations
#   for the same slot on the same date and rejecting any booking whose time
#   window overlaps with an already-confirmed one.
# =============================================================================

import datetime
from config import VALID_ZONES, VIP_ZONE, REVIEWS_FILE
from file_handler import (
    read_parking, write_parking,
    read_reservations, write_reservations, append_reservation,
    read_file, append_file, write_file,
)
from auth import is_vip, calculate_fee


# =============================================================================
# SLOT QUERIES
# =============================================================================

def get_all_slots():
    """
    Read parking_data.txt and return every slot as a (name, status) tuple.
    Example return: [('A1', 'Available'), ('A2', 'Occupied'), ...]
    """
    slots = []
    for line in read_parking():
        parts = line.strip().split(",")
        if len(parts) == 2:
            slots.append((parts[0], parts[1]))
    return slots


def count_zone_stats():
    """
    Count available and occupied slots per zone.
    Returns a dict: { 'A': {'available': 3, 'occupied': 2}, ... }
    Covers all zones including the VIP zone D.
    """
    all_zones = VALID_ZONES + [VIP_ZONE]
    stats     = {z: {"available": 0, "occupied": 0} for z in all_zones}
    for slot, status in get_all_slots():
        z = slot[0]  # first character of slot name is the zone letter
        if z in stats:
            key = "available" if status == "Available" else "occupied"
            stats[z][key] += 1
    return stats


def find_slot_index(parking, zone):
    """
    Scan the parking list for the first Available slot in the given zone.
    Returns the list index, or -1 if no slot is free.
    Used by do_reserve() to assign a specific slot to a new booking.
    """
    for i, line in enumerate(parking):
        parts = line.strip().split(",")
        if len(parts) == 2 and parts[0].startswith(zone) and parts[1] == "Available":
            return i
    return -1


# =============================================================================
# BOOKING CONFLICT DETECTION  (HD improvement)
# =============================================================================

def _times_overlap(start_a, end_a, start_b, end_b):
    """
    Return True if time interval [start_a, end_a) overlaps with [start_b, end_b).
    Both arguments are datetime.datetime objects (date portion is ignored).
    Two bookings overlap when one starts before the other ends AND ends after
    the other starts — the standard interval-overlap test.
    """
    return start_a < end_b and end_a > start_b


def check_slot_time_conflict(slot_name, date, start_time, end_time,
                              exclude_booking_id=None):
    """
    Check whether a specific parking slot is already booked during the
    requested time window on the given date.

    This is the key HD improvement over the basic system:
    the original campus system only checks whether a slot is marked
    'Occupied' in the file — it cannot detect overlapping future bookings.
    This function scans every existing reservation for the same slot and date,
    and rejects any new booking whose time window overlaps an existing one.

    Parameters
    ----------
    slot_name         : str  — e.g. 'A1', 'D3'
    date              : str  — 'YYYY-MM-DD'
    start_time        : str  — 'HH:MM'
    end_time          : str  — 'HH:MM'
    exclude_booking_id: str  — optional; skip this booking ID when checking
                               (used when editing/re-validating an existing booking)

    Returns
    -------
    (conflict: bool, conflicting_booking_id: str)
    conflict is False and id is '' when no overlap is found.
    """
    try:
        # Parse the requested window into datetime objects for comparison
        req_start = datetime.datetime.strptime(f"{date} {start_time}", "%Y-%m-%d %H:%M")
        req_end   = datetime.datetime.strptime(f"{date} {end_time}",   "%Y-%m-%d %H:%M")
    except ValueError:
        # If times can't be parsed, skip conflict check (validation catches this later)
        return False, ""

    for r in read_reservations():
        parts = r.strip().split(",")
        # Reservation format: booking_id, username, vehicle, zone, slot,
        #                     date, start_time, end_time, timestamp
        if len(parts) < 8:
            continue

        bid        = parts[0]
        res_slot   = parts[4]
        res_date   = parts[5]
        res_start  = parts[6]
        res_end    = parts[7]

        # Skip if this is the booking we're excluding (e.g. re-validation)
        if exclude_booking_id and bid.upper() == exclude_booking_id.upper():
            continue

        # Only check reservations for the same slot on the same date
        if res_slot != slot_name or res_date != date:
            continue

        try:
            ex_start = datetime.datetime.strptime(f"{res_date} {res_start}", "%Y-%m-%d %H:%M")
            ex_end   = datetime.datetime.strptime(f"{res_date} {res_end}",   "%Y-%m-%d %H:%M")
        except ValueError:
            continue  # skip malformed records

        # Apply the overlap test
        if _times_overlap(req_start, req_end, ex_start, ex_end):
            return True, bid  # conflict found — return the clashing booking ID

    return False, ""  # no conflict


def find_available_slot_no_conflict(zone, date, start_time, end_time):
    """
    Find the first slot in the given zone that is both:
      1. Marked 'Available' in parking_data.txt (not currently occupied), AND
      2. Has no time-overlapping reservation on the requested date/time.

    This replaces the simpler find_slot_index() used in the original system,
    which only checked the file status flag and could assign a slot that
    already has a future booking in the same time window.

    Returns the slot name (e.g. 'A2') or None if no conflict-free slot exists.
    """
    parking = read_parking()
    for line in parking:
        parts = line.strip().split(",")
        if len(parts) != 2:
            continue
        slot_name, status = parts[0], parts[1]
        if not slot_name.startswith(zone):
            continue
        if status != "Available":
            continue  # slot is physically occupied right now — skip

        # Slot is physically free; now check for time conflicts
        conflict, _ = check_slot_time_conflict(slot_name, date, start_time, end_time)
        if not conflict:
            return slot_name  # this slot is free for the requested window

    return None  # every slot in this zone is either occupied or time-conflicted


# =============================================================================
# RESERVATION MANAGEMENT
# =============================================================================

def user_has_active_booking(username):
    """
    Return True if the user already has at least one active reservation.
    Enforces the one-booking-per-user rule.
    """
    for r in read_reservations():
        parts = r.strip().split(",")
        if len(parts) >= 2 and parts[1].strip().lower() == username.strip().lower():
            return True
    return False


def get_next_booking_id():
    """
    Generate the next sequential booking ID.
    Format: BK001, BK002, ... BK999
    Based on the current number of lines in reservation.txt.
    """
    return f"BK{len(read_reservations()) + 1:03d}"


def do_reserve(username, vehicle, zone, date, start_time, end_time):
    """
    Reserve a parking slot for a user.

    Validation steps (in order):
      1. User must not already have an active booking.
      2. Non-VIP users cannot book Zone D.
      3. Start time must be before end time.
      4. A conflict-free slot must exist in the requested zone on the
         requested date/time (HD improvement: uses time-overlap detection).

    On success:
      - Marks the assigned slot as 'Occupied' in parking_data.txt.
      - Appends the booking record to reservation.txt.

    Returns (success: bool, message: str, hours: float, fee: float).
    """
    # Rule 1: one active booking per user
    if user_has_active_booking(username):
        return False, "You already have an active booking. Cancel it first.", 0, 0.0

    # Rule 2: VIP zone access control
    if zone == VIP_ZONE and not is_vip(username):
        return False, "Zone D is exclusively for VIP subscribers.", 0, 0.0

    # Rule 3: time order validation
    try:
        t_start = datetime.datetime.strptime(start_time, "%H:%M")
        t_end   = datetime.datetime.strptime(end_time,   "%H:%M")
        if t_end <= t_start:
            return False, "End time must be later than start time.", 0, 0.0
    except ValueError:
        return False, "Invalid time format. Use HH:MM (e.g. 14:00).", 0, 0.0

    # Rule 4: find a slot with no time-overlap conflict (HD improvement)
    slot_name = find_available_slot_no_conflict(zone, date, start_time, end_time)
    if slot_name is None:
        return (False,
                f"No available slots in Zone {zone} for {date} "
                f"{start_time}–{end_time}. All slots are booked during this time.",
                0, 0.0)

    # Calculate the parking fee
    hours, fee = calculate_fee(start_time, end_time, is_vip(username))

    # Mark the assigned slot as Occupied in the parking file
    parking = read_parking()
    for i, line in enumerate(parking):
        parts = line.strip().split(",")
        if len(parts) == 2 and parts[0] == slot_name:
            parking[i] = f"{slot_name},Occupied\n"
            break
    write_parking(parking)

    # Save the booking record
    booking_id = get_next_booking_id()
    ts         = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    record     = (f"{booking_id},{username},{vehicle},{zone},"
                  f"{slot_name},{date},{start_time},{end_time},{ts}")
    append_reservation(record)

    return True, f"Slot {slot_name} reserved! Your Booking ID: {booking_id}", hours, fee


def do_cancel_by_id(booking_id, username):
    """
    Cancel a reservation by its Booking ID.
    Ownership check: only the booking owner can cancel their own booking.
    Frees the slot back to 'Available' in parking_data.txt.
    Returns (success: bool, message: str).
    """
    reservations = read_reservations()
    parking      = read_parking()
    new_res      = []
    freed_slot   = None
    found        = False

    for r in reservations:
        parts = r.strip().split(",")
        if len(parts) >= 5 and parts[0].strip().upper() == booking_id.strip().upper():
            found = True
            # Verify ownership before allowing cancellation
            if parts[1].strip().lower() != username.strip().lower():
                return False, "You can only cancel your own bookings."
            freed_slot = parts[4]  # slot name is at index 4
        else:
            new_res.append(r)  # keep all other reservations

    if not found:
        return False, f"Booking ID '{booking_id}' not found."

    # Restore the freed slot to Available
    for i, line in enumerate(parking):
        parts = line.strip().split(",")
        if len(parts) == 2 and parts[0] == freed_slot:
            parking[i] = f"{freed_slot},Available\n"
            break

    write_parking(parking)
    write_reservations(new_res)
    return True, f"Booking {booking_id} (Slot {freed_slot}) cancelled successfully."


def do_admin_cancel_by_id(booking_id):
    """
    Admin-only cancellation by Booking ID.
    No ownership check — admins can cancel any booking.
    Frees the slot back to 'Available' in parking_data.txt.
    Returns (success: bool, message: str).
    """
    reservations = read_reservations()
    parking      = read_parking()
    new_res      = []
    freed_slot   = None
    found        = False

    for r in reservations:
        parts = r.strip().split(",")
        if len(parts) >= 5 and parts[0].strip().upper() == booking_id.strip().upper():
            found      = True
            freed_slot = parts[4]
        else:
            new_res.append(r)

    if not found:
        return False, f"Booking ID '{booking_id}' not found."

    for i, line in enumerate(parking):
        parts = line.strip().split(",")
        if len(parts) == 2 and parts[0] == freed_slot:
            parking[i] = f"{freed_slot},Available\n"
            break

    write_parking(parking)
    write_reservations(new_res)
    return True, f"Admin cancelled {booking_id} (Slot {freed_slot})."


# =============================================================================
# RECORD RETRIEVAL
# =============================================================================

def _parse_record(parts):
    """
    Convert a split reservation CSV line into a structured record dict.
    Expected parts order:
      [0] booking_id  [1] username  [2] vehicle  [3] zone
      [4] slot        [5] date      [6] start    [7] end
      [8] timestamp   (optional)
    """
    return {
        "id":      parts[0],
        "name":    parts[1],
        "vehicle": parts[2],
        "zone":    parts[3],
        "slot":    parts[4],
        "date":    parts[5],
        "start":   parts[6],
        "end":     parts[7],
        "time":    parts[8] if len(parts) > 8 else "",
    }


def get_user_records(username):
    """
    Return all reservation records that belong to the given username.
    Used on the My Records page to show a user's own booking history.
    """
    records = []
    for r in read_reservations():
        parts = r.strip().split(",")
        if len(parts) >= 8 and parts[1].strip().lower() == username.strip().lower():
            records.append(_parse_record(parts))
    return records


def get_all_records():
    """
    Return every reservation record regardless of owner.
    Used on the Admin Report page to give admins a full system view.
    """
    records = []
    for r in read_reservations():
        parts = r.strip().split(",")
        if len(parts) >= 8:
            records.append(_parse_record(parts))
    return records


# =============================================================================
# ANALYTICS
# =============================================================================

def get_zone_bookings():
    """
    Count the total number of reservations per zone across all time.
    Used by the smart recommendation algorithm as a measure of historical demand.
    Returns: { 'A': 12, 'B': 7, 'C': 3, 'D': 5 }
    """
    all_zones     = VALID_ZONES + [VIP_ZONE]
    zone_bookings = {z: 0 for z in all_zones}
    for r in read_reservations():
        parts = r.strip().split(",")
        if len(parts) >= 4 and parts[3] in zone_bookings:
            zone_bookings[parts[3]] += 1
    return zone_bookings


def get_smart_recommendation():
    """
    Recommend the best non-VIP parking zone using a composite score.

    Scoring formula:
        score = available_slots - (total_past_bookings * 0.5)

    Rationale:
      - More available slots = better (positive contribution).
      - High historical demand = likely to fill up soon (negative penalty).
      - The 0.5 weight balances current availability against past congestion.

    Returns (best_zone, stats, history, scores) where:
      best_zone : str  — zone letter with the highest score
      stats     : dict — current available/occupied counts per zone
      history   : dict — total past bookings per zone
      scores    : dict — computed score per zone
    """
    stats   = count_zone_stats()
    history = get_zone_bookings()
    # Only consider non-VIP zones for general user recommendations
    scores  = {z: stats[z]["available"] - history[z] * 0.5 for z in VALID_ZONES}
    best    = max(scores, key=scores.get)
    return best, stats, history, scores


def get_peak_hours():
    """
    Analyse all reservations and count bookings per hour of day.
    Used by the Peak Hours page to draw the bar chart.
    Returns: { 8: 5, 9: 12, 10: 8, ... }  (hour -> count)
    """
    hour_count = {}
    for r in read_reservations():
        parts = r.strip().split(",")
        # start_time is at index 6 in the reservation format
        if len(parts) >= 7:
            try:
                h = int(parts[6].split(":")[0])
                hour_count[h] = hour_count.get(h, 0) + 1
            except (ValueError, IndexError):
                pass  # skip malformed records silently
    return hour_count


# =============================================================================
# REVIEW MODULE
# reviews.txt format per line:
#   username,rating,comment,timestamp,admin_reply
#   Commas inside comment and admin_reply are stored as semicolons to
#   preserve the CSV structure without needing a full CSV parser.
# =============================================================================

def save_review(username, rating, comment):
    """
    Validate and save a user review to reviews.txt.

    Validation:
      - Rating must be an integer between 1 and 5 (inclusive).
      - Comment must not be empty after stripping whitespace.

    The trailing comma in the saved line reserves the admin_reply field
    so load_reviews() can always split on exactly 4 commas.

    Returns (success: bool, message: str).
    """
    if not (1 <= rating <= 5):
        return False, "Rating must be between 1 and 5."
    comment = comment.strip()
    if not comment:
        return False, "Comment cannot be empty."
    ts           = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    safe_comment = comment.replace(",", ";")  # escape commas for CSV safety
    append_file(REVIEWS_FILE, f"{username},{rating},{safe_comment},{ts},")
    return True, "Review submitted! Thank you."


def load_reviews():
    """
    Load all reviews from reviews.txt and return them as a list of dicts.
    Each dict contains: index, username, rating, comment, time, reply.
    The index is the line number in the file — used by save_review_reply()
    to update the correct line.
    """
    reviews = []
    for idx, line in enumerate(read_file(REVIEWS_FILE)):
        parts = line.strip().split(",", 4)
        if len(parts) >= 4:
            reviews.append({
                "index":    idx,
                "username": parts[0],
                "rating":   int(parts[1]),
                "comment":  parts[2].replace(";", ","),  # restore escaped commas
                "time":     parts[3],
                "reply":    parts[4].replace(";", ",") if len(parts) > 4 else "",
            })
    return reviews


def save_review_reply(review_index, reply):
    """
    Save or replace the admin reply for the review at the given line index.
    Reads the entire file, modifies the target line, and rewrites the file.
    Returns (success: bool, message: str).
    """
    lines = read_file(REVIEWS_FILE)
    if review_index < 0 or review_index >= len(lines):
        return False, "Review not found."
    reply = reply.strip()
    if not reply:
        return False, "Reply cannot be empty."
    parts = lines[review_index].strip().split(",", 4)
    if len(parts) < 4:
        return False, "Review record is damaged."
    safe_reply = reply.replace(",", ";")  # escape commas before saving
    while len(parts) < 5:
        parts.append("")
    parts[4]            = safe_reply
    lines[review_index] = ",".join(parts[:5]) + "\n"
    write_file(REVIEWS_FILE, lines)
    return True, "Reply saved."
