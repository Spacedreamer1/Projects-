import os
import sys
import io
import math
import wave
import json
import struct
import random
import datetime
import tkinter as tk
from tkinter import ttk

try:
    import winsound
    HAS_WINSOUND = True
except ImportError:
    HAS_WINSOUND = False

# Paths
SCRIPT_DIR = os.path.dirname(
    os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__)
)
LOG_FILE = os.path.join(SCRIPT_DIR, "water_log.json")
CUSTOM_BARK_WAV = os.path.join(SCRIPT_DIR, "bark.wav")

TRANSPARENT_KEY = "#010203"
CHIME_REPEAT_MS = 15 * 1000

THEMES = {
    "Cyber Dark": {
        "bg": "#0f172a", "card": "#0f172a", "trough": "#1e293b",
        "border": "#38bdf8", "text": "#f8fafc", "subtext": "#94a3b8",
        "accent": "#38bdf8", "btn_sec": "#334155", "btn_sec_fg": "#e2e8f0",
        "streak": "#fbbf24",
    },
    "Frosted Light": {
        "bg": "#f8fafc", "card": "#ffffff", "trough": "#e2e8f0",
        "border": "#0284c7", "text": "#0f172a", "subtext": "#475569",
        "accent": "#0284c7", "btn_sec": "#e2e8f0", "btn_sec_fg": "#1e293b",
        "streak": "#d97706",
    },
    "Sakura Pink": {
        "bg": "#2a121d", "card": "#361725", "trough": "#4c1d32",
        "border": "#f472b6", "text": "#fdf2f8", "subtext": "#f9a8d4",
        "accent": "#f472b6", "btn_sec": "#501e34", "btn_sec_fg": "#fce7f3",
        "streak": "#fde047",
    },
    "Emerald Mint": {
        "bg": "#06241c", "card": "#0a3328", "trough": "#114b3c",
        "border": "#34d399", "text": "#ecfdf5", "subtext": "#6ee7b7",
        "accent": "#34d399", "btn_sec": "#134e3e", "btn_sec_fg": "#d1fae5",
        "streak": "#fbbf24",
    },
}

BREEDS = {
    "Golden": {
        "body": "#f59e0b", "head": "#fbbf24", "ear": "#b45309",
        "patch": "#d97706", "muzzle": "#fef3c7", "outline": "#92400e",
        "eye": "#1e1b4b", "collar": "#0ea5e9", "spots": False, "corgi": False,
    },
    "Husky": {
        "body": "#334155", "head": "#334155", "ear": "#1e293b",
        "patch": "#1e293b", "muzzle": "#f8fafc", "outline": "#0f172a",
        "eye": "#0284c7", "collar": "#ef4444", "spots": False, "corgi": False,
    },
    "Corgi": {
        "body": "#ea580c", "head": "#f97316", "ear": "#c2410c",
        "patch": "#ea580c", "muzzle": "#ffffff", "outline": "#7c2d12",
        "eye": "#1e1b4b", "collar": "#22c55e", "spots": False, "corgi": True,
    },
    "Dalmatian": {
        "body": "#f8fafc", "head": "#ffffff", "ear": "#1e293b",
        "patch": "#1e293b", "muzzle": "#f1f5f9", "outline": "#475569",
        "eye": "#1e1b4b", "collar": "#e11d48", "spots": True, "corgi": False,
    },
}


def generate_puppy_sound_wav(mode="bark"):
    sample_rate = 22050
    buf = io.BytesIO()

    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)

        frames = bytearray()
        random.seed(42)

        if mode == "yawn":
            dur = 0.55
            total = int(sample_rate * dur)
            phase = 0.0
            for i in range(total):
                t = i / total
                env = math.sin(t * math.pi) ** 1.3
                freq = 440.0 - (230.0 * (t ** 1.2))
                phase += 2.0 * math.pi * freq / sample_rate
                tone = 0.55 * math.sin(phase) + 0.15 * math.sin(2.0 * phase)
                sample = int(max(-1.0, min(1.0, tone * env * 0.45)) * 32767)
                frames.extend(struct.pack("<h", sample))
        elif mode == "sip":
            syllables = [
                (0.08, 300.0, 620.0, 480.0, 0.06),
                (0.08, 320.0, 660.0, 500.0, 0.06),
                (0.09, 340.0, 700.0, 520.0, 0.00),
            ]
            for dur, f0, f_peak, f1, gap in syllables:
                total = int(sample_rate * dur)
                phase = 0.0
                for i in range(total):
                    t = i / total
                    env = math.sin(t * math.pi)
                    freq = f0 + (f_peak - f0) * t
                    phase += 2.0 * math.pi * freq / sample_rate
                    tone = 0.6 * math.sin(phase)
                    sample = int(max(-1.0, min(1.0, tone * env * 0.65)) * 32767)
                    frames.extend(struct.pack("<h", sample))
                frames.extend(b"\x00\x00" * int(sample_rate * gap))
        else:
            if mode == "yip":
                syllables = [
                    (0.09, 320.0, 680.0, 300.0, 0.05),
                    (0.09, 360.0, 740.0, 320.0, 0.05),
                    (0.12, 340.0, 700.0, 260.0, 0.00),
                ]
            else:
                syllables = [
                    (0.13, 240.0, 520.0, 210.0, 0.08),
                    (0.16, 260.0, 580.0, 190.0, 0.00),
                ]

            for dur, f0, f_peak, f1, gap in syllables:
                total_samples = int(sample_rate * dur)
                phase = 0.0
                for i in range(total_samples):
                    t = i / total_samples
                    env = min(1.0, t / 0.12) * ((1.0 - t) ** 1.4)
                    if t < 0.35:
                        freq = f0 + (f_peak - f0) * (t / 0.35)
                    else:
                        freq = f_peak + (f1 - f_peak) * ((t - 0.35) / 0.65)
                    phase += 2.0 * math.pi * freq / sample_rate
                    tone = 0.65 * math.sin(phase) + 0.25 * math.sin(2.0 * phase)
                    breath = (random.uniform(-1.0, 1.0) * 0.28) if t > 0.55 else 0.0
                    sample = int(max(-1.0, min(1.0, (tone + breath) * env * 0.85)) * 32767)
                    frames.extend(struct.pack("<h", sample))
                frames.extend(b"\x00\x00" * int(sample_rate * gap))

        wf.writeframes(bytes(frames))
    return buf.getvalue()


