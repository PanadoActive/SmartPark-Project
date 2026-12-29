# =============================================================================
# main.py — Application Entry Point
# SmartPark: Campus Carpark Slot Finder & Reservation System
# Swinburne University of Technology Sarawak Campus
# Group 9 — FST10014 Software Development Project, S1 2026
#
# Run with:  python main.py
#
# Module structure:
#   main.py        — entry point (this file)
#   config.py      — all constants, colours, fonts, file paths
#   file_handler.py — file I/O, data initialisation, music playback
#   auth.py        — authentication, registration, profiles, payments, wallpaper
#   process.py     — business logic: reservations, analytics, reviews
#   gui.py         — GUI: LoginWindow and SmartParkApp (all pages)
# =============================================================================

from file_handler import setup_files
from gui import LoginWindow


def main():
    """Initialise data files and launch the login window."""
    setup_files()
    login = LoginWindow()
    login.mainloop()


if __name__ == "__main__":
    main()
