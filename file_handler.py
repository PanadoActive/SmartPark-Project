# =============================================================================
# file_handler.py — File I/O & Media Utilities
# SmartPark: Campus Carpark Slot Finder & Reservation System
# Swinburne University of Technology Sarawak Campus
# Group 9 — FST10014 Software Development Project, S1 2026
#
# Responsibilities:
#   - Generic read / write / append operations on text files
#   - Convenience wrappers for the parking and reservation files
#   - First-run data file initialisation (setup_files)
#   - Background MP3 music playback via the Windows MCI API
#
# External dependency note:
#   The music functions use ctypes to call the Windows winmm.dll MCI API.
#   This is a Windows-only feature; on other platforms the functions return
#   False gracefully without raising an exception.
# =============================================================================

import os
import ctypes
from config import (
    PARKING_FILE, RESERVATION_FILE, USERS_FILE, REVIEWS_FILE,
    PROFILES_FILE, PAYMENTS_FILE, WALLPAPERS_FILE,
    MUSIC_FILE, MUSIC_ALIAS, INITIAL_SLOTS,
)


# =============================================================================
# CORE FILE OPERATIONS
# These three functions are the only place in the program that touches the
# filesystem directly. All other modules call these instead of open() so that
# error handling and encoding are consistent throughout.
# =============================================================================

def read_file(filename):
    """
    Read every line from a text file and return them as a list of strings.
    Returns an empty list if the file does not exist, so callers never need
    to handle FileNotFoundError themselves.
    """
    try:
        with open(filename, "r") as f:
            return f.readlines()
    except FileNotFoundError:
        return []


def write_file(filename, data):
    """
    Overwrite a file with the given list of strings.
    Each string in data should already include its own newline character
    where needed — this function writes them as-is.
    """
    with open(filename, "w") as f:
        f.writelines(data)


def append_file(filename, line):
    """
    Append a single line to a file, automatically adding a newline at the end.
    Used for adding new records (reservations, payments, reviews) without
    reading and rewriting the entire file.
    """
    with open(filename, "a") as f:
        f.write(line + "\n")


# =============================================================================
# PARKING & RESERVATION FILE SHORTCUTS
# These wrappers give the rest of the codebase a clean, intention-revealing
# API so callers don't need to know the underlying file names.
# =============================================================================

def read_parking():
    """Return all lines from parking_data.txt."""
    return read_file(PARKING_FILE)


def write_parking(data):
    """Overwrite parking_data.txt with the given list of lines."""
    write_file(PARKING_FILE, data)


def read_reservations():
    """Return all lines from reservation.txt."""
    return read_file(RESERVATION_FILE)


def write_reservations(data):
    """Overwrite reservation.txt with the given list of lines."""
    write_file(RESERVATION_FILE, data)


def append_reservation(entry):
    """Append one reservation record (no trailing newline needed) to reservation.txt."""
    append_file(RESERVATION_FILE, entry)


# =============================================================================
# DATA FILE INITIALISATION
# =============================================================================

def setup_files():
    """
    Ensure all required data files exist before the application starts.

    On the very first run, parking_data.txt is created with the default
    20-slot layout defined in INITIAL_SLOTS (config.py).

    On subsequent runs, the function checks whether Zone D slots are present
    (upgrade path for users who ran an older version without Zone D) and
    appends any missing slots without touching existing data.

    All other data files (reservations, users, reviews, profiles, payments,
    wallpapers) are created as empty files if they do not already exist.
    """
    if not os.path.exists(PARKING_FILE):
        # First run — write the full default slot layout
        write_file(PARKING_FILE, [s + "\n" for s in INITIAL_SLOTS])
    else:
        # Upgrade path: add any slots that are missing from an older file
        existing       = read_parking()
        existing_names = {l.strip().split(",")[0] for l in existing if l.strip()}
        added = []
        for slot in INITIAL_SLOTS:
            name = slot.split(",")[0]
            if name not in existing_names:
                added.append(slot + "\n")
        if added:
            with open(PARKING_FILE, "a") as f:
                f.writelines(added)

    # Create all other data files as empty if they don't exist yet
    for path in (RESERVATION_FILE, USERS_FILE, REVIEWS_FILE,
                 PROFILES_FILE, PAYMENTS_FILE, WALLPAPERS_FILE):
        if not os.path.exists(path):
            write_file(path, [])


# =============================================================================
# BACKGROUND MUSIC  (Windows MCI API)
# The Windows Multimedia Control Interface (MCI) is used to open and loop
# an MP3 file without requiring any third-party audio library.
# These functions fail gracefully on non-Windows platforms.
# =============================================================================

def get_music_path():
    """
    Return the absolute path to the MP3 file.
    The file is expected to be in the same directory as this script.
    Using abspath(__file__) ensures the path is correct regardless of the
    working directory from which the program is launched.
    """
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), MUSIC_FILE)


def _mci(command):
    """
    Send a single MCI command string to the Windows winmm.dll driver.
    Returns True if the command succeeded (return code 0), False otherwise.
    On non-Windows platforms, always returns False without raising an error.
    This is a private helper — external code should use start/stop functions.
    """
    if os.name != "nt":
        return False
    return ctypes.windll.winmm.mciSendStringW(command, None, 0, None) == 0


def start_background_music():
    """
    Open the MP3 file and start looping it as background music.
    Stops any currently playing music first to avoid duplicate playback.
    Returns (success: bool, message: str).
    """
    music_path = get_music_path()
    if not os.path.exists(music_path):
        return False, f"Music file not found: {music_path}"

    stop_background_music()  # close any previously opened MCI device

    quoted = music_path.replace('"', "")  # remove any embedded quotes from path
    if not _mci(f'open "{quoted}" type mpegvideo alias {MUSIC_ALIAS}'):
        return False, "Could not open the MP3 music file."
    if not _mci(f"play {MUSIC_ALIAS} repeat"):
        stop_background_music()
        return False, "Could not play the MP3 music file."
    return True, "Music started."


def stop_background_music():
    """
    Stop and close the MCI device for the background music.
    Safe to call even if no music is currently playing — MCI ignores
    stop/close commands on a device that is already closed.
    """
    if os.name == "nt":
        _mci(f"stop {MUSIC_ALIAS}")
        _mci(f"close {MUSIC_ALIAS}")
