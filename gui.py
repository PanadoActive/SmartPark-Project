# =============================================================================
# gui.py — GUI: Login Window & Main Application
# SmartPark: Campus Carpark Slot Finder & Reservation System
# Swinburne University of Technology Sarawak Campus
# Group 9 — FST10014 Software Development Project, S1 2026
#
# Responsibilities:
#   - LoginWindow  : tabbed Log In / Sign Up screen
#   - SmartParkApp : main portal with sidebar navigation and all pages
# =============================================================================

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import datetime
import os

try:
    from PIL import Image, ImageTk
    _PIL_AVAILABLE = True
except ImportError:
    _PIL_AVAILABLE = False

from config import (
    C_VOID, C_BASE, C_SURFACE, C_RAISED, C_BORDER, C_BORDER2,
    C_CYAN, C_MAGENTA, C_GOLD, C_CORAL, C_LIME, C_PURPLE, C_ORANGE,
    C_TEXT, C_TEXT2, C_TEXT3,
    ZONE_COLORS, ZONE_BG, ROLE_ACCENT,
    F_HERO, F_TITLE, F_HEAD, F_LABEL, F_SMALL, F_BTN, F_MONO, F_NUM,
    SIDEBAR_W, TOP_H, STATUS_H,
    VALID_ZONES, VIP_ZONE, VIP_PRICE, RATE_VIP, RATE_NORMAL,
    ADMIN_ACCOUNTS,
)
from file_handler import (
    setup_files, start_background_music, stop_background_music,
    read_reservations,
)
from auth import (
    authenticate_user, register_user,
    load_profile, save_profile, is_vip, grant_vip,
    record_payment, get_user_payments, calculate_fee,
    load_wallpaper_path, save_wallpaper_path, clear_wallpaper,
)
from process import (
    get_all_slots, count_zone_stats, user_has_active_booking,
    do_reserve, do_cancel_by_id, do_admin_cancel_by_id,
    get_user_records, get_all_records,
    get_zone_bookings, get_smart_recommendation,
    save_review, load_reviews, save_review_reply,
)


# =============================================================================
# WIDGET HELPERS
# =============================================================================

def neon_frame(parent, accent=C_CYAN, thickness=1, bg=C_SURFACE, **kw):
    """Card with a single-pixel accent colour border."""
    outer = tk.Frame(parent, bg=accent, padx=thickness, pady=thickness)
    inner = tk.Frame(outer, bg=bg, **kw)
    inner.pack(fill="both", expand=True)
    return outer, inner


def neon_button(parent, text, command, accent=C_CYAN, width=16, pady=7):
    """Filled neon button — accent fill, dark text."""
    f = tk.Frame(parent, bg=accent, padx=1, pady=1)
    tk.Button(f, text=text, command=command,
              bg=accent, fg=C_VOID, font=F_BTN,
              relief="flat", cursor="hand2", width=width,
              activebackground=C_TEXT, activeforeground=C_VOID,
              padx=10, pady=pady, borderwidth=0).pack()
    return f


def ghost_button(parent, text, command, accent=C_CYAN, width=16, pady=6):
    """Outline-only ghost button."""
    f = tk.Frame(parent, bg=accent, padx=1, pady=1)
    tk.Button(f, text=text, command=command,
              bg=C_SURFACE, fg=accent, font=F_BTN,
              relief="flat", cursor="hand2", width=width,
              activebackground=accent, activeforeground=C_VOID,
              padx=10, pady=pady, borderwidth=0).pack()
    return f


def neon_entry(parent, textvariable=None, width=26, show=None):
    """Styled text entry field."""
    kw = dict(textvariable=textvariable, width=width,
              bg=C_RAISED, fg=C_TEXT, insertbackground=C_CYAN,
              relief="flat", font=F_MONO,
              highlightthickness=1, highlightbackground=C_BORDER2,
              highlightcolor=C_CYAN)
    if show:
        kw["show"] = show
    return tk.Entry(parent, **kw)


def section_header(parent, text, accent=C_CYAN, icon=""):
    """Section title with a left vertical accent stripe."""
    row = tk.Frame(parent, bg=C_BASE)
    row.pack(fill="x", pady=(0, 14))
    tk.Frame(row, bg=accent, width=4).pack(side="left", fill="y", padx=(0, 12))
    lbl_text = f"{icon}  {text}" if icon else text
    tk.Label(row, text=lbl_text, font=F_TITLE, fg=accent, bg=C_BASE).pack(
        side="left", anchor="s")
    tk.Frame(row, bg=C_BORDER, height=1).pack(
        side="left", fill="x", expand=True, padx=(14, 0), pady=6)


def stat_card(parent, value, label, accent, bg=C_SURFACE):
    """Large-number stat card widget."""
    outer, inner = neon_frame(parent, accent=accent, bg=bg, padx=18, pady=14)
    tk.Label(inner, text=str(value), font=F_NUM, fg=accent, bg=bg).pack()
    tk.Label(inner, text=label, font=F_SMALL, fg=C_TEXT2, bg=bg).pack()
    return outer


# =============================================================================
# LOGIN / SIGN-UP WINDOW
# =============================================================================

class LoginWindow(tk.Tk):
    """Tabbed authentication screen: Log In and Sign Up."""

    def __init__(self):
        super().__init__()
        self.title("SmartPark  ·  Login")
        self.geometry("520x620")
        self.resizable(False, False)
        self.configure(bg=C_BASE)
        self._configure_ttk()
        self._build_ui()

    def _configure_ttk(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Neon.TCombobox",
                        fieldbackground=C_RAISED, background=C_RAISED,
                        foreground=C_TEXT, arrowcolor=C_CYAN,
                        bordercolor=C_BORDER2, font=F_MONO)
        style.map("Neon.TCombobox",
                  fieldbackground=[("readonly", C_RAISED)],
                  foreground=[("readonly", C_TEXT)],
                  selectbackground=[("readonly", C_RAISED)],
                  selectforeground=[("readonly", C_TEXT)])

    def _build_ui(self):
        tk.Frame(self, bg=C_CYAN, height=4).pack(fill="x")
        hdr = tk.Frame(self, bg=C_VOID, pady=20)
        hdr.pack(fill="x")
        tk.Label(hdr, text="🅿  SMARTPARK", font=F_HERO, fg=C_CYAN, bg=C_VOID).pack()
        tk.Label(hdr, text="Campus Carpark Slot Finder & Reservation System",
                 font=F_SMALL, fg=C_TEXT2, bg=C_VOID).pack(pady=(4, 0))

        tab_row = tk.Frame(self, bg=C_SURFACE)
        tab_row.pack(fill="x", padx=40, pady=(14, 0))
        self._active_tab = tk.StringVar(value="login")

        self._btn_login = tk.Button(tab_row, text="LOG  IN",
            command=self._show_login_tab, bg=C_CYAN, fg=C_VOID, font=F_BTN,
            relief="flat", cursor="hand2", padx=20, pady=8, borderwidth=0,
            activebackground=C_TEXT, activeforeground=C_VOID)
        self._btn_login.pack(side="left", fill="x", expand=True)

        self._btn_signup = tk.Button(tab_row, text="SIGN  UP",
            command=self._show_signup_tab, bg=C_RAISED, fg=C_TEXT2, font=F_BTN,
            relief="flat", cursor="hand2", padx=20, pady=8, borderwidth=0,
            activebackground=C_TEXT, activeforeground=C_VOID)
        self._btn_signup.pack(side="left", fill="x", expand=True)

        self._tab_container = tk.Frame(self, bg=C_BASE)
        self._tab_container.pack(fill="both", expand=True, padx=40, pady=14)
        self._login_panel  = self._build_login_panel(self._tab_container)
        self._signup_panel = self._build_signup_panel(self._tab_container)
        tk.Frame(self, bg=C_BORDER2, height=2).pack(fill="x", side="bottom")
        self._show_login_tab()
        self.bind("<Return>", self._on_enter)

    def _on_enter(self, event=None):
        if self._active_tab.get() == "login":
            self._do_login()
        else:
            self._do_signup()

    def _show_login_tab(self):
        self._active_tab.set("login")
        self._signup_panel.pack_forget()
        self._login_panel.pack(fill="both", expand=True)
        accent = self._role_color(self._login_role.get())
        self._btn_login.config(bg=accent, fg=C_VOID)
        self._btn_signup.config(bg=C_RAISED, fg=C_TEXT2)

    def _show_signup_tab(self):
        self._active_tab.set("signup")
        self._login_panel.pack_forget()
        self._signup_panel.pack(fill="both", expand=True)
        accent = self._role_color(self._signup_role.get())
        self._btn_signup.config(bg=accent, fg=C_VOID)
        self._btn_login.config(bg=C_RAISED, fg=C_TEXT2)
        self._signup_result.config(text="")

    def _role_color(self, role):
        return ROLE_ACCENT.get(role, C_CYAN)

    def _build_login_panel(self, parent):
        panel = tk.Frame(parent, bg=C_BASE)
        card_outer, card = neon_frame(panel, accent=C_CYAN, bg=C_SURFACE, padx=28, pady=24)
        card_outer.pack(fill="x")
        self._login_card_outer = card_outer

        role_row = tk.Frame(card, bg=C_SURFACE)
        role_row.pack(fill="x", pady=(0, 14))
        tk.Label(role_row, text="Role:", font=F_LABEL, fg=C_TEXT2, bg=C_SURFACE).pack(side="left", padx=(0, 10))
        self._login_role = tk.StringVar(value="Student")
        for role, color in [("Student", C_CYAN), ("Staff", C_GOLD), ("Guest", C_PURPLE), ("Admin", C_CORAL)]:
            tk.Radiobutton(role_row, text=role, variable=self._login_role, value=role,
                bg=C_SURFACE, fg=color, selectcolor=C_RAISED,
                activebackground=C_SURFACE, activeforeground=color,
                font=F_BTN, cursor="hand2").pack(side="left", padx=6)

        self._login_username_label = tk.Label(card, text="Username", font=F_LABEL, fg=C_TEXT2, bg=C_SURFACE)
        self._login_username_label.pack(anchor="w", pady=(0, 4))
        self._login_username = tk.StringVar()
        self._login_username_entry = neon_entry(card, textvariable=self._login_username, width=34)
        self._login_username_entry.pack(fill="x", pady=(0, 12))

        self._login_password_label = tk.Label(card, text="Password", font=F_LABEL, fg=C_TEXT2, bg=C_SURFACE)
        self._login_password_label.pack(anchor="w", pady=(0, 4))
        self._login_password = tk.StringVar()
        neon_entry(card, textvariable=self._login_password, width=34, show="●").pack(fill="x", pady=(0, 18))

        self._login_btn_frame  = neon_button(card, "  LOG  IN  →", self._do_login, accent=C_CYAN, width=28, pady=10)
        self._login_btn_frame.pack(fill="x")
        self._login_btn_widget = self._login_btn_frame.winfo_children()[0]

        self._login_result = tk.Label(card, text="", font=F_SMALL, fg=C_CORAL, bg=C_SURFACE, wraplength=380)
        self._login_result.pack(pady=(10, 0))

        hint = tk.Frame(panel, bg=C_BASE, pady=10)
        hint.pack(fill="x")
        tk.Label(hint, text="No account yet?", font=F_SMALL, fg=C_TEXT3, bg=C_BASE).pack(side="left")
        lnk = tk.Label(hint, text="  Sign up here →", font=F_SMALL, fg=C_MAGENTA, bg=C_BASE, cursor="hand2")
        lnk.pack(side="left")
        lnk.bind("<Button-1>", lambda e: self._show_signup_tab())

        self._login_role.trace_add("write", self._on_login_role_change)
        return panel

    def _on_login_role_change(self, *_):
        role   = self._login_role.get()
        accent = self._role_color(role)
        self._login_card_outer.config(bg=accent)
        self._btn_login.config(bg=accent, fg=C_VOID)
        self._login_btn_frame.config(bg=accent)
        self._login_btn_widget.config(bg=accent)
        label = "Admin ID" if role == "Admin" else "Username"
        self._login_username_label.config(text=label)
        self._login_username_label.pack(anchor="w", pady=(0, 4), before=self._login_password_label)
        self._login_username_entry.pack(fill="x", pady=(0, 12), before=self._login_password_label)

    def _do_login(self):
        username      = self._login_username.get().strip()
        password      = self._login_password.get().strip()
        role_selected = self._login_role.get()

        if not username or not password:
            self._login_result.config(text="Please enter your ID/username and password.", fg=C_CORAL)
            return

        if role_selected == "Admin":
            if username not in ADMIN_ACCOUNTS:
                self._login_result.config(text="Invalid Admin ID.", fg=C_CORAL)
                return
            if ADMIN_ACCOUNTS[username] != password:
                self._login_result.config(text="Incorrect Admin ID or password.", fg=C_CORAL)
                return
            self.destroy()
            SmartParkApp(username=f"Admin_{username}", role="Admin").mainloop()
            return

        ok, role_actual = authenticate_user(username, password)
        if not ok:
            self._login_result.config(text="Incorrect username or password.", fg=C_CORAL)
            return
        if role_actual.lower() != role_selected.lower():
            self._login_result.config(
                text=f"This account is registered as '{role_actual}', not '{role_selected}'.", fg=C_CORAL)
            return

        self.destroy()
        SmartParkApp(username=username, role=role_actual).mainloop()

    def _build_signup_panel(self, parent):
        panel = tk.Frame(parent, bg=C_BASE)
        card_outer, card = neon_frame(panel, accent=C_CYAN, bg=C_SURFACE, padx=28, pady=24)
        card_outer.pack(fill="x")
        self._signup_card_outer = card_outer

        self._signup_title = tk.Label(card, text="Create a new account", font=F_HEAD, fg=C_CYAN, bg=C_SURFACE)
        self._signup_title.pack(anchor="w", pady=(0, 14))

        tk.Label(card, text="Username  (3–20 chars, letters/numbers/_)",
                 font=F_LABEL, fg=C_TEXT2, bg=C_SURFACE).pack(anchor="w", pady=(0, 4))
        self._signup_username = tk.StringVar()
        neon_entry(card, textvariable=self._signup_username, width=34).pack(fill="x", pady=(0, 10))

        tk.Label(card, text="Password  (min 6 characters)",
                 font=F_LABEL, fg=C_TEXT2, bg=C_SURFACE).pack(anchor="w", pady=(0, 4))
        self._signup_password = tk.StringVar()
        neon_entry(card, textvariable=self._signup_password, width=34, show="●").pack(fill="x", pady=(0, 10))

        tk.Label(card, text="Confirm Password",
                 font=F_LABEL, fg=C_TEXT2, bg=C_SURFACE).pack(anchor="w", pady=(0, 4))
        self._signup_confirm = tk.StringVar()
        neon_entry(card, textvariable=self._signup_confirm, width=34, show="●").pack(fill="x", pady=(0, 12))

        role_row = tk.Frame(card, bg=C_SURFACE)
        role_row.pack(fill="x", pady=(0, 16))
        tk.Label(role_row, text="Register as:", font=F_LABEL, fg=C_TEXT2, bg=C_SURFACE).pack(side="left", padx=(0, 10))
        self._signup_role = tk.StringVar(value="Student")
        for role, color in [("Student", C_CYAN), ("Staff", C_GOLD), ("Guest", C_PURPLE)]:
            tk.Radiobutton(role_row, text=role, variable=self._signup_role, value=role,
                bg=C_SURFACE, fg=color, selectcolor=C_RAISED,
                activebackground=C_SURFACE, activeforeground=color,
                font=F_BTN, cursor="hand2").pack(side="left", padx=6)

        self._signup_btn_frame  = neon_button(card, "✔  CREATE  ACCOUNT", self._do_signup, accent=C_CYAN, width=28, pady=10)
        self._signup_btn_frame.pack(fill="x")
        self._signup_btn_widget = self._signup_btn_frame.winfo_children()[0]

        self._signup_result = tk.Label(card, text="", font=F_SMALL, fg=C_LIME, bg=C_SURFACE, wraplength=380)
        self._signup_result.pack(pady=(10, 0))

        hint = tk.Frame(panel, bg=C_BASE, pady=10)
        hint.pack(fill="x")
        tk.Label(hint, text="Already have an account?", font=F_SMALL, fg=C_TEXT3, bg=C_BASE).pack(side="left")
        lnk = tk.Label(hint, text="  Log in here →", font=F_SMALL, fg=C_CYAN, bg=C_BASE, cursor="hand2")
        lnk.pack(side="left")
        lnk.bind("<Button-1>", lambda e: self._show_login_tab())

        self._signup_role.trace_add("write", self._on_signup_role_change)
        return panel

    def _on_signup_role_change(self, *_):
        accent = self._role_color(self._signup_role.get())
        self._signup_card_outer.config(bg=accent)
        self._signup_title.config(fg=accent)
        if self._active_tab.get() == "signup":
            self._btn_signup.config(bg=accent, fg=C_VOID)
        self._signup_btn_frame.config(bg=accent)
        self._signup_btn_widget.config(bg=accent)

    def _do_signup(self):
        ok, msg = register_user(self._signup_username.get(), self._signup_password.get(),
                                self._signup_confirm.get(), self._signup_role.get())
        if ok:
            self._signup_result.config(text=f"✔  {msg}", fg=C_LIME)
            self._login_username.set(self._signup_username.get())
            self._login_password.set("")
            self._login_role.set(self._signup_role.get())
            self.after(1800, self._show_login_tab)
            self._signup_username.set("")
            self._signup_password.set("")
            self._signup_confirm.set("")
        else:
            self._signup_result.config(text=f"✘  {msg}", fg=C_CORAL)