class AdvancedWaterHUD:
    def __init__(self, root):
        self.root = root
        self.root.title("Hydration HUD")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)

        # Cache screen size to prevent repeated OS queries
        self.screen_w = self.root.winfo_screenwidth()
        self.screen_h = self.root.winfo_screenheight()

        self.sounds = {
            "bark": generate_puppy_sound_wav("bark"),
            "yip": generate_puppy_sound_wav("yip"),
            "yawn": generate_puppy_sound_wav("yawn"),
            "sip": generate_puppy_sound_wav("sip"),
        }

        self.data = self.load_data()
        s = self.data["settings"]
        self.interval_mins = s.get("interval_mins", 30)
        self.snooze_mins = s.get("snooze_mins", 10)
        self.daily_goal = s.get("daily_goal", 8)
        self.sound_enabled = s.get("sound_enabled", True)
        self.opacity = s.get("opacity", 0.90)
        self.breed_name = s.get("breed", "Golden")
        self.theme_name = s.get("theme", "Cyber Dark")
        self.bedtime_hour = s.get("bedtime_hour", 22)
        self.roaming_enabled = s.get("roaming_enabled", True)

        self.remaining_seconds = self.interval_mins * 60
        self.paused = False
        self.mode = "countdown"
        self.chime_job = None
        self.anim_frame = 0
        self.happiness = 0.5
        self._last_mood_key = None  # Cache UI state to avoid unnecessary widget re-configs

        # Cached pointer/button coords updated every 2nd frame for zero lag
        self._cached_pupil = (0.0, 0.0)
        self._cached_target_h = 0.5
        self._btn_screen_center = (0.0, 0.0)
        self._canvas_screen_origin = (0.0, 0.0)

        # Special animation states
        self.spin_frames_left = 0
        self.spin_total_frames = 12
        self.backflip_frames_left = 0
        self.backflip_total_frames = 14
        self.sip_frames_left = 0
        self.sip_total_frames = 15  # ~1.2s at 80ms/frame
        self.treat_given_this_alert = False
        self.puppy_center = (148, 86)

        # Desktop roaming state
        self.roam_x = self.screen_w - 220
        self.roam_dir = -1
        self.roam_ticks_left = 0
        self.seconds_until_next_roam = 180

        # Drag state
        self._drag_x = 0
        self._drag_y = 0
        self._was_dragged = False

        self.container = tk.Frame(self.root)
        self.container.pack(fill=tk.BOTH, expand=True)

        self.build_countdown_ui()
        self.build_alert_ui()
        self.build_settings_ui()
        self.build_roaming_ui()

        self.apply_theme()
        self.enter_countdown_mode(self.interval_mins * 60, "● ACTIVE")
        self.position_bottom_right(265, 148)

        self.tick_timer()
        self.animate_loop()

    # -------------------- Persistence & Streaks --------------------
    def load_data(self):
        today = datetime.date.today()
        yesterday_str = (today - datetime.timedelta(days=1)).isoformat()
        today_str = today.isoformat()

        default_data = {
            "date": today_str,
            "glasses": 0,
            "streak": 0,
            "last_goal_date": "",
            "settings": {
                "interval_mins": 30,
                "snooze_mins": 10,
                "daily_goal": 8,
                "sound_enabled": True,
                "opacity": 0.90,
                "breed": "Golden",
                "theme": "Cyber Dark",
                "bedtime_hour": 22,
                "roaming_enabled": True,
            }
        }

        if os.path.exists(LOG_FILE):
            try:
                with open(LOG_FILE, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                default_data["settings"].update(loaded.get("settings", {}))
                default_data["streak"] = loaded.get("streak", 0)
                default_data["last_goal_date"] = loaded.get("last_goal_date", "")

                if loaded.get("date") == today_str:
                    default_data["glasses"] = int(loaded.get("glasses", 0))
                else:
                    if default_data["last_goal_date"] not in (today_str, yesterday_str):
                        default_data["streak"] = 0
            except (json.JSONDecodeError, ValueError, OSError):
                pass

        self.save_data(default_data)
        return default_data

    def save_data(self, data_obj=None):
        target = data_obj if data_obj is not None else self.data
        target["date"] = datetime.date.today().isoformat()
        if hasattr(self, "interval_mins"):
            target["settings"] = {
                "interval_mins": self.interval_mins,
                "snooze_mins": self.snooze_mins,
                "daily_goal": self.daily_goal,
                "sound_enabled": self.sound_enabled,
                "opacity": self.opacity,
                "breed": self.breed_name,
                "theme": self.theme_name,
                "bedtime_hour": self.bedtime_hour,
                "roaming_enabled": self.roaming_enabled,
            }
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            json.dump(target, f, indent=2)

    def log_glass(self):
        today_str = datetime.date.today().isoformat()
        self.data["glasses"] += 1
        if self.data["glasses"] >= self.daily_goal and self.data["last_goal_date"] != today_str:
            self.data["streak"] += 1
            self.data["last_goal_date"] = today_str
        self.save_data()

    def is_sleepy_night(self):
        hour = datetime.datetime.now().hour
        if self.bedtime_hour >= 12:
            return hour >= self.bedtime_hour or hour < 6
        return hour >= self.bedtime_hour and hour < 6

    # -------------------- Theme Styling --------------------
    def apply_theme(self):
        t = THEMES.get(self.theme_name, THEMES["Cyber Dark"])
        self.container.config(bg=t["bg"])

        self.cd_frame.config(bg=t["bg"], highlightbackground=t["border"])
        for w in (self.cd_top_bar, self.cd_mid_row, self.cd_stats_col, self.cd_btn_row):
            w.config(bg=t["bg"])
        self.status_pill.config(bg=t["bg"])
        self.timer_label.config(bg=t["bg"], fg=t["text"])
        self.cd_glasses_label.config(bg=t["bg"], fg=t["accent"])
        self.cd_streak_label.config(bg=t["bg"], fg=t["streak"])
        self.hud_bar.config(bg=t["trough"])
        self.gear_btn.config(bg=t["bg"], fg=t["subtext"])
        self.quit_btn.config(bg=t["bg"], fg=t["subtext"])
        self.pause_btn.config(bg=t["btn_sec"], fg=t["btn_sec_fg"])
        self.test_btn.config(bg=t["btn_sec"], fg=t["accent"])
        self.roam_now_btn.config(bg=t["btn_sec"], fg=t["btn_sec_fg"])

        self.card.config(bg=t["card"], highlightbackground=t["border"])
        self.alert_prompt.config(bg=t["card"], fg=t["text"])
        self.alert_sub.config(bg=t["card"], fg=t["accent"])
        self.alert_bar.config(bg=t["trough"])
        self.alert_btn_row.config(bg=t["card"])
        self.snooze_btn.config(bg=t["btn_sec"], fg=t["btn_sec_fg"])

        self.settings_frame.config(bg=t["bg"], highlightbackground=t["border"])
        self.settings_title.config(bg=t["bg"], fg=t["accent"])
        for row in self.settings_rows:
            row.config(bg=t["bg"])
        for lbl in self.settings_labels:
            lbl.config(bg=t["bg"], fg=t["text"])
        self.opacity_pct_label.config(bg=t["bg"], fg=t["accent"])
        self.opacity_slider.config(bg=t["bg"], troughcolor=t["trough"], activebackground=t["accent"])
        self.sound_chk.config(bg=t["bg"], fg=t["text"], selectcolor=t["trough"], activebackground=t["bg"])
        self.roam_chk.config(bg=t["bg"], fg=t["text"], selectcolor=t["trough"], activebackground=t["bg"])
        self.settings_btn_row.config(bg=t["bg"])
        self.cancel_settings_btn.config(bg=t["btn_sec"], fg=t["btn_sec_fg"])

    # -------------------- Window Drag & Positioning --------------------
    def bind_drag(self, widget):
        widget.bind("<ButtonPress-1>", self.start_drag)
        widget.bind("<B1-Motion>", self.on_drag)
        widget.bind("<ButtonRelease-1>", self.end_drag, add="+")

    def start_drag(self, event):
        self._drag_x = event.x
        self._drag_y = event.y
        self._was_dragged = False

    def on_drag(self, event):
        if abs(event.x - self._drag_x) > 4 or abs(event.y - self._drag_y) > 4:
            self._was_dragged = True
        x = self.root.winfo_x() + (event.x - self._drag_x)
        y = self.root.winfo_y() + (event.y - self._drag_y)
        self.root.geometry(f"+{x}+{y}")

    def end_drag(self, event):
        if self.mode == "alert" and self._was_dragged:
            self.cache_alert_screen_coords()

    def position_bottom_right(self, width, height):
        x = self.screen_w - width - 20
        y = self.screen_h - height - 60
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def center_window(self, width, height):
        x = (self.screen_w // 2) - (width // 2)
        y = (self.screen_h // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    # -------------------- UI 1: Countdown HUD --------------------
    def build_countdown_ui(self):
        self.cd_frame = tk.Frame(self.container, highlightthickness=1)
        self.bind_drag(self.cd_frame)

        self.cd_top_bar = tk.Frame(self.cd_frame)
        self.cd_top_bar.pack(fill=tk.X, padx=10, pady=(6, 0))
        self.bind_drag(self.cd_top_bar)

        self.status_pill = tk.Label(self.cd_top_bar, text="● ACTIVE", font=("Segoe UI", 8, "bold"), fg="#4ade80")
        self.status_pill.pack(side=tk.LEFT)
        self.bind_drag(self.status_pill)

        self.quit_btn = tk.Button(
            self.cd_top_bar, text="✕", command=self.quit_app, bd=0,
            activeforeground="#f87171", font=("Segoe UI", 9, "bold"), cursor="hand2"
        )
        self.quit_btn.pack(side=tk.RIGHT, padx=(4, 0))

        self.gear_btn = tk.Button(
            self.cd_top_bar, text="⚙", command=self.enter_settings_mode, bd=0,
            font=("Segoe UI", 10), cursor="hand2"
        )
        self.gear_btn.pack(side=tk.RIGHT, padx=4)

        self.cd_mid_row = tk.Frame(self.cd_frame)
        self.cd_mid_row.pack(fill=tk.X, padx=12, pady=(2, 4))
        self.bind_drag(self.cd_mid_row)

        self.timer_label = tk.Label(self.cd_mid_row, text="30:00", font=("Segoe UI", 26, "bold"))
        self.timer_label.pack(side=tk.LEFT)
        self.bind_drag(self.timer_label)

        self.cd_stats_col = tk.Frame(self.cd_mid_row)
        self.cd_stats_col.pack(side=tk.RIGHT, pady=4)
        self.bind_drag(self.cd_stats_col)

        self.cd_glasses_label = tk.Label(self.cd_stats_col, text="💧 0 / 8", font=("Segoe UI", 10, "bold"))
        self.cd_glasses_label.pack(anchor="e")

        self.cd_streak_label = tk.Label(self.cd_stats_col, text="🔥 0d streak", font=("Segoe UI", 8, "bold"))
        self.cd_streak_label.pack(anchor="e")

        self.hud_bar_w = 240
        self.hud_bar = tk.Canvas(self.cd_frame, width=self.hud_bar_w, height=5, highlightthickness=0)
        self.hud_bar.pack(padx=12, pady=(0, 8))

        self.cd_btn_row = tk.Frame(self.cd_frame)
        self.cd_btn_row.pack(fill=tk.X, padx=10, pady=(0, 8))

        tk.Button(
            self.cd_btn_row, text="+1 Glass", command=self.drink_early, bd=0,
            bg="#0284c7", fg="white", font=("Segoe UI", 8, "bold"),
            padx=7, pady=3, cursor="hand2"
        ).pack(side=tk.LEFT, padx=2)

        self.pause_btn = tk.Button(
            self.cd_btn_row, text="Pause", command=self.toggle_pause, bd=0,
            font=("Segoe UI", 8), padx=7, pady=3, cursor="hand2"
        )
        self.pause_btn.pack(side=tk.LEFT, padx=2)

        self.roam_now_btn = tk.Button(
            self.cd_btn_row, text="Walk", command=self.start_roaming_mode, bd=0,
            font=("Segoe UI", 8), padx=6, pady=3, cursor="hand2"
        )
        self.roam_now_btn.pack(side=tk.LEFT, padx=2)

        self.test_btn = tk.Button(
            self.cd_btn_row, text="Test Pup", command=self.enter_alert_mode, bd=0,
            font=("Segoe UI", 8, "bold"), padx=7, pady=3, cursor="hand2"
        )
        self.test_btn.pack(side=tk.RIGHT, padx=2)

    # -------------------- UI 2: Interactive Puppy Alert --------------------
    def build_alert_ui(self):
        self.alert_frame = tk.Frame(self.container, bg=TRANSPARENT_KEY)
        self.bind_drag(self.alert_frame)

        self.canvas = tk.Canvas(
            self.alert_frame, width=320, height=205, bg=TRANSPARENT_KEY, highlightthickness=0
        )
        self.canvas.pack(pady=(2, 0))
        self.bind_drag(self.canvas)
        self.canvas.bind("<ButtonRelease-1>", self.on_canvas_click)
        self.canvas.bind("<Motion>", self.on_canvas_hover)

        self.card = tk.Frame(self.alert_frame, highlightthickness=2)
        self.card.pack(padx=12, pady=(0, 8), fill=tk.X)
        self.bind_drag(self.card)

        self.alert_prompt = tk.Label(self.card, text="Woof! Time to hydrate!", font=("Segoe UI", 11, "bold"))
        self.alert_prompt.pack(pady=(8, 2))
        self.bind_drag(self.alert_prompt)

        self.alert_sub = tk.Label(self.card, text="", font=("Segoe UI", 9, "bold"))
        self.alert_sub.pack(pady=(0, 6))

        self.alert_bar_w = 260
        self.alert_bar = tk.Canvas(self.card, width=self.alert_bar_w, height=10, highlightthickness=0)
        self.alert_bar.pack(pady=(0, 10))

        self.alert_btn_row = tk.Frame(self.card)
        self.alert_btn_row.pack(pady=(0, 10))

        self.drank_btn = tk.Button(
            self.alert_btn_row, text="✓ Drank Water", command=self.on_drank_water, bd=0,
            bg="#16a34a", fg="white", font=("Segoe UI", 9, "bold"),
            padx=10, pady=5, cursor="hand2"
        )
        self.drank_btn.pack(side=tk.LEFT, padx=4)

        self.treat_btn = tk.Button(
            self.alert_btn_row, text="🦴 Treat", command=self.give_treat, bd=0,
            bg="#d97706", fg="white", font=("Segoe UI", 9, "bold"),
            padx=8, pady=5, cursor="hand2"
        )
        self.treat_btn.pack(side=tk.LEFT, padx=4)

        self.snooze_btn = tk.Button(
            self.alert_btn_row, text=f"Snooze ({self.snooze_mins}m)", command=self.on_snooze, bd=0,
            font=("Segoe UI", 9), padx=8, pady=5, cursor="hand2"
        )
        self.snooze_btn.pack(side=tk.LEFT, padx=4)

    def on_canvas_hover(self, event):
        px, py = self.puppy_center
        self.canvas.config(cursor="hand2" if math.hypot(event.x - px, event.y - py) <= 68 else "")

    def on_canvas_click(self, event):
        if self._was_dragged or self.sip_frames_left > 0:
            return
        px, py = self.puppy_center
        if math.hypot(event.x - px, event.y - py) <= 72:
            self.spin_frames_left = self.spin_total_frames
            self.happiness = 1.0
            self.play_sound("yawn" if self.is_sleepy_night() else "yip")

    def give_treat(self):
        if self.sip_frames_left > 0:
            return
        self.backflip_frames_left = self.backflip_total_frames
        self.happiness = 1.0
        self.play_sound("yip")

        if not self.treat_given_this_alert:
            self.treat_given_this_alert = True
            self.data["streak"] += 1
            self.save_data()
            self.refresh_alert_ui()
            self.treat_btn.config(text="🦴 +1 Streak!", bg="#b45309")

    # -------------------- UI 3: Settings View --------------------
    def build_settings_ui(self):
        self.settings_frame = tk.Frame(self.container, highlightthickness=1)
        self.bind_drag(self.settings_frame)

        self.settings_title = tk.Label(self.settings_frame, text="⚙ HUD Settings", font=("Segoe UI", 10, "bold"))
        self.settings_title.pack(pady=(8, 4))

        self.settings_rows = []
        self.settings_labels = []

        def add_row(label_text):
            r = tk.Frame(self.settings_frame)
            r.pack(fill=tk.X, padx=14, pady=2)
            lbl = tk.Label(r, text=label_text, font=("Segoe UI", 9))
            lbl.pack(side=tk.LEFT)
            self.settings_rows.append(r)
            self.settings_labels.append(lbl)
            return r

        r_breed = add_row("Puppy Breed:")
        self.breed_var = tk.StringVar(value=self.breed_name)
        ttk.Combobox(
            r_breed, textvariable=self.breed_var, values=list(BREEDS.keys()),
            state="readonly", width=11
        ).pack(side=tk.RIGHT)

        r_theme = add_row("Color Theme:")
        self.theme_var = tk.StringVar(value=self.theme_name)
        ttk.Combobox(
            r_theme, textvariable=self.theme_var, values=list(THEMES.keys()),
            state="readonly", width=11
        ).pack(side=tk.RIGHT)

        r_int = add_row("Interval (mins):")
        self.interval_var = tk.IntVar(value=self.interval_mins)
        tk.Spinbox(r_int, from_=1, to=120, width=5, textvariable=self.interval_var).pack(side=tk.RIGHT)

        r_goal = add_row("Daily Goal:")
        self.goal_var = tk.IntVar(value=self.daily_goal)
        tk.Spinbox(r_goal, from_=1, to=20, width=5, textvariable=self.goal_var).pack(side=tk.RIGHT)

        r_bed = add_row("Night Mode Hour (0-23):")
        self.bedtime_var = tk.IntVar(value=self.bedtime_hour)
        tk.Spinbox(r_bed, from_=0, to=23, width=5, textvariable=self.bedtime_var).pack(side=tk.RIGHT)

        r_op = add_row("Opacity:")
        self.opacity_pct_label = tk.Label(r_op, text=f"{int(self.opacity * 100)}%", font=("Segoe UI", 9, "bold"))
        self.opacity_pct_label.pack(side=tk.RIGHT)

        self.opacity_var = tk.IntVar(value=int(self.opacity * 100))
        self.opacity_slider = tk.Scale(
            self.settings_frame, from_=30, to=100, orient=tk.HORIZONTAL,
            variable=self.opacity_var, command=self.on_opacity_slide,
            showvalue=False, highlightthickness=0, bd=0, length=235
        )
        self.opacity_slider.pack(padx=14, pady=(1, 3))

        self.sound_var = tk.BooleanVar(value=self.sound_enabled)
        self.sound_chk = tk.Checkbutton(
            self.settings_frame, text="Bark / yawn every 15s on alert",
            variable=self.sound_var, font=("Segoe UI", 8)
        )
        self.sound_chk.pack(anchor="w", padx=12)

        self.roam_var = tk.BooleanVar(value=self.roaming_enabled)
        self.roam_chk = tk.Checkbutton(
            self.settings_frame, text="Desktop roaming walk above taskbar",
            variable=self.roam_var, font=("Segoe UI", 8)
        )
        self.roam_chk.pack(anchor="w", padx=12)

        self.settings_btn_row = tk.Frame(self.settings_frame)
        self.settings_btn_row.pack(pady=(6, 10))

        tk.Button(
            self.settings_btn_row, text="Save & Apply", command=self.save_settings, bd=0,
            bg="#0284c7", fg="white", font=("Segoe UI", 9, "bold"),
            padx=12, pady=4, cursor="hand2"
        ).pack(side=tk.LEFT, padx=4)

        self.cancel_settings_btn = tk.Button(
            self.settings_btn_row, text="Cancel", command=self.cancel_settings, bd=0,
            font=("Segoe UI", 9), padx=10, pady=4, cursor="hand2"
        )
        self.cancel_settings_btn.pack(side=tk.LEFT, padx=4)

    def on_opacity_slide(self, val):
        pct = int(float(val))
        self.opacity_pct_label.config(text=f"{pct}%")
        try:
            self.root.attributes("-alpha", pct / 100.0)
        except tk.TclError:
            pass

    # -------------------- UI 4: Desktop Roaming Canvas --------------------
    def build_roaming_ui(self):
        self.roaming_frame = tk.Frame(self.container, bg=TRANSPARENT_KEY)
        self.roam_canvas = tk.Canvas(
            self.roaming_frame, width=140, height=130, bg=TRANSPARENT_KEY, highlightthickness=0
        )
        self.roam_canvas.pack()
        self.roam_canvas.bind("<Button-1>", lambda e: self.enter_countdown_mode(self.remaining_seconds, "● ACTIVE"))
        self.roam_canvas.config(cursor="hand2")

    # -------------------- Mode Switching --------------------
    def hide_all_frames(self):
        self.cd_frame.pack_forget()
        self.alert_frame.pack_forget()
        self.settings_frame.pack_forget()
        self.roaming_frame.pack_forget()

    def enter_countdown_mode(self, seconds, status_text="● ACTIVE"):
        was_roaming = (self.mode == "roaming")
        self.mode = "countdown"
        self.remaining_seconds = seconds
        self.paused = False
        self.spin_frames_left = 0
        self.backflip_frames_left = 0
        self.sip_frames_left = 0
        self.pause_btn.config(text="Pause")
        self.stop_chime()

        self.hide_all_frames()
        self.cd_frame.pack(fill=tk.BOTH, expand=True)

        try:
            self.root.wm_attributes("-transparentcolor", "")
            self.root.attributes("-alpha", self.opacity)
        except tk.TclError:
            pass

        self.status_pill.config(text=status_text, fg="#4ade80")
        self.update_countdown_ui()
        if was_roaming:
            self.position_bottom_right(265, 148)
        else:
            self.root.geometry("265x148")

    def start_roaming_mode(self):
        if self.mode != "countdown" or self.paused:
            return
        self.mode = "roaming"
        self.roam_ticks_left = 14
        self.roam_x = self.screen_w - 220
        self.roam_dir = -1

        self.hide_all_frames()
        self.roaming_frame.pack(fill=tk.BOTH, expand=True)

        try:
            # Keep -alpha at 1.0 when -transparentcolor is active to prevent Windows DWM lag!
            self.root.attributes("-alpha", 1.0)
            self.root.wm_attributes("-transparentcolor", TRANSPARENT_KEY)
        except tk.TclError:
            pass

        self.root.geometry(f"140x130+{int(self.roam_x)}+{self.screen_h - 172}")

    def cache_alert_screen_coords(self):
        """Cache screen coordinates of canvas & Drank button so animation frames never stall."""
        try:
            self._canvas_screen_origin = (self.canvas.winfo_rootx(), self.canvas.winfo_rooty())
            bw = max(1, self.drank_btn.winfo_width())
            bh = max(1, self.drank_btn.winfo_height())
            self._btn_screen_center = (
                self.drank_btn.winfo_rootx() + (bw * 0.5),
                self.drank_btn.winfo_rooty() + (bh * 0.5),
            )
        except tk.TclError:
            pass

    def enter_alert_mode(self):
        self.mode = "alert"
        self.paused = False
        self.spin_frames_left = 0
        self.backflip_frames_left = 0
        self.sip_frames_left = 0
        self.treat_given_this_alert = False
        self._last_mood_key = None
        self.treat_btn.config(text="🦴 Treat", bg="#d97706")
        self.data = self.load_data()

        self.hide_all_frames()
        self.alert_frame.pack(fill=tk.BOTH, expand=True)

        try:
            # Setting -alpha to 1.0 with -transparentcolor avoids heavy Windows DWM per-pixel alpha blending
            self.root.attributes("-alpha", 1.0)
            self.root.wm_attributes("-transparentcolor", TRANSPARENT_KEY)
        except tk.TclError:
            pass

        self.refresh_alert_ui()
        self.center_window(320, 345)
        self.root.update_idletasks()
        self.cache_alert_screen_coords()
        self.start_chime_loop()

    def enter_settings_mode(self):
        self.mode = "settings"
        self.breed_var.set(self.breed_name)
        self.theme_var.set(self.theme_name)
        self.interval_var.set(self.interval_mins)
        self.goal_var.set(self.daily_goal)
        self.bedtime_var.set(self.bedtime_hour)
        self.opacity_var.set(int(self.opacity * 100))
        self.opacity_pct_label.config(text=f"{int(self.opacity * 100)}%")
        self.sound_var.set(self.sound_enabled)
        self.roam_var.set(self.roaming_enabled)

        self.hide_all_frames()
        self.settings_frame.pack(fill=tk.BOTH, expand=True)
        self.root.geometry("265x315")

    def save_settings(self):
        self.breed_name = self.breed_var.get()
        self.theme_name = self.theme_var.get()
        self.interval_mins = max(1, int(self.interval_var.get()))
        self.daily_goal = max(1, int(self.goal_var.get()))
        self.bedtime_hour = max(0, min(23, int(self.bedtime_var.get())))
        self.opacity = max(0.30, min(1.0, int(self.opacity_var.get()) / 100.0))
        self.sound_enabled = bool(self.sound_var.get())
        self.roaming_enabled = bool(self.roam_var.get())
        self.save_data()
        self.apply_theme()
        self.enter_countdown_mode(self.interval_mins * 60, "● UPDATED")

    def cancel_settings(self):
        self.enter_countdown_mode(self.remaining_seconds, "● ACTIVE")

    # -------------------- UI Refresh & Actions --------------------
    def update_countdown_ui(self):
        mins, secs = divmod(max(0, self.remaining_seconds), 60)
        self.timer_label.config(text=f"{mins:02d}:{secs:02d}")
        glasses = self.data["glasses"]
        streak = self.data["streak"]
        self.cd_glasses_label.config(text=f"💧 {glasses} / {self.daily_goal}")
        self.cd_streak_label.config(text=f"🔥 {streak}d streak")

        self.hud_bar.delete("all")
        ratio = min(glasses / self.daily_goal, 1.0)
        fill_w = int(self.hud_bar_w * ratio)
        color = "#4ade80" if glasses >= self.daily_goal else THEMES[self.theme_name]["accent"]
        if fill_w > 0:
            self.hud_bar.create_rectangle(0, 0, fill_w, 5, fill=color, outline="")

    def refresh_alert_ui(self):
        glasses = self.data["glasses"]
        goal_hit = glasses >= self.daily_goal
        pct = min(int((glasses / self.daily_goal) * 100), 100)
        self.alert_sub.config(
            text=f"💧 {glasses} / {self.daily_goal} ({pct}%)  •  🔥 {self.data['streak']}d streak",
            fg="#4ade80" if goal_hit else THEMES[self.theme_name]["accent"]
        )

        self.alert_bar.delete("all")
        fill_w = int(self.alert_bar_w * min(glasses / self.daily_goal, 1.0))
        color = "#22c55e" if goal_hit else THEMES[self.theme_name]["accent"]
        if fill_w > 0:
            self.alert_bar.create_rectangle(0, 0, fill_w, 10, fill=color, outline="")

    def on_drank_water(self):
        if self.sip_frames_left > 0:
            return
        self.log_glass()
        self.refresh_alert_ui()
        self.stop_chime()
        self.sip_frames_left = self.sip_total_frames
        self.play_sound("sip")

    def drink_early(self):
        self.log_glass()
        self.enter_countdown_mode(self.interval_mins * 60, "● +1 LOGGED")

    def on_snooze(self):
        self.enter_countdown_mode(self.snooze_mins * 60, "● SNOOZED")

    def toggle_pause(self):
        self.paused = not self.paused
        if self.paused:
            self.pause_btn.config(text="Resume")
            self.status_pill.config(text="❚❚ PAUSED", fg="#fbbf24")
        else:
            self.pause_btn.config(text="Pause")
            self.status_pill.config(text="● ACTIVE", fg="#4ade80")

    def quit_app(self):
        self.stop_chime()
        self.root.destroy()

    # -------------------- Loops: Timer, Audio & Smooth 80ms Animation --------------------
    def tick_timer(self):
        if self.data.get("date") != datetime.date.today().isoformat():
            self.data = self.load_data()
            if self.mode == "countdown":
                self.update_countdown_ui()

        if self.mode in ("countdown", "roaming") and not self.paused:
            if self.remaining_seconds <= 0:
                self.enter_alert_mode()
            else:
                self.remaining_seconds -= 1
                if self.mode == "countdown":
                    self.update_countdown_ui()
                    if self.roaming_enabled:
                        self.seconds_until_next_roam -= 1
                        if self.seconds_until_next_roam <= 0:
                            self.seconds_until_next_roam = 180
                            self.start_roaming_mode()
                elif self.mode == "roaming":
                    self.roam_ticks_left -= 1
                    if self.roam_ticks_left <= 0:
                        self.enter_countdown_mode(self.remaining_seconds, "● ACTIVE")

        self.root.after(1000, self.tick_timer)

    def play_sound(self, kind="bark"):
        if not self.sound_enabled:
            return
        if HAS_WINSOUND:
            if kind == "bark" and os.path.exists(CUSTOM_BARK_WAV):
                winsound.PlaySound(CUSTOM_BARK_WAV, winsound.SND_FILENAME | winsound.SND_ASYNC)
            else:
                winsound.PlaySound(self.sounds[kind], winsound.SND_MEMORY | winsound.SND_ASYNC)
        else:
            self.root.bell()

    def start_chime_loop(self):
        self.stop_chime()
        self.play_sound("yawn" if self.is_sleepy_night() else "bark")
        self.chime_job = self.root.after(CHIME_REPEAT_MS, self.start_chime_loop)

    def stop_chime(self):
        if self.chime_job is not None:
            self.root.after_cancel(self.chime_job)
            self.chime_job = None

    def get_mouse_tracking_and_mood(self, head_cx, head_cy):
        # Sample pointer every 2nd frame using cached widget coordinates (zero OS layout queries)
        if self.anim_frame % 2 == 0:
            try:
                mx, my = self.root.winfo_pointerxy()
                orig_x, orig_y = self._canvas_screen_origin
                vx = mx - (orig_x + head_cx)
                vy = my - (orig_y + head_cy)
                dist_head = math.hypot(vx, vy)
                if dist_head > 1:
                    scale = min(3.2, dist_head / 35.0)
                    self._cached_pupil = ((vx / dist_head) * scale, (vy / dist_head) * scale)
                else:
                    self._cached_pupil = (0.0, 0.0)

                btn_cx, btn_cy = self._btn_screen_center
                dist_btn = math.hypot(mx - btn_cx, my - btn_cy)
                self._cached_target_h = 1.0 - max(0.0, min(1.0, (dist_btn - 45.0) / 375.0))
            except tk.TclError:
                pass
        return self._cached_pupil[0], self._cached_pupil[1], self._cached_target_h

    def set_banner_if_changed(self, mood_key, text, fg, border_color):
        """Only re-configure Tkinter labels when the mood state actually changes."""
        if self._last_mood_key != mood_key:
            self._last_mood_key = mood_key
            self.alert_prompt.config(text=text, fg=fg)
            self.card.config(highlightbackground=border_color)

    def draw_sleeping_cap(self, canvas, cx, cy, cos_a=1.0):
        if cos_a <= 0.15:
            return
        cap_w = 24 * cos_a
        canvas.create_polygon(
            cx - cap_w, cy - 22, cx + cap_w, cy - 22, cx - (34 * cos_a), cy - 52,
            fill="#6366f1", outline="#312e81", width=2
        )
        canvas.create_oval(
            cx - cap_w - 2, cy - 27, cx + cap_w + 2, cy - 17,
            fill="#f8fafc", outline="#cbd5e1", width=1
        )
        px, py = cx - (34 * cos_a), cy - 52
        canvas.create_oval(px - 6, py - 6, px + 6, py + 6, fill="#ffffff", outline="#cbd5e1", width=1)

    def animate_loop(self):
        if self.mode == "alert":
            self.render_alert_puppy()
        elif self.mode == "roaming":
            self.render_roaming_puppy()

        self.anim_frame += 1
        self.root.after(80, self.animate_loop)  # Smooth ~12.5 FPS without DWM stalls

    # -------------------- Render 1: Desktop Roaming Puppy --------------------
    def render_roaming_puppy(self):
        prev_x = int(self.roam_x)
        self.roam_x += self.roam_dir * 5
        if self.roam_x <= 20:
            self.roam_x = 20
            self.roam_dir = 1
        elif self.roam_x >= self.screen_w - 160:
            self.roam_x = self.screen_w - 160
            self.roam_dir = -1

        new_x = int(self.roam_x)
        if new_x != prev_x:
            self.root.geometry(f"+{new_x}+{self.screen_h - 172}")

        b = BREEDS.get(self.breed_name, BREEDS["Golden"])
        c = self.roam_canvas
        c.delete("all")

        bob = abs(math.sin(self.anim_frame * 0.65)) * 6
        cx, cy = 70, 52 - bob
        d = self.roam_dir

        wag = math.sin(self.anim_frame * 1.3) * 8
        c.create_line(
            cx - (d * 22), cy + 28, cx - (d * 38), cy + 12 + wag,
            width=6, capstyle=tk.ROUND, fill=b["body"]
        )

        step = math.sin(self.anim_frame * 1.0) * 9
        leg_len = 14 if b["corgi"] else 20
        c.create_line(cx - 12, cy + 42, cx - 12 + step, cy + 42 + leg_len, width=6, capstyle=tk.ROUND, fill=b["ear"])
        c.create_line(cx + 12, cy + 42, cx + 12 - step, cy + 42 + leg_len, width=6, capstyle=tk.ROUND, fill=b["ear"])

        c.create_oval(cx - 26, cy + 16, cx + 26, cy + 48, fill=b["body"], outline=b["outline"], width=2)
        if b["spots"]:
            c.create_oval(cx - 10, cy + 22, cx - 2, cy + 30, fill="#1e293b", outline="")
            c.create_oval(cx + 4, cy + 28, cx + 13, cy + 37, fill="#1e293b", outline="")

        hx, hy = cx + (d * 18), cy + 6
        c.create_oval(hx - 20, hy - 20, hx + 20, hy + 18, fill=b["head"], outline=b["outline"], width=2)
        c.create_oval(hx + (d * 6) - 10, hy - 2, hx + (d * 6) + 10, hy + 13, fill=b["muzzle"], outline="")
        ear_h = 26 if b["corgi"] else 22
        c.create_oval(hx - (d * 10) - 7, hy - 14, hx - (d * 10) + 7, hy - 14 + ear_h, fill=b["ear"], outline=b["outline"], width=2)

        ex = hx + (d * 8)
        c.create_oval(ex - 4, hy - 9, ex + 4, hy - 1, fill="#ffffff", outline="")
        c.create_oval(ex - 2, hy - 7, ex + 3, hy - 2, fill=b["eye"], outline="")
        nx = hx + (d * 17)
        c.create_oval(nx - 3, hy + 1, nx + 3, hy + 6, fill="#1e1b4b", outline="")

        mins_left = max(1, (self.remaining_seconds + 59) // 60)
        c.create_text(cx, cy - 28, text=f"💧 {mins_left}m", font=("Segoe UI", 9, "bold"), fill="#38bdf8")

    # -------------------- Render 2: Full Interactive Alert Puppy --------------------
    def render_alert_puppy(self):
        b = BREEDS.get(self.breed_name, BREEDS["Golden"])
        sleepy = self.is_sleepy_night()
        pupil_dx, pupil_dy, target_happiness = self.get_mouse_tracking_and_mood(148, 86)

        if self.sip_frames_left > 0:
            self.sip_frames_left -= 1
            if self.sip_frames_left == 0:
                self.enter_countdown_mode(self.interval_mins * 60, "● LOGGED")
                return
            self.render_sipping_puppy(b)
            return

        is_backflip = self.backflip_frames_left > 0
        is_spinning = self.spin_frames_left > 0

        spin_angle = 0.0
        flip_angle = 0.0
        jump_height = 0.0

        if is_backflip:
            prog = 1.0 - (self.backflip_frames_left / self.backflip_total_frames)
            flip_angle = prog * 2.0 * math.pi
            jump_height = math.sin(prog * math.pi) * 34.0
            self.happiness = 1.0
            self.backflip_frames_left -= 1
        elif is_spinning:
            prog = 1.0 - (self.spin_frames_left / self.spin_total_frames)
            spin_angle = prog * 2.0 * math.pi
            jump_height = math.sin(prog * math.pi) * 28.0
            self.happiness = 1.0
            self.spin_frames_left -= 1
        else:
            self.happiness = (self.happiness * 0.72) + (target_happiness * 0.28)

        h = self.happiness
        cos_a = math.cos(spin_angle)
        sin_a = math.sin(spin_angle)

        t = THEMES[self.theme_name]
        if is_backflip:
            self.set_banner_if_changed("backflip", "BACKFLIP!! +1 Streak Treat! 🦴✨", "#fde047", "#fde047")
        elif is_spinning:
            self.set_banner_if_changed("spin", "Yip-Yip!! So happy! ♥♥♥", "#fde047", "#fde047")
        elif sleepy:
            self.set_banner_if_changed("sleepy", "*Yawn*... Bedtime sip before sleep? 💤", "#a5b4fc", "#818cf8")
        elif h >= 0.68:
            self.set_banner_if_changed("happy", "Yay!! Click to hydrate! ♥", "#4ade80", "#22c55e")
        elif h <= 0.32:
            self.set_banner_if_changed("sad", "Whimper... Don't leave me dry...", "#93c5fd", "#64748b")
        else:
            self.set_banner_if_changed("neutral", "Woof! Time to drink water!", t["text"], t["border"])

        self.canvas.delete("all")

        bounce_amp = 1.5 if sleepy else (2.0 + h * 9.0)
        sway_amp = 1.0 if sleepy else (1.5 + h * 6.5)
        phase = self.anim_frame * (0.38 if sleepy else (0.65 + h * 0.55))

        dx = 0.0 if (is_spinning or is_backflip) else math.sin(phase) * sway_amp
        base_dy = -abs(math.cos(phase)) * bounce_amp if (h > 0.35 and not sleepy) else math.sin(phase * 0.7) * 1.5
        dy = base_dy - jump_height

        cx = 148 + dx
        cy = 86 + dy
        self.puppy_center = (cx, cy + 20)

        def sx(offset_x):
            return cx + (offset_x * cos_a)

        if jump_height > 2:
            sr = max(10, 26 - int(jump_height * 0.45))
            self.canvas.create_oval(148 - sr, 166, 148 + sr, 174, fill="#1e293b", outline="")

        corgi_ear_shift = -10.0 if b["corgi"] else 0.0
        ear_droop = 10.0 if sleepy else ((1.0 - h) * 18.0)
        ear_bounce = math.sin(phase * 2.0) * (1.0 if sleepy else (1.5 + h * 7.5))
        ear_y_offset = (-6.0 if (is_spinning or is_backflip) else (ear_droop + ear_bounce)) + corgi_ear_shift

        tail_speed = 0.5 if sleepy else (0.9 + h * 1.6)
        tail_wag = math.sin(self.anim_frame * tail_speed) * (3.0 if sleepy else (4.0 + h * 14.0))
        raw_tail_dx = 16.0 + (h * 12.0) + (tail_wag * 0.4)
        tail_dy = 8.0 - (h * 38.0) - abs(tail_wag * 0.5)

        paw_l = -18.0 if (is_spinning or is_backflip) else ((-14.0 * h) * abs(math.sin(phase)) + (1.0 - h) * 8.0)
        paw_r = -18.0 if (is_spinning or is_backflip) else ((-14.0 * h) * abs(math.cos(phase)) + (1.0 - h) * 8.0)

        if is_spinning or is_backflip:
            for k in range(6):
                ang = (spin_angle + flip_angle) + (k * math.pi / 3.0)
                px = cx + math.cos(ang) * 68
                py = (cy + 15) + math.sin(ang) * 48
                self.canvas.create_text(
                    px, py, text="🦴" if is_backflip and k % 2 == 0 else "♥",
                    font=("Segoe UI", 14, "bold"), fill="#fb7185"
                )
        elif sleepy:
            z_off = (self.anim_frame % 6) * 3
            self.canvas.create_text(cx + 55, cy - 32 - z_off, text="z", font=("Segoe UI", 11, "bold"), fill="#a5b4fc")
            self.canvas.create_text(cx + 68, cy - 45 - z_off, text="Z", font=("Segoe UI", 14, "bold"), fill="#818cf8")
        elif h >= 0.65:
            if (self.anim_frame // 2) % 2 == 0:
                self.canvas.create_text(cx - 72, cy - 34, text="♥", font=("Segoe UI", 15, "bold"), fill="#fb7185")
                self.canvas.create_text(cx + 72, cy - 28, text="💧", font=("Segoe UI", 14))
            else:
                self.canvas.create_text(cx + 70, cy - 38, text="♥", font=("Segoe UI", 16, "bold"), fill="#fb7185")
                self.canvas.create_text(cx + 66, cy + 4, text="✦", font=("Segoe UI", 12, "bold"), fill="#38bdf8")
        elif h <= 0.35:
            drop_y = (self.anim_frame % 6) * 3
            self.canvas.create_text(cx - 66, cy - 20 + drop_y, text="💧", font=("Segoe UI", 13))
            self.canvas.create_text(cx + 66, cy - 24, text="...", font=("Segoe UI", 14, "bold"), fill="#93c5fd")

        upside_down = is_backflip and (math.cos(flip_angle) < 0)

        if cos_a >= 0:
            tx0, tx1 = sx(18), sx(18 + raw_tail_dx)
            self.canvas.create_line(
                tx0, cy + 56, tx1, cy + 56 + tail_dy,
                width=8, capstyle=tk.ROUND, fill=b["body"]
            )
            self.canvas.create_oval(
                tx1 - 4.5, cy + 52 + tail_dy, tx1 + 4.5, cy + 61 + tail_dy,
                fill=b["muzzle"], outline=""
            )

        body_rx = max(16.0, (25.0 if b["corgi"] else 23.0) * abs(cos_a) + 14.0 * abs(sin_a))
        body_top = cy + (24 if b["corgi"] else 20)
        body_bot = cy + (68 if b["corgi"] else 72)
        self.canvas.create_oval(
            cx - body_rx, body_top, cx + body_rx, body_bot,
            fill=b["body"], outline=b["outline"], width=2
        )
        if cos_a > 0.15:
            tummy_rx = 13.0 * cos_a
            self.canvas.create_oval(
                cx - tummy_rx, body_top + 10, cx + tummy_rx, body_bot - 5,
                fill=b["muzzle"], outline=""
            )
            if b["spots"]:
                self.canvas.create_oval(sx(-14), cy + 34, sx(-8), cy + 41, fill="#1e293b", outline="")
                self.canvas.create_oval(sx(9), cy + 46, sx(16), cy + 54, fill="#1e293b", outline="")

        collar_rx = body_rx * 0.72
        self.canvas.create_line(
            cx - collar_rx, body_top + 2, cx + collar_rx, body_top + 2,
            width=6, fill=b["collar"], capstyle=tk.ROUND
        )
        if cos_a > 0.1:
            bell_x = sx(0)
            self.canvas.create_oval(bell_x - 5, body_top, bell_x + 5, body_top + 10, fill="#fde047", outline="#b45309", width=1)

        paw_y0 = cy + (62 if b["corgi"] else 64)
        paw_y1 = cy + (73 if b["corgi"] else 78)
        for side in (-1, 1):
            px0, px1 = sx(side * 6), sx(side * 22)
            x_min, x_max = min(px0, px1), max(px0, px1)
            self.canvas.create_oval(x_min, paw_y0, x_max, paw_y1, fill=b["body"], outline=b["outline"], width=2)
            if cos_a > 0.2:
                pad_cx = (x_min + x_max) / 2.0
                self.canvas.create_oval(pad_cx - 3, paw_y0 + 4, pad_cx + 3, paw_y1 - 3, fill="#fda4af", outline="")

        ear_h = 44 if b["corgi"] else 38
        for side in (-1, 1):
            ex0, ex1 = sx(side * 18), sx(side * 44)
            x_min, x_max = min(ex0, ex1), max(ex0, ex1)
            if x_max - x_min < 8:
                mid = (x_min + x_max) / 2.0
                x_min, x_max = mid - 4, mid + 4
            self.canvas.create_oval(
                x_min, cy - 16 + ear_y_offset, x_max, cy - 16 + ear_h + ear_y_offset,
                fill=b["ear"], outline=b["outline"], width=2
            )

        head_rx = max(22.0, 30.0 * abs(cos_a) + 22.0 * abs(sin_a))
        self.canvas.create_oval(
            cx - head_rx, cy - 32, cx + head_rx, cy + 24,
            fill=b["head"], outline=b["outline"], width=2
        )

        if cos_a > 0.1 and not upside_down:
            p_x0, p_x1 = sx(4), sx(25)
            self.canvas.create_oval(min(p_x0, p_x1), cy - 22, max(p_x0, p_x1), cy + 2, fill=b["patch"], outline="")

            b_rx = 4.0 * cos_a
            self.canvas.create_oval(cx - b_rx, cy - 26, cx + b_rx, cy - 8, fill=b["muzzle"], outline="")
            m_rx = 16.0 * cos_a
            self.canvas.create_oval(cx - m_rx, cy - 4, cx + m_rx, cy + 18, fill=b["muzzle"], outline=b["outline"], width=1)

            if b["spots"]:
                self.canvas.create_oval(sx(-21), cy - 20, sx(-14), cy - 13, fill="#1e293b", outline="")

            if h >= 0.45 and not sleepy:
                cheek_color = "#fb7185" if h >= 0.72 else "#fda4af"
                for side in (-1, 1):
                    c0, c1 = sx(side * 13), sx(side * 24)
                    self.canvas.create_oval(min(c0, c1), cy + 2, max(c0, c1), cy + 10, fill=cheek_color, outline="")

            for side in (-1, 1):
                e0, e1 = sx(side * 6), sx(side * 20)
                ex_min, ex_max = min(e0, e1), max(e0, e1)
                if ex_max - ex_min > 3:
                    if sleepy:
                        self.canvas.create_arc(
                            ex_min + 1, cy - 14, ex_max - 1, cy - 5,
                            start=190, extent=160, style=tk.ARC, width=2, outline=b["outline"]
                        )
                    else:
                        self.canvas.create_oval(ex_min, cy - 17, ex_max, cy - 2, fill="#ffffff", outline=b["outline"], width=1)
                        eye_cx = ((ex_min + ex_max) / 2.0) + (pupil_dx * cos_a)
                        eye_cy = cy - 9.5 + pupil_dy
                        pr = max(2.0, 5.0 * cos_a)
                        self.canvas.create_oval(eye_cx - pr, eye_cy - 5, eye_cx + pr, eye_cy + 5, fill=b["eye"], outline="")
                        if cos_a > 0.45:
                            self.canvas.create_oval(eye_cx - 3, eye_cy - 3, eye_cx, eye_cy, fill="#ffffff", outline="")
                            self.canvas.create_oval(eye_cx + 1, eye_cy + 1, eye_cx + 3, eye_cy + 3, fill="#ffffff", outline="")

            if h >= 0.38 or sleepy:
                for side in (-1, 1):
                    b0, b1 = sx(side * 7), sx(side * 19)
                    self.canvas.create_arc(
                        min(b0, b1), cy - 24, max(b0, b1), cy - 17,
                        start=20, extent=140, style=tk.ARC, width=2, outline=b["outline"]
                    )
            else:
                for side in (-1, 1):
                    self.canvas.create_line(
                        sx(side * 20), cy - 18, sx(side * 8), cy - 22,
                        width=2, fill=b["outline"], capstyle=tk.ROUND
                    )
                self.canvas.create_oval(sx(-19), cy - 4, sx(-14), cy + 2, fill="#60a5fa", outline="")

            nr = max(2.0, 5.0 * cos_a)
            self.canvas.create_oval(cx - nr, cy - 2, cx + nr, cy + 5, fill="#1e1b4b", outline="")
            if cos_a > 0.45:
                self.canvas.create_oval(cx - 3, cy - 1, cx, cy + 1, fill="#ffffff", outline="")

            if sleepy:
                yawn_r = 4 + ((self.anim_frame // 2) % 3)
                self.canvas.create_oval(cx - yawn_r, cy + 6, cx + yawn_r, cy + 6 + yawn_r * 1.4, fill="#fb7185", outline=b["outline"])
            elif h >= 0.38:
                w_mouth = 8.0 * cos_a
                self.canvas.create_arc(cx - w_mouth, cy + 3, cx, cy + 11, start=180, extent=180, style=tk.ARC, width=2, outline=b["outline"])
                self.canvas.create_arc(cx, cy + 3, cx + w_mouth, cy + 11, start=180, extent=180, style=tk.ARC, width=2, outline=b["outline"])
                if h >= 0.68 or (self.anim_frame // 2) % 2 == 1:
                    tongue_len = 14 + int(h * 4)
                    tr = max(2.0, 4.0 * cos_a)
                    self.canvas.create_oval(cx - tr, cy + 8, cx + tr, cy + tongue_len, fill="#fb7185", outline="#e11d48", width=1)
            else:
                quiver = (self.anim_frame % 2) * 1
                w_mouth = 8.0 * cos_a
                self.canvas.create_arc(
                    cx - w_mouth, cy + 7 + quiver, cx + w_mouth, cy + 16 + quiver,
                    start=20, extent=140, style=tk.ARC, width=2, outline=b["outline"]
                )

            if sleepy:
                self.draw_sleeping_cap(self.canvas, cx, cy, cos_a)
        else:
            patch_rx = 12.0 * abs(cos_a)
            self.canvas.create_oval(cx - patch_rx, cy - 22, cx + patch_rx, cy + 12, fill=b["patch"], outline="")

        if cos_a < 0:
            tx0, tx1 = sx(18), sx(18 + raw_tail_dx)
            self.canvas.create_line(
                tx0, cy + 56, tx1, cy + 56 + tail_dy,
                width=8, capstyle=tk.ROUND, fill=b["body"]
            )

        self.canvas.create_line(
            sx(-16), cy + 36, sx(-32), cy + 34 + paw_l,
            width=8, capstyle=tk.ROUND, fill=b["head"]
        )
        self.canvas.create_line(
            sx(16), cy + 36, sx(32), cy + 34 + paw_r,
            width=8, capstyle=tk.ROUND, fill=b["head"]
        )

        self.draw_water_bowl(252, 162, splash=False)

    # -------------------- Render 3: Puppy Bending Down to Sip Bowl --------------------
    def render_sipping_puppy(self, b):
        self.set_banner_if_changed("sipping", "*Slurp, slurp!* Refreshing! 💧✨", "#38bdf8", "#38bdf8")
        self.canvas.delete("all")

        sip_bob = ((self.anim_frame // 2) % 2) * 5
        cx = 186
        cy = 104 + sip_bob

        wag = math.sin(self.anim_frame * 2.0) * 14
        self.canvas.create_line(cx - 26, cy + 34, cx - 44, cy + 6 + wag, width=8, capstyle=tk.ROUND, fill=b["body"])
        self.canvas.create_oval(cx - 48, cy + 2 + wag, cx - 40, cy + 10 + wag, fill=b["muzzle"], outline="")

        self.canvas.create_oval(cx - 30, cy + 18, cx + 22, cy + 62, fill=b["body"], outline=b["outline"], width=2)
        self.canvas.create_oval(cx - 24, cy + 48, cx - 8, cy + 64, fill=b["body"], outline=b["outline"], width=2)
        self.canvas.create_line(cx + 8, cy + 44, cx + 24, cy + 62, width=8, capstyle=tk.ROUND, fill=b["head"])

        hx = 224
        hy = 128 + sip_bob
        self.canvas.create_oval(hx - 24, hy - 22, hx + 24, hy + 20, fill=b["head"], outline=b["outline"], width=2)
        self.canvas.create_oval(hx - 16, hy - 14, hx + 4, hy + 20, fill=b["ear"], outline=b["outline"], width=2)
        self.canvas.create_arc(hx + 2, hy - 10, hx + 14, hy - 2, start=10, extent=160, style=tk.ARC, width=2, outline=b["outline"])
        if (self.anim_frame // 2) % 2 == 0:
            self.canvas.create_oval(hx + 12, hy + 12, hx + 22, hy + 30, fill="#fb7185", outline="#e11d48", width=1)

        s_off = (self.anim_frame % 4) * 5
        self.canvas.create_text(235, 134 - s_off, text="💦", font=("Segoe UI", 13))
        self.canvas.create_text(274, 138 - s_off, text="💧", font=("Segoe UI", 12))
        self.canvas.create_text(205, 86 - s_off, text="♥", font=("Segoe UI", 14, "bold"), fill="#fb7185")

        self.draw_water_bowl(252, 162, splash=True)

    def draw_water_bowl(self, bowl_x, bowl_y, splash=False):
        self.canvas.create_polygon(
            bowl_x - 20, bowl_y, bowl_x + 20, bowl_y,
            bowl_x + 25, bowl_y + 15, bowl_x - 25, bowl_y + 15,
            fill="#38bdf8", outline="#0284c7", width=2
        )
        self.canvas.create_oval(bowl_x - 19, bowl_y - 3, bowl_x + 19, bowl_y + 3, fill="#bae6fd", outline="#0284c7")
        if splash:
            self.canvas.create_oval(bowl_x - 12, bowl_y - 6, bowl_x + 12, bowl_y + 1, outline="#ffffff", width=1)
        self.canvas.create_text(bowl_x, bowl_y + 8, text="♥", font=("Segoe UI", 8, "bold"), fill="#ffffff")


if __name__ == "__main__":
    root = tk.Tk()
    app = AdvancedWaterHUD(root)
    root.mainloop()