# =============================================================================
# MAIN APPLICATION
# =============================================================================

class SmartParkApp(tk.Tk):
    """Main portal window with sidebar navigation and all feature pages."""

    def __init__(self, username="guest", role="Guest"):
        super().__init__()
        self.current_user  = username
        self.current_role  = role
        self.current_page  = self.show_slots
        self.active_nav    = "show_slots"
        self._nav_buttons  = []
        self.music_on      = False
        self._wallpaper_img   = None
        self._wallpaper_label = None

        setup_files()
        self.title(f"SmartPark  ·  {username}  [{role}]")
        self.geometry("1100x700")
        self.minsize(960, 620)
        self.configure(bg=C_BASE)
        self.resizable(True, True)
        self._configure_ttk_styles()
        self._build_layout()

    # ── TTK styles ────────────────────────────────────────────────────────────

    def _configure_ttk_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Neon.TCombobox",
                        fieldbackground=C_RAISED, background=C_RAISED,
                        foreground=C_TEXT, arrowcolor=C_CYAN,
                        bordercolor=C_BORDER2, lightcolor=C_BORDER2,
                        darkcolor=C_BORDER2, insertcolor=C_CYAN,
                        selectbackground=C_RAISED, selectforeground=C_TEXT,
                        font=F_MONO)
        style.map("Neon.TCombobox",
                  fieldbackground=[("readonly", C_RAISED)],
                  foreground=[("readonly", C_TEXT)],
                  selectbackground=[("readonly", C_RAISED)],
                  selectforeground=[("readonly", C_TEXT)])
        style.configure("Neon.Treeview",
                        background=C_SURFACE, fieldbackground=C_SURFACE,
                        foreground=C_TEXT, rowheight=30,
                        bordercolor=C_BORDER, font=F_MONO)
        style.configure("Neon.Treeview.Heading",
                        background=C_RAISED, foreground=C_CYAN,
                        font=F_BTN, relief="flat", bordercolor=C_BORDER2)
        style.map("Neon.Treeview",
                  background=[("selected", C_CYAN)],
                  foreground=[("selected", C_VOID)])
        style.configure("Neon.Vertical.TScrollbar",
                        background=C_RAISED, troughcolor=C_SURFACE,
                        bordercolor=C_BORDER, arrowcolor=C_CYAN,
                        darkcolor=C_SURFACE, lightcolor=C_SURFACE)

    # ── Layout ────────────────────────────────────────────────────────────────

    def _build_layout(self):
        top = tk.Frame(self, bg=C_VOID, height=TOP_H)
        top.pack(fill="x", side="top")
        top.pack_propagate(False)
        tk.Frame(top, bg=C_CYAN, width=5).pack(side="left", fill="y")
        brand = tk.Frame(top, bg=C_VOID)
        brand.pack(side="left", padx=(16, 0))
        tk.Label(brand, text="🅿  SMARTPARK", font=F_HERO, fg=C_CYAN, bg=C_VOID).pack(side="left")
        tk.Label(brand, text="  CAMPUS CARPARK SYSTEM",
                 font=("Trebuchet MS", 11), fg=C_TEXT2, bg=C_VOID).pack(side="left", pady=(10, 0))

        role_color = ROLE_ACCENT.get(self.current_role, C_TEXT2)
        vip_badge  = "  ★VIP" if is_vip(self.current_user) else ""
        user_lbl   = tk.Label(top,
                              text=f"  {self.current_user}{vip_badge}  [{self.current_role}]  ",
                              font=F_LABEL, fg=role_color, bg=C_VOID, cursor="hand2")
        user_lbl.pack(side="right", padx=4)
        user_lbl.bind("<Button-1>", lambda e: self._open_page(self.show_profile))
        user_lbl.bind("<Enter>", lambda e: user_lbl.config(fg=C_CYAN))
        user_lbl.bind("<Leave>", lambda e: user_lbl.config(fg=role_color))

        self._clock_var = tk.StringVar()
        tk.Label(top, textvariable=self._clock_var,
                 font=F_LABEL, fg=C_TEXT2, bg=C_VOID).pack(side="right", padx=20)
        self._tick_clock()

        tk.Frame(self, bg=C_CYAN, height=2).pack(fill="x", side="top")
        body = tk.Frame(self, bg=C_BASE)
        body.pack(fill="both", expand=True)

        sidebar = tk.Frame(body, bg=C_VOID, width=SIDEBAR_W)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        tk.Frame(body, bg=C_BORDER2, width=1).pack(side="left", fill="y")
        self._build_sidebar(sidebar)

        self.content = tk.Frame(body, bg=C_BASE)
        self.content.pack(side="left", fill="both", expand=True)

        tk.Frame(self, bg=C_BORDER, height=1).pack(fill="x", side="bottom")
        status_bar = tk.Frame(self, bg=C_VOID, height=STATUS_H)
        status_bar.pack(fill="x", side="bottom")
        status_bar.pack_propagate(False)
        tk.Frame(status_bar, bg=C_LIME, width=4).pack(side="left", fill="y")
        self.status_var = tk.StringVar(
            value=f"Welcome, {self.current_user}  ·  Logged in as {self.current_role}")
        tk.Label(status_bar, textvariable=self.status_var,
                 font=F_SMALL, fg=C_TEXT2, bg=C_VOID,
                 anchor="w", padx=12).pack(side="left", fill="both")
        self._music_btn = tk.Button(status_bar, text="MUSIC OFF",
                                    command=self._toggle_music,
                                    bg=C_VOID, fg=C_GOLD, font=F_SMALL,
                                    relief="flat", cursor="hand2",
                                    activebackground=C_RAISED,
                                    activeforeground=C_GOLD, borderwidth=0)
        self._music_btn.pack(side="right", padx=(4, 16))
        tk.Label(status_bar, text="Swinburne University Sarawak",
                 font=F_SMALL, fg=C_TEXT3, bg=C_VOID).pack(side="right", padx=10)

        self.show_slots()

    def _tick_clock(self):
        self._clock_var.set(datetime.datetime.now().strftime("  %A  %H:%M:%S  "))
        self.after(1000, self._tick_clock)

    def _toggle_music(self):
        if os.name != "nt":
            messagebox.showinfo("Music", "MP3 background music is only available on Windows.")
            return
        if not self.music_on:
            ok, msg = start_background_music()
            if not ok:
                messagebox.showerror("Music", msg)
                self._set_status(msg, ok=False)
                return
            self.music_on = True
            self._music_btn.config(text="MUSIC ON", fg=C_LIME)
        else:
            stop_background_music()
            self.music_on = False
            self._music_btn.config(text="MUSIC OFF", fg=C_GOLD)

    def _open_page(self, page_func):
        self.current_page = page_func
        self.active_nav   = page_func.__name__
        self._update_nav_buttons()
        page_func()
        self.content.after_idle(self._apply_wallpaper)

    def _build_sidebar(self, sidebar):
        self._nav_buttons = []
        logo_area = tk.Frame(sidebar, bg=C_VOID, pady=20)
        logo_area.pack(fill="x")
        tk.Label(logo_area, text="N A V I G A T I O N",
                 font=("Trebuchet MS", 8, "bold"), fg=C_TEXT3, bg=C_VOID).pack(pady=(0, 10))
        tk.Frame(logo_area, bg=C_BORDER2, height=1).pack(fill="x", padx=16)

        nav_items = [
            ("🅿",  "VIEW  SLOTS",       self.show_slots,          C_CYAN),
            ("＋",  "RESERVE  SLOT",     self.show_reserve,        C_LIME),
            ("✕",   "CANCEL  BOOKING",   self.show_cancel,         C_CORAL),
            ("◎",   "MY  RECORDS",       self.show_records,        C_GOLD),
            ("◆",   "SMART  RECOMMEND",  self.show_recommendation, C_MAGENTA),
            ("⏱",  "PEAK  HOURS",        self.show_peak_hours,     C_ORANGE),
            ("★",   "REVIEWS",           self.show_reviews,        C_GOLD),
            ("♛",   "VIP  SUBSCRIPTION", self.show_vip,            C_PURPLE),
        ]
        if self.current_role == "Admin":
            nav_items.insert(4, ("▦", "ADMIN  REPORT", self.show_report, C_PURPLE))
        for icon, label, cmd, accent in nav_items:
            self._nav_btn(sidebar, icon, label, cmd, accent)

        tk.Frame(sidebar, bg=C_BORDER, height=1).pack(fill="x", padx=16, pady=(16, 8))
        neon_button(sidebar, "⏻  LOG  OUT", self._do_logout,
                    accent=C_CORAL, width=18, pady=6).pack(padx=14, pady=(0, 8))
        tk.Label(sidebar, text="FST10014  ·  Group 9",
                 font=("Consolas", 8), fg=C_TEXT3, bg=C_VOID).pack(pady=(0, 12))

    def _nav_btn(self, parent, icon, label, command, accent):
        page_name = command.__name__
        f = tk.Frame(parent, bg=C_VOID, cursor="hand2")
        f.pack(fill="x")
        indicator = tk.Frame(f, bg=C_VOID, width=4)
        indicator.pack(side="left", fill="y")
        btn = tk.Button(f, text=f"  {icon}   {label}",
                        command=lambda: self._open_page(command),
                        bg=C_VOID, fg=C_TEXT2, font=("Trebuchet MS", 9, "bold"),
                        relief="flat", cursor="hand2", anchor="w",
                        padx=12, pady=11, activebackground=C_SURFACE,
                        activeforeground=accent, borderwidth=0)
        btn.pack(side="left", fill="x", expand=True)

        def paint(active):
            if active:
                btn.config(bg=C_SURFACE, fg=accent)
                indicator.config(bg=accent)
            else:
                btn.config(bg=C_VOID, fg=C_TEXT2)
                indicator.config(bg=C_VOID)

        btn.bind("<Enter>", lambda e: (btn.config(bg=C_SURFACE, fg=accent), indicator.config(bg=accent)))
        btn.bind("<Leave>", lambda e: paint(self.active_nav == page_name))
        f.bind("<Enter>",   lambda e: (btn.config(bg=C_SURFACE, fg=accent), indicator.config(bg=accent)))
        f.bind("<Leave>",   lambda e: paint(self.active_nav == page_name))
        self._nav_buttons.append({"page": page_name, "paint": paint})
        paint(self.active_nav == page_name)

    def _update_nav_buttons(self):
        for item in getattr(self, "_nav_buttons", []):
            item["paint"](item["page"] == self.active_nav)

    def _clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()
        self._wallpaper_label = None

    def _set_status(self, msg, ok=True):
        self.status_var.set(f"  ●  {msg}")

    def _do_logout(self):
        stop_background_music()
        self.destroy()
        LoginWindow().mainloop()

    # ── Wallpaper ─────────────────────────────────────────────────────────────

    def _apply_wallpaper(self):
        if not _PIL_AVAILABLE or not is_vip(self.current_user):
            return
        path = load_wallpaper_path(self.current_user)
        if not path or not os.path.exists(path):
            return
        try:
            if self._wallpaper_label:
                try:
                    self._wallpaper_label.destroy()
                except Exception:
                    pass
                self._wallpaper_label = None
            img     = Image.open(path).convert("RGB")
            img     = img.resize((900, 700), Image.LANCZOS)
            base    = Image.new("RGB", img.size, (8, 15, 30))
            blended = Image.blend(base, img, alpha=0.35)
            self._wallpaper_img   = ImageTk.PhotoImage(blended)
            self._wallpaper_label = tk.Label(self.content,
                                             image=self._wallpaper_img, bg=C_BASE, bd=0)
            self._wallpaper_label.place(x=0, y=0, relwidth=1, relheight=1)
            self.content.after_idle(self._lower_wallpaper)
        except Exception:
            pass

    def _lower_wallpaper(self):
        if self._wallpaper_label:
            try:
                self._wallpaper_label.lower()
            except Exception:
                pass
    # =========================================================================
    # PAGE: VIP SUBSCRIPTION  (NEW v6)
    # =========================================================================

    def show_vip(self):
        """VIP subscription page — shows benefits and one-time purchase flow."""
        self._clear_content()
        f = tk.Frame(self.content, bg=C_BASE, padx=28, pady=22)
        f.pack(fill="both", expand=True)
        section_header(f, "VIP  SUBSCRIPTION", C_PURPLE, "♛")

        already_vip = is_vip(self.current_user)

        # ── Status banner ─────────────────────────────────────────────────────
        if already_vip:
            banner_outer, banner = neon_frame(f, accent=C_PURPLE, bg="#0f001a",
                                              padx=24, pady=18)
            banner_outer.pack(fill="x", pady=(0, 20))
            tk.Label(banner, text="★  YOU ARE A VIP MEMBER  ★",
                     font=("Impact", 20), fg=C_PURPLE, bg="#0f001a").pack()
            tk.Label(banner, text="All VIP privileges are active on your account.",
                     font=F_LABEL, fg=C_TEXT2, bg="#0f001a").pack(pady=(6, 0))
        else:
            banner_outer, banner = neon_frame(f, accent=C_BORDER2, bg=C_SURFACE,
                                              padx=24, pady=18)
            banner_outer.pack(fill="x", pady=(0, 20))
            tk.Label(banner, text="Upgrade to VIP for a one-time fee",
                     font=F_HEAD, fg=C_TEXT2, bg=C_SURFACE).pack(anchor="w")
            tk.Label(banner, text=f"RM {VIP_PRICE:.2f}  — per 6 months",
                     font=("Impact", 22), fg=C_GOLD, bg=C_SURFACE).pack(anchor="w", pady=(4, 0))

        # ── Benefits list ─────────────────────────────────────────────────────
        benefits_outer, benefits = neon_frame(f, accent=C_PURPLE, bg=C_SURFACE,
                                              padx=24, pady=20)
        benefits_outer.pack(fill="x", pady=(0, 20))
        tk.Label(benefits, text="VIP BENEFITS", font=F_HEAD,
                 fg=C_PURPLE, bg=C_SURFACE).pack(anchor="w", pady=(0, 14))

        perks = [
            ("♛", "Priority Zone D",
             "Exclusive access to Zone D — 5 reserved priority slots. No queue, instant availability."),
            ("💰", "50% Parking Discount",
             f"Pay RM {RATE_VIP:.2f}/hour instead of RM {RATE_NORMAL:.2f}/hour on all reservations."),
        ]
        for icon, title, desc in perks:
            perk_row = tk.Frame(benefits, bg=C_RAISED, padx=14, pady=12)
            perk_row.pack(fill="x", pady=4)
            tk.Label(perk_row, text=icon, font=("Consolas", 18),
                     fg=C_PURPLE, bg=C_RAISED).pack(side="left", padx=(0, 12))
            right = tk.Frame(perk_row, bg=C_RAISED)
            right.pack(side="left", fill="x", expand=True)
            tk.Label(right, text=title, font=F_HEAD,
                     fg=C_TEXT, bg=C_RAISED).pack(anchor="w")
            tk.Label(right, text=desc, font=F_SMALL,
                     fg=C_TEXT2, bg=C_RAISED, wraplength=560, justify="left").pack(anchor="w")

        # ── Purchase button (only if not already VIP) ─────────────────────────
        if not already_vip:
            tk.Frame(f, bg=C_BORDER2, height=1).pack(fill="x", pady=(0, 16))
            btn_row = tk.Frame(f, bg=C_BASE)
            btn_row.pack(anchor="w")
            neon_button(btn_row, f"♛  SUBSCRIBE — RM {VIP_PRICE:.2f} / 6 months",
                        self._do_vip_purchase,
                        accent=C_PURPLE, width=30, pady=12).pack(side="left")
            self._vip_result = tk.Label(f, text="", font=F_LABEL,
                                        fg=C_LIME, bg=C_BASE, pady=8)
            self._vip_result.pack(anchor="w")
        else:
            tk.Frame(f, bg=C_BORDER2, height=1).pack(fill="x", pady=(0, 16))

        self._set_status("VIP Subscription  ·  One-time purchase")

    def _do_vip_purchase(self):
        """Simulate the VIP one-time payment."""
        confirm = messagebox.askyesno(
            "Confirm VIP Purchase",
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"  VIP SUBSCRIPTION\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"  Account   : {self.current_user}\n"
            f"  Type      : 6-month subscription\n"
            f"  Amount    : RM {VIP_PRICE:.2f}\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"Confirm payment of RM {VIP_PRICE:.2f}?")
        if not confirm:
            self._vip_result.config(text="✘  Purchase cancelled.", fg=C_CORAL)
            return

        grant_vip(self.current_user)
        record_payment(self.current_user, "vip_subscription", VIP_PRICE,
                       "VIP 6-month subscription")
        messagebox.showinfo(
            "VIP Activated!",
            f"★ Welcome to VIP, {self.current_user}! ★\n\n"
            f"Zone D and all VIP privileges are now active.\n"
            f"Visit your Profile to update your bio and status.")
        # Rebuild to update topbar badge and sidebar
        page = self.show_vip
        for w in self.winfo_children():
            w.destroy()
        self.configure(bg=C_BASE)
        self._configure_ttk_styles()
        self._build_layout()
        self._open_page(page)

    # =========================================================================
    # PAGE: PROFILE  (NEW v6)
    # =========================================================================

    def show_profile(self):
        """Profile page — picture, bio, status, payment history."""
        self._clear_content()
        f = tk.Frame(self.content, bg=C_BASE, padx=28, pady=22)
        f.pack(fill="both", expand=True)

        role_color = ROLE_ACCENT.get(self.current_role, C_CYAN)
        vip_flag   = is_vip(self.current_user)
        prof       = load_profile(self.current_user)

        section_header(f, "MY  PROFILE", role_color, "◉")

        # ── Main profile card ─────────────────────────────────────────────────
        card_outer, card = neon_frame(f, accent=role_color, bg=C_SURFACE,
                                      padx=28, pady=24)
        card_outer.pack(fill="x", pady=(0, 20))

        card_cols = tk.Frame(card, bg=C_SURFACE)
        card_cols.pack(fill="x")

        # Info fields
        info_col = tk.Frame(card_cols, bg=C_SURFACE)
        info_col.pack(side="left", fill="both", expand=True)

        # Username (read-only)
        tk.Label(info_col, text="Username", font=F_LABEL,
                 fg=C_TEXT3, bg=C_SURFACE).pack(anchor="w")
        un_row = tk.Frame(info_col, bg=C_SURFACE)
        un_row.pack(fill="x", pady=(2, 10))
        tk.Label(un_row, text=self.current_user,
                 font=("Trebuchet MS", 14, "bold"), fg=role_color,
                 bg=C_SURFACE).pack(side="left")
        if vip_flag:
            tk.Label(un_row, text="  ★ VIP",
                     font=("Trebuchet MS", 11, "bold"), fg=C_PURPLE,
                     bg=C_SURFACE).pack(side="left")

        # Role (read-only)
        tk.Label(info_col, text="Role", font=F_LABEL,
                 fg=C_TEXT3, bg=C_SURFACE).pack(anchor="w")
        tk.Label(info_col, text=self.current_role,
                 font=F_LABEL, fg=C_TEXT2, bg=C_SURFACE).pack(anchor="w", pady=(2, 10))

        # Status
        tk.Label(info_col, text="Status", font=F_LABEL,
                 fg=C_TEXT3, bg=C_SURFACE).pack(anchor="w")
        self._prof_status = tk.StringVar(value=prof.get("status", "Available"))
        status_row = tk.Frame(info_col, bg=C_SURFACE)
        status_row.pack(fill="x", pady=(2, 10))
        for s_val, s_col in [("Available", C_LIME), ("Busy", C_CORAL), ("Away", C_GOLD)]:
            tk.Radiobutton(status_row, text=s_val, variable=self._prof_status,
                           value=s_val, bg=C_SURFACE, fg=s_col,
                           selectcolor=C_RAISED, activebackground=C_SURFACE,
                           activeforeground=s_col, font=F_BTN,
                           cursor="hand2").pack(side="left", padx=(0, 8))

        # Bio
        tk.Label(info_col, text="Bio", font=F_LABEL,
                 fg=C_TEXT3, bg=C_SURFACE).pack(anchor="w")
        self._prof_bio = tk.Text(info_col, height=3, width=46,
                                 bg=C_RAISED, fg=C_TEXT, insertbackground=role_color,
                                 relief="flat", font=F_MONO,
                                 highlightthickness=1,
                                 highlightbackground=C_BORDER2,
                                 highlightcolor=role_color)
        self._prof_bio.pack(fill="x", pady=(2, 0))
        self._prof_bio.insert("1.0", prof.get("bio", ""))

        # ── Save button ───────────────────────────────────────────────────────
        btn_row = tk.Frame(f, bg=C_BASE)
        btn_row.pack(anchor="w", pady=(0, 16))
        neon_button(btn_row, "✔  SAVE  PROFILE", self._do_save_profile,
                    accent=role_color, width=20, pady=9).pack(side="left")
        self._prof_result = tk.Label(btn_row, text="", font=F_SMALL,
                                     fg=C_LIME, bg=C_BASE, padx=14)
        self._prof_result.pack(side="left")

        # ── Payment history ───────────────────────────────────────────────────
        tk.Label(f, text="PAYMENT  HISTORY", font=("Trebuchet MS", 10, "bold"),
                 fg=C_TEXT2, bg=C_BASE).pack(anchor="w", pady=(0, 8))

        payments = get_user_payments(self.current_user)
        ph_outer, ph_frame = neon_frame(f, accent=C_GOLD, bg=C_SURFACE)
        ph_outer.pack(fill="both", expand=True)

        if not payments:
            tk.Label(ph_frame, text="No payment records yet.",
                     font=F_LABEL, fg=C_TEXT3, bg=C_SURFACE, pady=16).pack()
        else:
            cols = ("ID", "Type", "Amount (RM)", "Description", "Date")
            tree = ttk.Treeview(ph_frame, columns=cols,
                                show="headings", style="Neon.Treeview")
            widths = [80, 130, 110, 260, 140]
            for col, w in zip(cols, widths):
                tree.heading(col, text=col)
                tree.column(col, width=w, anchor="center")
            for p in reversed(payments):
                tree.insert("", "end", values=(
                    p["id"], p["type"], p["amount"],
                    p["description"], p["time"]))
            vsb = ttk.Scrollbar(ph_frame, orient="vertical",
                                command=tree.yview, style="Neon.Vertical.TScrollbar")
            tree.configure(yscrollcommand=vsb.set)
            tree.pack(side="left", fill="both", expand=True)
            vsb.pack(side="right", fill="y")

            # Total
            total = sum(float(p["amount"]) for p in payments)
            tk.Label(f, text=f"Total spent:  RM {total:.2f}",
                     font=F_LABEL, fg=C_GOLD, bg=C_BASE).pack(anchor="e", pady=(4, 0))

        self._set_status(f"Profile  ·  {self.current_user}  [{self.current_role}]")

    def _do_save_profile(self):
        """Save profile data (bio and status)."""
        bio    = self._prof_bio.get("1.0", "end").strip()
        status = self._prof_status.get()
        prof   = load_profile(self.current_user)
        save_profile(self.current_user, prof.get("pic_path", ""), bio, status)
        self._prof_result.config(text="✔  Profile saved!", fg=C_LIME)
        self._set_status("Profile updated.")

    # =========================================================================
    # PAGE: VIEW SLOTS  (unchanged)
    # =========================================================================

    def show_slots(self):
        self._clear_content()
        f = tk.Frame(self.content, bg=C_BASE, padx=28, pady=22)
        f.pack(fill="both", expand=True)
        section_header(f, "PARKING SLOT AVAILABILITY", C_CYAN, "🅿")
        ghost_button(f, "↻  REFRESH", self.show_slots,
                     accent=C_CYAN, width=14, pady=5).pack(anchor="ne", pady=(0, 16))

        slots = get_all_slots()
        zones = {}
        for slot, status in slots:
            zones.setdefault(slot[0], []).append((slot, status))

        grid_f = tk.Frame(f, bg=C_BASE)
        grid_f.pack(fill="both", expand=True)

        sorted_zones = sorted(zones.keys())
        for col_idx, zone in enumerate(sorted_zones):
            accent = ZONE_COLORS.get(zone, C_CYAN)
            zbg    = ZONE_BG.get(zone, C_SURFACE)
            avail_count = sum(1 for _, s in zones[zone] if s == "Available")
            total_count = len(zones[zone])
            is_vip_zone = (zone == VIP_ZONE)

            col_outer, col_inner = neon_frame(
                grid_f, accent=accent, bg=zbg, padx=16, pady=16)
            col_outer.grid(row=0, column=col_idx,
                           padx=(0, 16) if col_idx < len(sorted_zones) - 1 else 0,
                           sticky="nsew")
            grid_f.grid_columnconfigure(col_idx, weight=1)

            heading_row = tk.Frame(col_inner, bg=zbg)
            heading_row.pack(fill="x", pady=(0, 10))
            zone_label = f"ZONE  {zone}"
            if is_vip_zone:
                zone_label = f"★  ZONE  {zone}  (VIP)"
            tk.Label(heading_row, text=zone_label,
                     font=F_TITLE, fg=accent, bg=zbg).pack(side="left")
            chip_bg = C_LIME if avail_count > 0 else C_CORAL
            tk.Label(heading_row, text=f"  {avail_count}/{total_count}  ",
                     font=("Trebuchet MS", 9, "bold"),
                     bg=chip_bg, fg=C_VOID, padx=6, pady=2).pack(side="right")

            if is_vip_zone:
                tk.Label(col_inner, text="Priority lane — VIP members only",
                         font=F_SMALL, fg=C_PURPLE, bg=zbg).pack(anchor="w", pady=(0, 6))

            bar_bg = tk.Frame(col_inner, bg=C_BORDER, height=5)
            bar_bg.pack(fill="x", pady=(0, 12))
            bar_bg.pack_propagate(False)
            ratio = avail_count / total_count if total_count else 0
            tk.Frame(bar_bg,
                     bg=C_LIME if ratio > 0.5 else (C_GOLD if ratio > 0.2 else C_CORAL),
                     height=5).place(relx=0, rely=0, relwidth=ratio, relheight=1)

            for slot, status in zones[zone]:
                is_avail = status == "Available"
                row_bg   = C_RAISED if is_avail else C_SURFACE
                dot_col  = C_LIME   if is_avail else C_CORAL
                txt_col  = C_TEXT   if is_avail else C_TEXT2
                row = tk.Frame(col_inner, bg=row_bg, pady=5, padx=12)
                row.pack(fill="x", pady=2)
                tk.Label(row, text="●", fg=dot_col, bg=row_bg,
                         font=("Consolas", 8)).pack(side="left")
                tk.Label(row, text=f"  {slot}",
                         fg=txt_col, bg=row_bg, font=F_MONO).pack(side="left")
                tk.Label(row, text=status,
                         fg=dot_col, bg=row_bg, font=F_SMALL).pack(side="right")

        self._set_status(f"Live view  ·  {len(slots)} slots across {len(zones)} zones  ·  Zone D = VIP only")

    # =========================================================================
    # PAGE: RESERVE  (v5.0 — licence plate field + calendar date picker)
    # =========================================================================

    def show_reserve(self):
        self._clear_content()
        f = tk.Frame(self.content, bg=C_BASE, padx=28, pady=22)
        f.pack(fill="both", expand=True)
        section_header(f, "RESERVE A PARKING SLOT", C_LIME, "＋")

        # Show active booking warning if user already has one
        if user_has_active_booking(self.current_user):
            warn_outer, warn = neon_frame(f, accent=C_CORAL, bg=C_SURFACE,
                                          padx=20, pady=14)
            warn_outer.pack(fill="x", pady=(0, 16))
            tk.Label(warn, text="⚠  You already have an active booking.",
                     font=F_BTN, fg=C_CORAL, bg=C_SURFACE).pack(anchor="w")
            tk.Label(warn, text="Cancel your current booking before making a new one.",
                     font=F_LABEL, fg=C_TEXT2, bg=C_SURFACE).pack(anchor="w")
            return

        outer, form = neon_frame(f, accent=C_LIME, bg=C_SURFACE, padx=28, pady=24)
        outer.pack(anchor="nw")

        # Pre-fill username (read-only display)
        info_row = tk.Frame(form, bg=C_SURFACE)
        info_row.pack(fill="x", pady=(0, 14))
        tk.Label(info_row, text=f"Booking for:  {self.current_user}  [{self.current_role}]",
                 font=F_LABEL, fg=C_CYAN, bg=C_SURFACE).pack(anchor="w")

        # ── Licence Plate field ───────────────────────────────────────────────
        plate_row = tk.Frame(form, bg=C_SURFACE)
        plate_row.pack(fill="x", pady=7)
        tk.Label(plate_row, text="Vehicle Licence Plate", font=F_LABEL,
                 fg=C_TEXT2, bg=C_SURFACE, width=24, anchor="w").pack(side="left")

        plate_inner = tk.Frame(plate_row, bg=C_SURFACE)
        plate_inner.pack(side="left")

        self._res_plate = tk.StringVar()

        neon_entry(plate_inner, textvariable=self._res_plate,
                   width=20).pack(side="left")
        tk.Label(plate_inner, text="(e.g. ABC1234)", font=("Consolas", 8),
                 fg=C_TEXT3, bg=C_SURFACE).pack(side="left", padx=(8, 0))

        # ── Parking Zone dropdown ─────────────────────────────────────────────
        row = tk.Frame(form, bg=C_SURFACE)
        row.pack(fill="x", pady=7)
        tk.Label(row, text="Parking Zone", font=F_LABEL,
                 fg=C_TEXT2, bg=C_SURFACE, width=24, anchor="w").pack(side="left")
        self._res_zone = tk.StringVar(value="A")
        zone_choices = VALID_ZONES + [VIP_ZONE] if is_vip(self.current_user) else VALID_ZONES
        zone_combo = ttk.Combobox(row, textvariable=self._res_zone,
                     values=zone_choices, width=10,
                     state="readonly", style="Neon.TCombobox")
        zone_combo.pack(side="left")
        if is_vip(self.current_user):
            tk.Label(row, text="  ★ Zone D available (VIP)", font=F_SMALL,
                     fg=C_PURPLE, bg=C_SURFACE).pack(side="left", padx=(8, 0))

        # ── Fee preview ───────────────────────────────────────────────────────
        fee_row = tk.Frame(form, bg=C_SURFACE)
        fee_row.pack(fill="x", pady=(4, 0))
        self._fee_preview = tk.Label(fee_row, text="Fee: —", font=F_LABEL,
                                     fg=C_GOLD, bg=C_SURFACE)
        self._fee_preview.pack(anchor="w")

        def _update_fee_preview(*_):
            s = self._res_start.get().strip()
            e = self._res_end.get().strip()
            try:
                hours, fee = calculate_fee(s, e, is_vip(self.current_user))
                if hours > 0:
                    rate_note = "(VIP 50% off)" if is_vip(self.current_user) else ""
                    self._fee_preview.config(
                        text=f"Estimated Fee:  RM {fee:.2f}  ({hours:.1f} hr)  {rate_note}",
                        fg=C_PURPLE if is_vip(self.current_user) else C_GOLD)
                else:
                    self._fee_preview.config(text="Fee: —", fg=C_GOLD)
            except Exception:
                self._fee_preview.config(text="Fee: —", fg=C_GOLD)

        # ── Calendar date picker ──────────────────────────────────────────────
        cal_row = tk.Frame(form, bg=C_SURFACE)
        cal_row.pack(fill="x", pady=7)
        tk.Label(cal_row, text="Date", font=F_LABEL,
                 fg=C_TEXT2, bg=C_SURFACE, width=24, anchor="w").pack(side="left")

        today = datetime.date.today()
        self._res_date = tk.StringVar(value=today.strftime("%Y-%m-%d"))
        self._cal_year  = today.year
        self._cal_month = today.month

        # Container that will be (re)built by _render_calendar
        cal_host = tk.Frame(form, bg=C_SURFACE)
        cal_host.pack(fill="x", pady=(4, 0))
        self._cal_host = cal_host
        self._render_calendar()

        # Show selected date as text
        self._date_label = tk.Label(form,
                                    textvariable=self._res_date,
                                    font=("Consolas", 10, "bold"),
                                    fg=C_LIME, bg=C_SURFACE)
        self._date_label.pack(anchor="w", pady=(2, 8))

        # ── Start / End time ──────────────────────────────────────────────────
        # Structured HH : MM spinboxes
        # HH = 00–23 (24-hour), MM = 00–59
        # Only numbers allowed; when today is selected, start time must be
        # later than the current clock time.
        self._res_start = tk.StringVar(value="08:00")
        self._res_end   = tk.StringVar(value="10:00")

        def _make_time_widget(parent, time_var, default_hh, default_mm):
            """
            Build a  [HH] : [MM]  spinbox pair.
            - Only digit keypresses are accepted.
            - HH clamps to 00–23, MM clamps to 00–59.
            - Writes HH:MM back to time_var on every change.
            """
            frame = tk.Frame(parent, bg=C_SURFACE)

            hh_var = tk.StringVar(value=f"{default_hh:02d}")
            mm_var = tk.StringVar(value=f"{default_mm:02d}")

            spin_cfg = dict(
                bg=C_RAISED, fg=C_TEXT,
                buttonbackground=C_BORDER2,
                relief="flat", font=F_MONO,
                highlightthickness=1,
                highlightbackground=C_BORDER2,
                highlightcolor=C_CYAN,
                insertbackground=C_CYAN,
                width=3, justify="center",
            )

            def _sync(*_):
                """Clamp values and write HH:MM back to time_var."""
                try:
                    hh = max(0, min(23, int(hh_var.get())))
                except ValueError:
                    hh = default_hh
                try:
                    mm = max(0, min(59, int(mm_var.get())))
                except ValueError:
                    mm = default_mm
                hh_var.set(f"{hh:02d}")
                mm_var.set(f"{mm:02d}")
                time_var.set(f"{hh:02d}:{mm:02d}")

            def _digits_only(action, new_val):
                """Validation callback — allow only digit characters."""
                if action == "1":   # insert
                    return new_val.isdigit()
                return True

            vcmd = (self.register(_digits_only), "%d", "%P")

            hh_spin = tk.Spinbox(
                frame, from_=0, to=23, textvariable=hh_var,
                command=_sync, format="%02.0f",
                validate="key", validatecommand=vcmd,
                **spin_cfg)
            hh_spin.pack(side="left")
            hh_spin.bind("<FocusOut>", _sync)
            hh_spin.bind("<Return>",   _sync)

            tk.Label(frame, text=":", font=("Consolas", 12, "bold"),
                     fg=C_TEXT2, bg=C_SURFACE).pack(side="left", padx=2)

            mm_spin = tk.Spinbox(
                frame, from_=0, to=59, textvariable=mm_var,
                command=_sync, format="%02.0f",
                validate="key", validatecommand=vcmd,
                **spin_cfg)
            mm_spin.pack(side="left")
            mm_spin.bind("<FocusOut>", _sync)
            mm_spin.bind("<Return>",   _sync)

            return frame

        time_row = tk.Frame(form, bg=C_SURFACE)
        time_row.pack(fill="x", pady=7)

        tk.Label(time_row, text="Start Time (HH:MM)", font=F_LABEL,
                 fg=C_TEXT2, bg=C_SURFACE, width=24, anchor="w").pack(side="left")
        _make_time_widget(time_row, self._res_start, 8, 0).pack(side="left")

        tk.Label(time_row, text="   End Time (HH:MM)", font=F_LABEL,
                 fg=C_TEXT2, bg=C_SURFACE).pack(side="left", padx=(12, 0))
        _make_time_widget(time_row, self._res_end, 10, 0).pack(side="left")

        # Wire fee preview to time changes
        self._res_start.trace_add("write", _update_fee_preview)
        self._res_end.trace_add("write",   _update_fee_preview)
        _update_fee_preview()  # initial display

        tk.Frame(form, bg=C_BORDER2, height=1).pack(fill="x", pady=(16, 12))

        neon_button(form, "✔  RESERVE SLOT",
                    self._do_reserve_action,
                    accent=C_LIME, width=20, pady=9).pack(anchor="w")

        self._res_result = tk.Label(form, text="", font=F_LABEL,
                                    bg=C_SURFACE, fg=C_LIME, wraplength=460, pady=10)
        self._res_result.pack(anchor="w")

    def _render_calendar(self):
        """Draw (or redraw) the inline mini-calendar for the current month."""
        for w in self._cal_host.winfo_children():
            w.destroy()

        today      = datetime.date.today()
        year       = self._cal_year
        month      = self._cal_month
        month_name = datetime.date(year, month, 1).strftime("%B %Y")

        # ── Navigation row ────────────────────────────────────────────────────
        nav = tk.Frame(self._cal_host, bg=C_SURFACE)
        nav.pack(anchor="w")

        def prev_month():
            if self._cal_month == 1:
                self._cal_year  -= 1
                self._cal_month  = 12
            else:
                self._cal_month -= 1
            self._render_calendar()

        def next_month():
            if self._cal_month == 12:
                self._cal_year  += 1
                self._cal_month  = 1
            else:
                self._cal_month += 1
            self._render_calendar()

        tk.Button(nav, text="◀", command=prev_month,
                  bg=C_RAISED, fg=C_LIME, font=("Consolas", 9),
                  relief="flat", cursor="hand2", padx=6, pady=2,
                  borderwidth=0, activebackground=C_BORDER2,
                  activeforeground=C_LIME).pack(side="left")
        tk.Label(nav, text=f"  {month_name}  ", font=("Trebuchet MS", 10, "bold"),
                 fg=C_LIME, bg=C_SURFACE).pack(side="left")
        tk.Button(nav, text="▶", command=next_month,
                  bg=C_RAISED, fg=C_LIME, font=("Consolas", 9),
                  relief="flat", cursor="hand2", padx=6, pady=2,
                  borderwidth=0, activebackground=C_BORDER2,
                  activeforeground=C_LIME).pack(side="left")

        # ── Day-of-week headers ───────────────────────────────────────────────
        grid = tk.Frame(self._cal_host, bg=C_SURFACE)
        grid.pack(anchor="w", pady=(6, 0))

        for ci, day in enumerate(["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]):
            color = C_CORAL if ci >= 5 else C_TEXT3
            tk.Label(grid, text=day, width=4, font=("Consolas", 8, "bold"),
                     fg=color, bg=C_SURFACE, anchor="center").grid(row=0, column=ci, padx=1)

        # ── Date buttons ──────────────────────────────────────────────────────
        import calendar
        first_weekday, num_days = calendar.monthrange(year, month)
        # first_weekday: 0 = Monday … 6 = Sunday
        col = first_weekday
        row_i = 1
        selected_str = self._res_date.get()

        for day in range(1, num_days + 1):
            date_obj = datetime.date(year, month, day)
            date_str = date_obj.strftime("%Y-%m-%d")
            is_past     = date_obj < today
            is_today    = date_obj == today
            is_selected = date_str == selected_str
            is_weekend  = col >= 5

            if is_selected:
                bg_col, fg_col = C_LIME, C_VOID
            elif is_today:
                bg_col, fg_col = C_BORDER2, C_LIME
            elif is_past:
                bg_col, fg_col = C_SURFACE, C_TEXT3
            elif is_weekend:
                bg_col, fg_col = C_SURFACE, C_CORAL
            else:
                bg_col, fg_col = C_SURFACE, C_TEXT

            btn = tk.Button(
                grid, text=str(day), width=3,
                bg=bg_col, fg=fg_col,
                font=("Consolas", 9),
                relief="flat", borderwidth=0,
                padx=2, pady=3,
                activebackground=C_BORDER2, activeforeground=C_LIME,
                cursor="arrow" if is_past else "hand2",
                state="disabled" if is_past else "normal")
            # Capture date_str in closure
            if not is_past:
                btn.config(command=lambda ds=date_str: self._on_cal_select(ds))
            btn.grid(row=row_i, column=col, padx=1, pady=1)

            col += 1
            if col == 7:
                col = 0
                row_i += 1

    def _on_cal_select(self, date_str):
        """Called when user clicks a calendar date button."""
        self._res_date.set(date_str)
        self._render_calendar()   # redraw to highlight selection

    def _do_reserve_action(self):
        """Validate inputs, show payment confirmation, then call do_reserve."""
        plate = self._res_plate.get().strip()

        if not plate:
            messagebox.showerror("Validation", "Please enter a vehicle licence plate.")
            return

        zone       = self._res_zone.get()
        date       = self._res_date.get().strip()
        start_time = self._res_start.get().strip()
        end_time   = self._res_end.get().strip()

        # Date is always valid since it comes from the calendar, but double-check
        try:
            datetime.datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Validation", "Invalid date selected.")
            return

        # If today is selected, start time must be later than the current time
        today_str = datetime.date.today().strftime("%Y-%m-%d")
        if date == today_str:
            now_hhmm = datetime.datetime.now().strftime("%H:%M")
            if start_time <= now_hhmm:
                messagebox.showerror(
                    "Validation",
                    f"Start time {start_time} has already passed.\n"
                    f"Current time is {now_hhmm}. Please choose a later start time.")
                return
            if end_time <= now_hhmm:
                messagebox.showerror(
                    "Validation",
                    f"End time {end_time} has already passed.\n"
                    f"Current time is {now_hhmm}. Please choose a later end time.")
                return

        # Calculate fee and show payment dialog
        try:
            hours, fee = calculate_fee(start_time, end_time, is_vip(self.current_user))
        except Exception:
            messagebox.showerror("Validation", "Invalid time values.")
            return

        if hours <= 0:
            messagebox.showerror("Validation", "End time must be later than start time.")
            return

        rate_note  = "VIP rate (50% off)" if is_vip(self.current_user) else "Standard rate"
        vip_zone_note = "  ★ Priority Zone D" if zone == VIP_ZONE else ""
        confirm = messagebox.askyesno(
            "Confirm Payment",
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"  PAYMENT SUMMARY\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"  Vehicle   : {plate}\n"
            f"  Zone      : {zone}{vip_zone_note}\n"
            f"  Date      : {date}\n"
            f"  Time      : {start_time} – {end_time}\n"
            f"  Duration  : {hours:.1f} hour(s)\n"
            f"  Rate      : {rate_note}\n"
            f"  Total Fee : RM {fee:.2f}\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"Proceed with payment?")
        if not confirm:
            self._res_result.config(text="✘  Payment cancelled.", fg=C_CORAL)
            return

        ok, msg, hours_actual, fee_actual = do_reserve(
            self.current_user, plate, zone, date, start_time, end_time)

        if ok:
            # Record the payment
            pay_desc = f"Parking {zone} {start_time}-{end_time} {date}"
            record_payment(self.current_user, "reservation", fee_actual, pay_desc)
            self._res_result.config(
                text=f"✔  {msg}  |  Paid RM {fee_actual:.2f}", fg=C_LIME)
            self._set_status(f"{msg}  |  RM {fee_actual:.2f} charged")
            self._res_plate.set("")
        else:
            self._res_result.config(text=f"✘  {msg}", fg=C_CORAL)
            self._set_status(msg, ok=False)

    # =========================================================================
    # PAGE: CANCEL  (UPDATED — Feature 4: cancel by Booking ID)
    # =========================================================================

    def show_cancel(self):
        self._clear_content()
        f = tk.Frame(self.content, bg=C_BASE, padx=28, pady=22)
        f.pack(fill="both", expand=True)
        section_header(f, "CANCEL A RESERVATION", C_CORAL, "✕")

        outer, form = neon_frame(f, accent=C_CORAL, bg=C_SURFACE, padx=28, pady=24)
        outer.pack(anchor="nw")

        # Show current bookings for reference
        records = get_all_records() if self.current_role == "Admin" else get_user_records(self.current_user)
        if records:
            list_title = "All active bookings:" if self.current_role == "Admin" else "Your active bookings:"
            tk.Label(form, text=list_title, font=F_LABEL,
                     fg=C_TEXT2, bg=C_SURFACE).pack(anchor="w", pady=(0, 8))
            for r in records:
                owner = f"  {r['name']}  ·" if self.current_role == "Admin" else ""
                info = (f"  {r['id']}  ·{owner}  Slot {r['slot']}  ·  "
                        f"{r['date']}  {r['start']}–{r['end']}")
                tk.Label(form, text=info, font=F_SMALL,
                         fg=C_GOLD, bg=C_RAISED,
                         padx=10, pady=4).pack(fill="x", pady=2)
            tk.Frame(form, bg=C_BORDER2, height=1).pack(fill="x", pady=(12, 12))
        else:
            tk.Label(form, text="You have no active bookings.",
                     font=F_LABEL, fg=C_TEXT3, bg=C_SURFACE).pack(anchor="w", pady=(0, 12))

        # FEATURE 4: Cancel by Booking ID
        row = tk.Frame(form, bg=C_SURFACE)
        row.pack(fill="x", pady=8)
        tk.Label(row, text="Booking ID  (e.g. BK001)", font=F_LABEL,
                 fg=C_TEXT2, bg=C_SURFACE, width=26, anchor="w").pack(side="left")
        self._cancel_id = tk.StringVar()
        neon_entry(row, textvariable=self._cancel_id, width=16).pack(side="left")

        tk.Frame(form, bg=C_BORDER2, height=1).pack(fill="x", pady=(16, 12))

        neon_button(form, "✕  CANCEL BY  BOOKING  ID",
                    self._do_cancel_action,
                    accent=C_CORAL, width=28, pady=9).pack(anchor="w")

        self._cancel_result = tk.Label(form, text="", font=F_LABEL,
                                       bg=C_SURFACE, fg=C_LIME,
                                       wraplength=420, pady=10)
        self._cancel_result.pack(anchor="w")

    def _do_cancel_action(self):
        """Cancel by booking ID, verifying ownership."""
        booking_id = self._cancel_id.get().strip().upper()
        if not booking_id:
            messagebox.showerror("Validation", "Enter a Booking ID (e.g. BK001).")
            return
        ok, msg = (do_admin_cancel_by_id(booking_id)
                   if self.current_role == "Admin"
                   else do_cancel_by_id(booking_id, self.current_user))
        color = C_LIME if ok else C_CORAL
        self._cancel_result.config(text=f"{'✔' if ok else '✘'}  {msg}", fg=color)
        self._set_status(msg, ok=ok)
        if ok:
            self._cancel_id.set("")
            # Refresh to show updated booking list
            self.after(1200, self.show_cancel)

    # =========================================================================
    # PAGE: MY RECORDS  (updated to show new booking format)
    # =========================================================================

    def show_records(self):
        self._clear_content()
        f = tk.Frame(self.content, bg=C_BASE, padx=28, pady=22)
        f.pack(fill="both", expand=True)
        section_header(f, "ALL USER BOOKING RECORDS" if self.current_role == "Admin" else "MY PARKING RECORDS",
                       C_GOLD, "◎")

        # Auto-load records for logged-in user
        records = get_all_records() if self.current_role == "Admin" else get_user_records(self.current_user)
        self._build_records_table(f, records)
        who = "all users" if self.current_role == "Admin" else self.current_user
        self._set_status(f"Showing {len(records)} record(s) for {who}")

    def _build_records_table(self, parent, records):
        cols = ("ID", "User", "Vehicle", "Zone", "Slot", "Date", "Start", "End")
        tree_outer, tree_frame = neon_frame(parent, accent=C_GOLD, bg=C_SURFACE)
        tree_outer.pack(fill="both", expand=True)

        tree = ttk.Treeview(tree_frame, columns=cols,
                            show="headings", style="Neon.Treeview")
        widths = [80, 110, 120, 60, 60, 110, 80, 80]
        for col, w in zip(cols, widths):
            tree.heading(col, text=col.upper())
            tree.column(col, width=w, anchor="center")

        for r in records:
            tree.insert("", "end", iid=r["id"], values=(
                r["id"], r["name"], r["vehicle"], r["zone"],
                r["slot"], r["date"], r["start"], r["end"]
            ))

        vsb = ttk.Scrollbar(tree_frame, orient="vertical",
                            command=tree.yview, style="Neon.Vertical.TScrollbar")
        tree.configure(yscrollcommand=vsb.set)
        tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        if not records:
            tk.Label(parent, text="No reservations found for your account.",
                     font=F_LABEL, fg=C_TEXT3, bg=C_BASE).pack(pady=24)

    # =========================================================================
    # PAGE: ADMIN REPORT  (unchanged logic)
    # =========================================================================

    def show_report(self):
        self._clear_content()
        f = tk.Frame(self.content, bg=C_BASE, padx=28, pady=22)
        f.pack(fill="both", expand=True)
        section_header(f, "ADMIN REPORT", C_PURPLE, "▦")

        reservations   = read_reservations()
        zone_stats     = count_zone_stats()
        zone_bookings  = get_zone_bookings()
        total_bookings = len([r for r in reservations if r.strip()])
        total_avail    = sum(z["available"] for z in zone_stats.values())
        total_occ      = sum(z["occupied"]  for z in zone_stats.values())
        total_slots    = total_avail + total_occ

        cards_row = tk.Frame(f, bg=C_BASE)
        cards_row.pack(fill="x", pady=(0, 22))
        for val, lbl, acc in [
            (str(total_bookings),           "TOTAL  BOOKINGS",  C_GOLD),
            (f"{total_avail}/{total_slots}", "SLOTS  AVAILABLE", C_LIME),
            (f"{total_occ}/{total_slots}",   "SLOTS  OCCUPIED",  C_CORAL),
        ]:
            stat_card(cards_row, val, lbl, acc).pack(side="left", padx=(0, 14))

        tk.Label(f, text="ZONE  BREAKDOWN", font=("Trebuchet MS", 10, "bold"),
                 fg=C_TEXT2, bg=C_BASE).pack(anchor="w", pady=(0, 8))
        outer, tbl = neon_frame(f, accent=C_PURPLE, bg=C_SURFACE, padx=18, pady=16)
        outer.pack(anchor="w")

        headers  = ["ZONE", "BOOKINGS", "AVAILABLE", "OCCUPIED"]
        h_colors = [C_TEXT2, C_GOLD, C_LIME, C_CORAL]
        for ci, (h, hc) in enumerate(zip(headers, h_colors)):
            tk.Label(tbl, text=h, font=F_BTN, fg=hc,
                     bg=C_RAISED, width=14, pady=7).grid(
                         row=0, column=ci, padx=2, pady=2)
        all_zones_report = VALID_ZONES + [VIP_ZONE]
        for ri, zone in enumerate(all_zones_report, 1):
            acc      = ZONE_COLORS.get(zone, C_CYAN)
            vip_note = " ★" if zone == VIP_ZONE else ""
            vals     = [zone + vip_note, str(zone_bookings.get(zone, 0)),
                        str(zone_stats.get(zone, {}).get("available", 0)),
                        str(zone_stats.get(zone, {}).get("occupied", 0))]
            v_colors = [acc, C_GOLD, C_LIME, C_CORAL]
            for ci, (val, vc) in enumerate(zip(vals, v_colors)):
                tk.Label(tbl, text=val, font=F_MONO, fg=vc,
                         bg=C_SURFACE, width=14, pady=6).grid(
                             row=ri, column=ci, padx=2, pady=1)

        tk.Label(f, text="ALL USER BOOKING RECORDS", font=("Trebuchet MS", 10, "bold"),
                 fg=C_TEXT2, bg=C_BASE).pack(anchor="w", pady=(18, 8))
        self._build_records_table(f, get_all_records())

        self._set_status("Admin report  ·  Live snapshot")

    # =========================================================================
    # PAGE: SMART RECOMMENDATION  (unchanged)
    # =========================================================================

    def show_recommendation(self):
        self._clear_content()
        f = tk.Frame(self.content, bg=C_BASE, padx=28, pady=22)
        f.pack(fill="both", expand=True)
        section_header(f, "SMART ZONE RECOMMENDATION", C_MAGENTA, "◆")

        best, stats, history, scores = get_smart_recommendation()
        best_accent = ZONE_COLORS.get(best, C_CYAN)
        best_bg     = ZONE_BG.get(best, C_SURFACE)

        hero_outer, hero = neon_frame(
            f, accent=best_accent, bg=best_bg, padx=32, pady=24)
        hero_outer.pack(anchor="nw", pady=(0, 20))
        tk.Label(hero, text="RECOMMENDED  ZONE",
                 font=("Trebuchet MS", 9, "bold"), fg=C_TEXT2, bg=best_bg).pack(anchor="w")
        tk.Label(hero, text=f"ZONE  {best}",
                 font=("Impact", 48), fg=best_accent, bg=best_bg).pack(anchor="w")
        sub = tk.Frame(hero, bg=best_bg)
        sub.pack(anchor="w")
        tk.Label(sub, text=f"  {stats[best]['available']} slots available",
                 font=F_LABEL, fg=C_LIME, bg=best_bg).pack(side="left")
        tk.Label(sub, text="   ·   Best balance of space & low congestion",
                 font=F_LABEL, fg=C_TEXT2, bg=best_bg).pack(side="left")

        tk.Label(f, text="ZONE  ANALYSIS", font=("Trebuchet MS", 10, "bold"),
                 fg=C_TEXT2, bg=C_BASE).pack(anchor="w", pady=(0, 8))
        outer, tbl = neon_frame(f, accent=C_MAGENTA, bg=C_SURFACE, padx=18, pady=16)
        outer.pack(anchor="nw")

        headers  = ["ZONE", "AVAILABLE", "PAST  BOOKINGS", "RECOMMENDATION"]
        h_colors = [C_TEXT2, C_LIME, C_GOLD, C_MAGENTA]
        for ci, (h, hc) in enumerate(zip(headers, h_colors)):
            tk.Label(tbl, text=h, font=F_BTN, fg=hc,
                     bg=C_RAISED, width=17, pady=7).grid(
                         row=0, column=ci, padx=2, pady=2)

        # Rank zones by score: highest = best, middle = average, lowest = lesser
        sorted_zones = sorted(VALID_ZONES, key=lambda z: scores[z], reverse=True)
        tier_labels = {
            sorted_zones[0]: ("★  BEST  CHOICE",    C_LIME),
            sorted_zones[1]: ("◈  AVERAGE  CHOICE", C_GOLD),
            sorted_zones[2]: ("▽  LESSER  CHOICE",  C_CORAL),
        }

        for ri, zone in enumerate(VALID_ZONES, 1):
            is_best   = zone == best
            row_bg    = ZONE_BG.get(zone, C_RAISED) if is_best else C_SURFACE
            zc        = ZONE_COLORS.get(zone, C_CYAN)
            tier_text, tier_color = tier_labels[zone]
            vals      = [zone, str(stats[zone]["available"]),
                         str(history[zone]), tier_text]
            v_colors  = [zc, C_LIME, C_GOLD, tier_color]
            for ci, (val, vc) in enumerate(zip(vals, v_colors)):
                font = ("Trebuchet MS", 10, "bold") if ci == 3 else F_MONO
                tk.Label(tbl, text=val, font=font, fg=vc,
                         bg=row_bg, width=17, pady=6).grid(
                             row=ri, column=ci, padx=2, pady=1)

        self._set_status(f"Recommendation  ·  Zone {best} selected")

    # =========================================================================
    # PAGE: PEAK HOURS  (v5.0 — Google "Popular times" style)
    # =========================================================================

    def show_peak_hours(self):
        self._clear_content()
        f = tk.Frame(self.content, bg=C_BASE, padx=28, pady=22)
        f.pack(fill="both", expand=True)
        section_header(f, "PEAK HOUR ANALYSIS", C_ORANGE, "⏱")

        # Compute data per day-of-week (0=Mon … 6=Sun)
        # Structure: day_hour_count[weekday][hour] = count
        day_hour_count = {d: {} for d in range(7)}
        for r in read_reservations():
            parts = r.strip().split(",")
            if len(parts) >= 7:
                try:
                    date_obj = datetime.datetime.strptime(parts[5], "%Y-%m-%d")
                    h        = int(parts[6].split(":")[0])
                    wd       = date_obj.weekday()   # 0=Mon, 6=Sun
                    day_hour_count[wd][h] = day_hour_count[wd].get(h, 0) + 1
                except (ValueError, IndexError):
                    pass

        # Flatten to check if any data exists at all
        all_counts = [c for d in day_hour_count.values() for c in d.values()]
        if not all_counts:
            outer, empty = neon_frame(f, accent=C_ORANGE, bg=C_SURFACE,
                                      padx=32, pady=32)
            outer.pack(anchor="nw")
            tk.Label(empty, text="NO  DATA  YET",
                     font=F_TITLE, fg=C_ORANGE, bg=C_SURFACE).pack()
            tk.Label(empty, text="Make some reservations to unlock peak hour analysis.",
                     font=F_LABEL, fg=C_TEXT2, bg=C_SURFACE).pack(pady=(8, 0))
            return

        # Current day-of-week and hour for "live" marker
        now        = datetime.datetime.now()
        today_wd   = now.weekday()
        now_hour   = now.hour

        # Active day state
        self._ph_active_day = tk.IntVar(value=today_wd)

        # ── "Popular times" card ──────────────────────────────────────────────
        card_outer, card = neon_frame(f, accent=C_ORANGE, bg=C_SURFACE,
                                      padx=24, pady=20)
        card_outer.pack(fill="x", anchor="w")

        # Title row
        title_row = tk.Frame(card, bg=C_SURFACE)
        title_row.pack(fill="x", pady=(0, 12))
        tk.Label(title_row, text="Popular times", font=("Trebuchet MS", 13, "bold"),
                 fg=C_TEXT, bg=C_SURFACE).pack(side="left")
        tk.Label(title_row, text="  ⓘ", font=("Consolas", 10),
                 fg=C_TEXT3, bg=C_SURFACE).pack(side="left")

        # ── Day-of-week tab row ───────────────────────────────────────────────
        day_names = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
        tab_row   = tk.Frame(card, bg=C_SURFACE)
        tab_row.pack(fill="x", pady=(0, 10))

        self._day_tab_buttons = []

        def _select_day(wd):
            self._ph_active_day.set(wd)
            for i, btn in enumerate(self._day_tab_buttons):
                if i == wd:
                    btn.config(fg=C_ORANGE, font=("Trebuchet MS", 9, "bold"))
                    # Underline effect: set relief to a subtle sunken
                    btn.config(relief="groove")
                else:
                    btn.config(fg=C_TEXT3, font=("Trebuchet MS", 9),
                               relief="flat")
            _draw_chart(wd)

        for wd, name in enumerate(day_names):
            is_today_tab = (wd == today_wd)
            btn = tk.Button(
                tab_row, text=name,
                font=("Trebuchet MS", 9, "bold" if is_today_tab else ""),
                fg=C_ORANGE if is_today_tab else C_TEXT3,
                bg=C_SURFACE, relief="groove" if is_today_tab else "flat",
                borderwidth=0, cursor="hand2", padx=8, pady=4,
                activebackground=C_SURFACE, activeforeground=C_ORANGE,
                command=lambda w=wd: _select_day(w))
            btn.pack(side="left")
            self._day_tab_buttons.append(btn)

        # ── Live status label ─────────────────────────────────────────────────
        self._ph_live_lbl = tk.Label(card, text="", font=("Consolas", 9),
                                     fg=C_CORAL, bg=C_SURFACE, anchor="w")
        self._ph_live_lbl.pack(fill="x", pady=(0, 8))

        # ── Click info label (shown when a bar is clicked) ────────────────────
        self._ph_click_lbl = tk.Label(card, text="", font=("Trebuchet MS", 11, "bold"),
                                      fg=C_TEXT, bg=C_SURFACE, anchor="w")
        self._ph_click_lbl.pack(fill="x", pady=(0, 2))
        self._ph_click_sub = tk.Label(card, text="", font=("Consolas", 9),
                                      fg=C_TEXT3, bg=C_SURFACE, anchor="w")
        self._ph_click_sub.pack(fill="x", pady=(0, 6))

        # ── Chart canvas ──────────────────────────────────────────────────────
        canvas_h, canvas_w = 180, 720
        self._ph_canvas = tk.Canvas(card, bg=C_SURFACE, width=canvas_w,
                                    height=canvas_h, highlightthickness=0)
        self._ph_canvas.pack(anchor="w", pady=(0, 4))

        # Hour labels row (9a … 12a) — drawn once; bars drawn per day
        self._ph_canvas_w  = canvas_w
        self._ph_canvas_h  = canvas_h
        self._day_hour_count = day_hour_count
        self._ph_now_hour    = now_hour
        self._ph_today_wd    = today_wd

        def _draw_chart(active_wd):
            """Redraw the bar chart for the selected day."""
            c      = self._ph_canvas
            c.delete("all")

            hc       = day_hour_count[active_wd]
            all_day  = list(hc.values())
            local_max = max(all_day) if all_day else 1
            global_max = max(all_counts)

            # Show live indicator only on today's tab
            if active_wd == today_wd:
                now_count  = hc.get(now_hour, 0)
                avg        = (sum(all_day) / len(all_day)) if all_day else 0
                if now_count > avg * 1.2:
                    status = "Busier than usual"
                elif all_day and now_count < avg * 0.8:
                    status = "Less busy than usual"
                else:
                    status = "Usually not too busy"
                self._ph_live_lbl.config(
                    text=f"  ⦿  Live: {status}", fg=C_CORAL)
            else:
                self._ph_live_lbl.config(text="")

            # Reset click labels when redrawing
            self._ph_click_lbl.config(text="")
            self._ph_click_sub.config(text="")

            # Layout constants — show hours 6 to 23 (matches campus hours)
            hours_shown = list(range(6, 24))
            n_bars  = len(hours_shown)
            pad_l   = 10
            pad_r   = 10
            pad_t   = 14
            pad_b   = 36        # space for hour labels
            bar_gap = 3
            bar_w   = (canvas_w - pad_l - pad_r) // n_bars - bar_gap
            bar_w   = max(bar_w, 8)
            bar_area_h = canvas_h - pad_t - pad_b

            # Store bar hit-boxes for click detection: list of (x1, y1, x2, y2, hour, count)
            bar_hitboxes = []

            # Subtle horizontal baseline
            c.create_line(pad_l, canvas_h - pad_b,
                          canvas_w - pad_r, canvas_h - pad_b,
                          fill=C_BORDER2, width=1)

            def _busyness_label(count, avg_val):
                if count == 0:
                    return "No data"
                if avg_val == 0:
                    return "Usually not too busy"
                if count > avg_val * 1.4:
                    return "Usually a little busy"
                elif count > avg_val * 1.1:
                    return "Busier than usual"
                elif count < avg_val * 0.6:
                    return "Usually not too busy"
                else:
                    return "Usually not too busy"

            avg_count = (sum(all_day) / len(all_day)) if all_day else 0

            for i, h in enumerate(hours_shown):
                count = hc.get(h, 0)
                ratio = count / global_max if global_max else 0
                bar_h = int(bar_area_h * ratio)
                if bar_h < 4 and count == 0:
                    bar_h = 0

                x1 = pad_l + i * (bar_w + bar_gap)
                x2 = x1 + bar_w
                y2 = canvas_h - pad_b
                y1 = y2 - bar_h

                # Highlight current hour (live), peak hour, or normal
                is_live = (active_wd == today_wd and h == now_hour)
                is_peak = (count == local_max and count > 0)

                if is_live:
                    fill = C_CORAL
                elif is_peak:
                    fill = C_ORANGE
                else:
                    fill = C_TEXT3

                if bar_h > 0:
                    # Rounded-pill look: draw main rect + small oval cap on top
                    radius = min(bar_w // 2, 6)
                    # Main rectangle body (below the cap)
                    c.create_rectangle(x1, y1 + radius, x2, y2,
                                       fill=fill, outline="", tags=f"bar_{h}")
                    # Oval cap for rounded top
                    c.create_oval(x1, y1, x2, y1 + radius * 2,
                                  fill=fill, outline="", tags=f"bar_{h}")
                else:
                    # Invisible clickable area for empty bars
                    c.create_rectangle(x1, y2 - 4, x2, y2,
                                       fill="", outline="", tags=f"bar_{h}")

                # Store hit-box (use full column height for easier clicking)
                bar_hitboxes.append((x1, pad_t, x2, y2, h, count))

                # Hour label every 3rd bar or at key times
                label_hrs = {6, 9, 12, 15, 18, 21, 0}
                if h in label_hrs or h == now_hour:
                    suffix = "a" if h < 12 else "p"
                    display_h = h if h <= 12 else h - 12
                    if h == 0:
                        display_h = 12
                    lbl_text = f"{display_h}{suffix}"
                    lbl_color = C_CORAL if is_live else C_TEXT3
                    c.create_text((x1 + x2) // 2, y2 + 14,
                                  text=lbl_text, fill=lbl_color,
                                  font=("Consolas", 8))

            # Live now vertical indicator line
            if active_wd == today_wd and 6 <= now_hour <= 23:
                li = now_hour - 6
                lx = pad_l + li * (bar_w + bar_gap) + bar_w // 2
                c.create_line(lx, pad_t, lx, canvas_h - pad_b,
                              fill=C_CORAL, dash=(3, 4), width=1)

            # ── Bar click handler ─────────────────────────────────────────────
            def _on_bar_click(event):
                cx, cy = event.x, event.y
                for bx1, by1, bx2, by2, bh, bcount in bar_hitboxes:
                    if bx1 <= cx <= bx2 and by1 <= cy <= by2:
                        suffix = "am" if bh < 12 else "pm"
                        dh = bh if bh != 0 else 12
                        if bh > 12:
                            dh = bh - 12
                        time_str = f"{dh} {suffix}"
                        busy_str = _busyness_label(bcount, avg_count)
                        wait_str = "No wait" if bcount == 0 else (
                            "Short wait" if bcount <= avg_count else "Longer wait")
                        self._ph_click_lbl.config(
                            text=f"  👥  {time_str}: {busy_str}",
                            fg=C_CORAL if bcount > avg_count * 1.1 else C_TEXT)
                        self._ph_click_sub.config(
                            text=f"  {wait_str}  ·  {bcount} booking(s) at this hour",
                            fg=C_TEXT3)
                        # Redraw bars with the clicked one highlighted
                        _redraw_highlight(bh, bar_hitboxes, pad_l, pad_b, bar_w,
                                          bar_gap, bar_area_h, global_max, hc,
                                          active_wd, today_wd, now_hour, local_max)
                        return

            def _redraw_highlight(sel_h, hitboxes, pl, pb, bw, bg_gap, bah,
                                  gmax, hc_data, awd, twd, nh, lmax):
                """Redraw bars, highlighting the selected one in cyan."""
                c.delete("all")
                c.create_line(pl, canvas_h - pb,
                              canvas_w - pad_r, canvas_h - pb,
                              fill=C_BORDER2, width=1)
                for bx1, by1, bx2, by2, bh, bcount in hitboxes:
                    ratio  = bcount / gmax if gmax else 0
                    bar_h2 = int(bah * ratio)
                    if bar_h2 < 4 and bcount == 0:
                        bar_h2 = 0
                    x1, x2 = bx1, bx2
                    y2 = canvas_h - pb
                    y1 = y2 - bar_h2
                    is_live = (awd == twd and bh == nh)
                    is_peak = (bcount == lmax and bcount > 0)
                    is_sel  = (bh == sel_h)
                    if is_sel:
                        fill = C_CYAN
                    elif is_live:
                        fill = C_CORAL
                    elif is_peak:
                        fill = C_ORANGE
                    else:
                        fill = C_TEXT3
                    if bar_h2 > 0:
                        radius = min(bw // 2, 6)
                        c.create_rectangle(x1, y1 + radius, x2, y2,
                                           fill=fill, outline="")
                        c.create_oval(x1, y1, x2, y1 + radius * 2,
                                      fill=fill, outline="")
                    # Hour labels
                    label_hrs2 = {6, 9, 12, 15, 18, 21, 0}
                    if bh in label_hrs2 or bh == nh:
                        suffix2 = "a" if bh < 12 else "p"
                        dh2 = bh if bh <= 12 else bh - 12
                        if bh == 0:
                            dh2 = 12
                        lbl_text2 = f"{dh2}{suffix2}"
                        lbl_color2 = C_CYAN if is_sel else (C_CORAL if is_live else C_TEXT3)
                        c.create_text((x1 + x2) // 2, y2 + 14,
                                      text=lbl_text2, fill=lbl_color2,
                                      font=("Consolas", 8))
                # Redraw live line
                if awd == twd and 6 <= nh <= 23:
                    li2 = nh - 6
                    lx2 = pl + li2 * (bw + bg_gap) + bw // 2
                    c.create_line(lx2, pad_t, lx2, canvas_h - pb,
                                  fill=C_CORAL, dash=(3, 4), width=1)

            c.bind("<Button-1>", _on_bar_click)

        # Draw for today by default
        _draw_chart(today_wd)
        self._draw_chart_fn = _draw_chart   # keep reference for day tabs

        # ── Summary stat below chart ──────────────────────────────────────────
        all_hours  = {h: c for d in day_hour_count.values() for h, c in d.items()}
        if all_hours:
            peak_h = max(all_hours, key=all_hours.get)
            pk_cnt = all_hours[peak_h]
            suffix = "a" if peak_h < 12 else "p"
            dh     = peak_h if peak_h <= 12 else peak_h - 12
            tk.Label(card,
                     text=f"Overall busiest slot across all days:  "
                          f"{dh}{suffix}  ({pk_cnt} booking(s))",
                     font=F_SMALL, fg=C_TEXT3, bg=C_SURFACE,
                     anchor="w").pack(fill="x", pady=(4, 0))

        self._set_status(f"Peak hour analysis  ·  {len(all_counts)} booking(s) analysed")

    # =========================================================================
    # PAGE: REVIEWS  (NEW — Feature 5)
    # =========================================================================

    def show_reviews(self):
        """Review page: submit a rating + comment, then see all reviews below."""
        self._clear_content()
        f = tk.Frame(self.content, bg=C_BASE, padx=28, pady=22)
        f.pack(fill="both", expand=True)
        section_header(f, "REVIEWS  &  RATINGS", C_GOLD, "★")

        # ── Submission form ───────────────────────────────────────────────────
        sub_outer, sub_form = neon_frame(f, accent=C_GOLD, bg=C_SURFACE, padx=24, pady=20)
        sub_outer.pack(fill="x", pady=(0, 20))

        tk.Label(sub_form, text=f"Leave a review as:  {self.current_user}",
                 font=F_LABEL, fg=C_CYAN, bg=C_SURFACE).pack(anchor="w", pady=(0, 12))

        # Star rating selector (1–5)
        rating_row = tk.Frame(sub_form, bg=C_SURFACE)
        rating_row.pack(fill="x", pady=(0, 10))
        tk.Label(rating_row, text="Rating  (1–5 stars):", font=F_LABEL,
                 fg=C_TEXT2, bg=C_SURFACE).pack(side="left", padx=(0, 12))
        self._review_rating = tk.IntVar(value=5)
        for star in range(1, 6):
            tk.Radiobutton(
                rating_row, text=f"{'★' * star}", variable=self._review_rating,
                value=star, bg=C_SURFACE, fg=C_GOLD,
                selectcolor=C_RAISED, activebackground=C_SURFACE,
                activeforeground=C_GOLD, font=("Consolas", 10),
                cursor="hand2"
            ).pack(side="left", padx=4)

        # Comment box
        tk.Label(sub_form, text="Comment:", font=F_LABEL,
                 fg=C_TEXT2, bg=C_SURFACE).pack(anchor="w", pady=(0, 4))
        self._review_comment = tk.Text(
            sub_form, height=4, width=60,
            bg=C_RAISED, fg=C_TEXT, insertbackground=C_CYAN,
            relief="flat", font=F_MONO,
            highlightthickness=1, highlightbackground=C_BORDER2,
            highlightcolor=C_GOLD)
        self._review_comment.pack(fill="x", pady=(0, 12))

        # Submit button + result label
        btn_row = tk.Frame(sub_form, bg=C_SURFACE)
        btn_row.pack(anchor="w")
        neon_button(btn_row, "★  SUBMIT  REVIEW",
                    self._do_submit_review,
                    accent=C_GOLD, width=20, pady=8).pack(side="left")
        self._review_result = tk.Label(btn_row, text="", font=F_SMALL,
                                       fg=C_LIME, bg=C_SURFACE, padx=16)
        self._review_result.pack(side="left")

        # ── All reviews list ──────────────────────────────────────────────────
        tk.Label(f, text="ALL  REVIEWS", font=("Trebuchet MS", 10, "bold"),
                 fg=C_TEXT2, bg=C_BASE).pack(anchor="w", pady=(0, 4))

        # Sort controls
        sort_row = tk.Frame(f, bg=C_BASE)
        sort_row.pack(anchor="w", pady=(0, 8))
        tk.Label(sort_row, text="Sort by:", font=F_LABEL,
                 fg=C_TEXT2, bg=C_BASE).pack(side="left", padx=(0, 8))
        self._review_sort = tk.StringVar(value="Newest")
        sort_options = ["Newest", "Oldest", "1 Star", "2 Stars", "3 Stars", "4 Stars", "5 Stars"]
        sort_combo = ttk.Combobox(sort_row, textvariable=self._review_sort,
                                  values=sort_options, width=12,
                                  state="readonly", style="Neon.TCombobox")
        sort_combo.pack(side="left")
        sort_combo.bind("<<ComboboxSelected>>", lambda e: self._render_reviews())

        reviews_outer, reviews_frame = neon_frame(
            f, accent=C_GOLD, bg=C_SURFACE, padx=0, pady=0)
        reviews_outer.pack(fill="both", expand=True)

        # Scrollable canvas for reviews list
        canvas = tk.Canvas(reviews_frame, bg=C_SURFACE, highlightthickness=0)
        scrollbar = ttk.Scrollbar(reviews_frame, orient="vertical",
                                  command=canvas.yview,
                                  style="Neon.Vertical.TScrollbar")
        inner = tk.Frame(canvas, bg=C_SURFACE)
        inner.bind("<Configure>",
                   lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True, padx=8, pady=8)
        scrollbar.pack(side="right", fill="y")

        self._reviews_inner = inner
        self._render_reviews()

    def _render_reviews(self):
        """Rebuild the reviews list inside the scrollable frame, applying current sort."""
        for w in self._reviews_inner.winfo_children():
            w.destroy()

        reviews = load_reviews()
        if not reviews:
            tk.Label(self._reviews_inner,
                     text="No reviews yet. Be the first to leave one!",
                     font=F_LABEL, fg=C_TEXT3, bg=C_SURFACE, pady=24).pack()
            return

        # Apply sort
        sort_val = getattr(self, "_review_sort", None)
        sort_key = sort_val.get() if sort_val else "Newest"

        if sort_key == "Newest":
            sorted_reviews = list(reversed(reviews))
        elif sort_key == "Oldest":
            sorted_reviews = list(reviews)
        else:
            # Star filter: "1 Star", "2 Stars", etc.
            star_num = int(sort_key[0])
            sorted_reviews = [r for r in reversed(reviews) if r["rating"] == star_num]

        if not sorted_reviews:
            tk.Label(self._reviews_inner,
                     text=f"No {sort_key.lower()} reviews found.",
                     font=F_LABEL, fg=C_TEXT3, bg=C_SURFACE, pady=24).pack()
            return

        for rev in sorted_reviews:
            card_outer, card = neon_frame(
                self._reviews_inner, accent=C_BORDER2,
                bg=C_RAISED, padx=16, pady=12)
            card_outer.pack(fill="x", pady=4, padx=6)

            top_row = tk.Frame(card, bg=C_RAISED)
            top_row.pack(fill="x")

            # Username
            tk.Label(top_row, text=rev["username"],
                     font=("Trebuchet MS", 10, "bold"),
                     fg=C_CYAN, bg=C_RAISED).pack(side="left")

            # Star display
            stars = "★" * rev["rating"] + "☆" * (5 - rev["rating"])
            tk.Label(top_row, text=f"  {stars}",
                     font=("Consolas", 12),
                     fg=C_GOLD, bg=C_RAISED).pack(side="left", padx=(8, 0))

            # Timestamp
            tk.Label(top_row, text=rev["time"],
                     font=("Consolas", 8),
                     fg=C_TEXT3, bg=C_RAISED).pack(side="right")

            # Comment text
            tk.Label(card, text=rev["comment"],
                     font=F_LABEL, fg=C_TEXT, bg=C_RAISED,
                     wraplength=680, justify="left").pack(
                         anchor="w", pady=(6, 0))

            if rev.get("reply"):
                reply_outer = tk.Frame(card, bg=C_SURFACE, padx=10, pady=7)
                reply_outer.pack(fill="x", pady=(8, 0))
                tk.Label(reply_outer, text="Admin reply:",
                         font=("Trebuchet MS", 9, "bold"),
                         fg=C_CORAL, bg=C_SURFACE).pack(anchor="w")
                tk.Label(reply_outer, text=rev["reply"],
                         font=F_LABEL, fg=C_TEXT, bg=C_SURFACE,
                         wraplength=650, justify="left").pack(anchor="w")

            if self.current_role == "Admin":
                reply_var = tk.StringVar(value="")
                reply_row = tk.Frame(card, bg=C_RAISED)
                reply_row.pack(fill="x", pady=(8, 0))
                neon_entry(reply_row, textvariable=reply_var, width=52).pack(
                    side="left", fill="x", expand=True)
                ghost_button(reply_row, "REPLY",
                             lambda idx=rev["index"], var=reply_var: self._do_reply_review(idx, var),
                             accent=C_CORAL, width=10, pady=4).pack(side="left", padx=(8, 0))

    def _do_submit_review(self):
        """Collect rating + comment and save via save_review()."""
        rating  = self._review_rating.get()
        comment = self._review_comment.get("1.0", "end").strip()
        ok, msg = save_review(self.current_user, rating, comment)
        if ok:
            self._review_result.config(text=f"✔  {msg}", fg=C_LIME)
            self._review_comment.delete("1.0", "end")
            self._review_rating.set(5)
            self._render_reviews()   # refresh list immediately
            self._set_status("Review submitted.")
        else:
            self._review_result.config(text=f"✘  {msg}", fg=C_CORAL)

    def _do_reply_review(self, review_index, reply_var):
        """Save an admin reply and refresh the review list."""
        if self.current_role != "Admin":
            return
        ok, msg = save_review_reply(review_index, reply_var.get())
        self._set_status(msg, ok=ok)
        if ok:
            reply_var.set("")        # clear the entry field after successful reply
            self._render_reviews()
        else:
            messagebox.showerror("Review reply", msg)

