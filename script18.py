"""
Pseudo-3D Araba Oyunu (Python / Tkinter - pygame gerekmez)

Yenilikler:
- Sahte-3D perspektif yol: yol ufka dogru daralir, arabalar uzaktan kucuk
  cikip yaklastikca buyur (klasik "OutRun" tarzi pseudo-3D efekti)
- Serit degistirme artik easing (ease-out) ile yumusatildi ve arabanin
  donuse hafifce yatmasi (lean) efekti eklendi
- Ufukta gunes ve daglar, akan serit cizgileri ve kenar rumble seritleri

Kontroller:
- Sol/Sag ok ya da A/D  -> serit degistir
- W (basili tut)        -> Nitro (hizlanma + alev efekti)
- S (basili tut)         -> Fren / yavaslama
- ESC                    -> Duraklat / devam
- SPACE / tiklama        -> baslat / yeniden basla

Calistirmak icin (ekstra kurulum gerekmez):
    python araba_oyunu_v3.py
"""

import tkinter as tk
import random
import json
import os

# ------------------------------------------------------------------ #
# Genel ayarlar
# ------------------------------------------------------------------ #
WIDTH, HEIGHT = 480, 640
HORIZON_Y = 150
ROAD_WIDTH_BOTTOM = 380
ROAD_WIDTH_TOP = 40
LANES = 3
CAR_BASE_W, CAR_BASE_H = 46, 84
SCALE_MIN = 0.18
PERSPECTIVE_POWER = 2.3
FPS_MS = 16
TOTAL_DEPTH_DISTANCE = 480.0      # dt = speed / bu deger; buyukse yavas yaklasir

BASE_SPEED = 4.0
NITRO_MULTIPLIER = 2.0
BRAKE_DECEL = 0.5
NITRO_MAX = 100
NITRO_DRAIN_PER_TICK = 1.4
NITRO_REGEN_PER_TICK = 0.35

LANE_CHANGE_FRAMES = 14            # kac karede tamamlanacagi (~230ms @60fps)

HIGH_SCORE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "araba_highscore.json")

# ---- Renkler ----
COLOR_SKY_TOP = "#1b1035"
COLOR_SKY_BOTTOM = "#4a2f6b"
COLOR_SUN = "#ffb347"
COLOR_MOUNTAIN = "#2c1b4a"
COLOR_GRASS_A = "#1e4d2b"
COLOR_GRASS_B = "#183f22"
COLOR_ROAD = "#333333"
COLOR_ROAD_LINE = "#f1c40f"
COLOR_RUMBLE_RED = "#c0392b"
COLOR_RUMBLE_WHITE = "#f5f5f5"
COLOR_PLAYER = "#00d4ff"
COLOR_PLAYER_DARK = "#0090a8"
COLOR_WHITE = "#f5f5f5"
COLOR_RED = "#ff5555"
COLOR_YELLOW = "#ffcc00"
COLOR_WINDOW = "#eaf6ff"
COLOR_WHEEL = "#111111"
COLOR_HEADLIGHT = "#fff6c8"
COLOR_TAILLIGHT = "#ff3b3b"

OBSTACLE_COLORS = [
    ("#e63946", "#a12631"),
    ("#457b9d", "#2f5771"),
    ("#2a9d8f", "#1c6d63"),
    ("#f4a261", "#c97c3d"),
    ("#9d4edd", "#6f2ca3"),
]

STATE_MENU = "menu"
STATE_PLAYING = "playing"
STATE_PAUSED = "paused"
STATE_GAME_OVER = "game_over"


# ------------------------------------------------------------------ #
# Perspektif yardimcilari
# ------------------------------------------------------------------ #
def ease(t):
    t = max(0.0, min(1.0, t))
    return t ** PERSPECTIVE_POWER


def road_width_at(t):
    e = ease(t)
    return ROAD_WIDTH_TOP + (ROAD_WIDTH_BOTTOM - ROAD_WIDTH_TOP) * e


def y_at(t):
    e = ease(t)
    return HORIZON_Y + (HEIGHT - HORIZON_Y) * e


def scale_at(t):
    e = ease(t)
    return SCALE_MIN + (1.0 - SCALE_MIN) * e


def lane_boundary_x(i, t):
    """i = 0..LANES sinir indeksi (0=sol kenar, LANES=sag kenar)."""
    w = road_width_at(t)
    left = WIDTH / 2 - w / 2
    return left + i * (w / LANES)


def lane_center_x(lane, t):
    left = lane_boundary_x(lane, t)
    right = lane_boundary_x(lane + 1, t)
    return (left + right) / 2


def load_high_score():
    try:
        with open(HIGH_SCORE_FILE, "r") as f:
            return json.load(f).get("high_score", 0)
    except Exception:
        return 0


def save_high_score(value):
    try:
        with open(HIGH_SCORE_FILE, "w") as f:
            json.dump({"high_score": value}, f)
    except Exception:
        pass


# ------------------------------------------------------------------ #
# Arabalari her karede olcekli olarak yeniden cizen yardimci fonksiyon
# ------------------------------------------------------------------ #
def draw_car(canvas, x, y, scale, body_color, dark_color, lean=0.0):
    """Verilen konum/olcek/renklerle bir arabanin sekillerini olusturur
    ve olusturulan canvas item id'lerinin listesini dondurur."""
    w, h = CAR_BASE_W * scale, CAR_BASE_H * scale
    lean_off = lean * h * 0.5
    ids = []

    # golge
    ids.append(canvas.create_oval(
        x - w / 2 + 2, y + h / 2 - h * 0.14, x + w / 2 - 2, y + h / 2 + h * 0.07,
        fill="#000000", outline="", stipple="gray50"
    ))

    # tekerlekler
    wheel_w = max(2, w * 0.09)
    ids.append(canvas.create_rectangle(x - w / 2 - wheel_w, y + h * 0.10, x - w / 2 + 1, y + h * 0.34, fill=COLOR_WHEEL, outline=""))
    ids.append(canvas.create_rectangle(x + w / 2 - 1, y + h * 0.10, x + w / 2 + wheel_w, y + h * 0.34, fill=COLOR_WHEEL, outline=""))

    # govde (alt koyu katman + ust ana renk, lean ile ust kenar kayar -> donus hissi)
    ids.append(canvas.create_polygon(
        x - w / 2, y + h / 2,
        x + w / 2, y + h / 2,
        x + w / 2 - w * 0.08 + lean_off, y - h / 2 + h * 0.07,
        x - w / 2 + w * 0.08 + lean_off, y - h / 2 + h * 0.07,
        fill=dark_color, outline=""
    ))
    ids.append(canvas.create_polygon(
        x - w / 2 + w * 0.04, y + h / 2 - h * 0.05,
        x + w / 2 - w * 0.04, y + h / 2 - h * 0.05,
        x + w / 2 - w * 0.12 + lean_off, y - h / 2 + h * 0.05,
        x - w / 2 + w * 0.12 + lean_off, y - h / 2 + h * 0.05,
        fill=body_color, outline=""
    ))

    # cam (on ve arka)
    ids.append(canvas.create_polygon(
        x - w / 2 + w * 0.16 + lean_off, y - h / 2 + h * 0.12,
        x + w / 2 - w * 0.16 + lean_off, y - h / 2 + h * 0.12,
        x + w / 2 - w * 0.22 + lean_off * 0.6, y - h / 2 + h * 0.31,
        x - w / 2 + w * 0.22 + lean_off * 0.6, y - h / 2 + h * 0.31,
        fill=COLOR_WINDOW, outline=""
    ))

    # farlar / stoplar
    ids.append(canvas.create_oval(x - w / 2 + w * 0.05, y - h / 2 + h * 0.02, x - w / 2 + w * 0.20, y - h / 2 + h * 0.10, fill=COLOR_HEADLIGHT, outline=""))
    ids.append(canvas.create_oval(x + w / 2 - w * 0.20, y - h / 2 + h * 0.02, x + w / 2 - w * 0.05, y - h / 2 + h * 0.10, fill=COLOR_HEADLIGHT, outline=""))
    ids.append(canvas.create_oval(x - w / 2 + w * 0.05, y + h / 2 - h * 0.10, x - w / 2 + w * 0.18, y + h / 2 - h * 0.02, fill=COLOR_TAILLIGHT, outline=""))
    ids.append(canvas.create_oval(x + w / 2 - w * 0.18, y + h / 2 - h * 0.10, x + w / 2 - w * 0.05, y + h / 2 - h * 0.02, fill=COLOR_TAILLIGHT, outline=""))

    return ids


def rects_overlap(a, b):
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    return ax1 < bx2 and ax2 > bx1 and ay1 < by2 and ay2 > by1


def ease_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


# ------------------------------------------------------------------ #
# Yol uzerindeki obstacle (rakip) araba
# ------------------------------------------------------------------ #
class Obstacle:
    def __init__(self, canvas, lane, body_color, dark_color):
        self.canvas = canvas
        self.lane = lane
        self.body_color = body_color
        self.dark_color = dark_color
        self.t = 0.0
        self.item_ids = []

    def screen_pos(self):
        x = lane_center_x(self.lane, self.t)
        y = y_at(self.t)
        scale = scale_at(self.t)
        return x, y, scale

    def redraw(self):
        for item in self.item_ids:
            self.canvas.delete(item)
        x, y, scale = self.screen_pos()
        self.item_ids = draw_car(self.canvas, x, y, scale, self.body_color, self.dark_color)

    def bbox(self):
        x, y, scale = self.screen_pos()
        w, h = CAR_BASE_W * scale * 0.8, CAR_BASE_H * scale * 0.85
        return (x - w / 2, y - h / 2, x + w / 2, y + h / 2)

    def delete(self):
        for item in self.item_ids:
            self.canvas.delete(item)
        self.item_ids = []


# ------------------------------------------------------------------ #
# Nitro alev efekti
# ------------------------------------------------------------------ #
class NitroFlame:
    def __init__(self, canvas):
        self.canvas = canvas
        self.ids = [
            canvas.create_oval(0, 0, 0, 0, fill=COLOR_YELLOW, outline=""),
            canvas.create_oval(0, 0, 0, 0, fill="#ff8c00", outline=""),
            canvas.create_oval(0, 0, 0, 0, fill=COLOR_RED, outline=""),
        ]
        self.set_visible(False)

    def set_visible(self, visible):
        state = "normal" if visible else "hidden"
        for item in self.ids:
            self.canvas.itemconfigure(item, state=state)

    def update(self, car_x, car_y, car_height, active):
        self.set_visible(active)
        if not active:
            return
        base_y = car_y + car_height / 2
        for i, item in enumerate(self.ids):
            jitter = random.uniform(-4, 4)
            length = random.uniform(14, 26) + i * 4
            width = random.uniform(8, 14) - i * 2
            self.canvas.coords(
                item,
                car_x - width / 2 + jitter, base_y,
                car_x + width / 2 + jitter, base_y + length
            )
        for item in reversed(self.ids):
            self.canvas.tag_lower(item)


# ------------------------------------------------------------------ #
# Ana oyun
# ------------------------------------------------------------------ #
class Game:
    def __init__(self, root):
        self.root = root
        self.root.title("Pseudo-3D Araba Oyunu")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg=COLOR_SKY_TOP, highlightthickness=0)
        self.canvas.pack()

        self.high_score = load_high_score()
        self.pressed_keys = set()

        self.state = STATE_MENU
        self.obstacles = []
        self.flame = None
        self.player_items = []
        self.menu_items = []
        self.hud_items = []
        self.pause_items = []
        self.gameover_items = []
        self.marking_defs = []   # (kind, slot_index, lane_boundary_index veya None)
        self.marking_ids = {}

        self.root.bind("<KeyPress>", self.on_key_press)
        self.root.bind("<KeyRelease>", self.on_key_release)
        self.canvas.bind("<Button-1>", self.on_click)

        self._draw_static_background()
        self._setup_markings()
        self.show_menu()
        self.loop()

    # ------------------------------------------------------------------ #
    # Statik arka plan: gokyuzu, gunes, daglar, cim, yol govdesi
    # ------------------------------------------------------------------ #
    def _draw_static_background(self):
        c = self.canvas

        # gokyuzu (basit iki tonlu gradyan hissi icin birkac bant)
        bands = 8
        for i in range(bands):
            y0 = HORIZON_Y * i / bands
            y1 = HORIZON_Y * (i + 1) / bands
            ratio = i / bands
            color = self._blend(COLOR_SKY_TOP, COLOR_SKY_BOTTOM, ratio)
            c.create_rectangle(0, y0, WIDTH, y1, fill=color, outline="")

        # gunes
        c.create_oval(WIDTH / 2 - 46, HORIZON_Y - 90, WIDTH / 2 + 46, HORIZON_Y + 2, fill=COLOR_SUN, outline="")

        # daglar (basit ucgenler)
        for cx, size in [(70, 90), (170, 60), (330, 75), (410, 50)]:
            c.create_polygon(cx - size, HORIZON_Y, cx + size, HORIZON_Y, cx, HORIZON_Y - size * 0.7,
                              fill=COLOR_MOUNTAIN, outline="")

        # cim (yolun disi, ufuktan asagi tam trapez)
        c.create_polygon(0, HORIZON_Y, WIDTH, HORIZON_Y, WIDTH, HEIGHT, 0, HEIGHT, fill=COLOR_GRASS_A, outline="")
        # cim uzerinde hafif desen icin capraz seritler (ufuktan genisleyen)
        for i in range(10):
            t0, t1 = i / 10, (i + 1) / 10
            if i % 2 == 0:
                continue
            y0, y1 = y_at(t0), y_at(t1)
            c.create_rectangle(0, y0, WIDTH / 2 - road_width_at(t0) / 2, y1, fill=COLOR_GRASS_B, outline="")
            c.create_rectangle(WIDTH / 2 + road_width_at(t0) / 2, y0, WIDTH, y1, fill=COLOR_GRASS_B, outline="")

        # yol govdesi (trapez - ufukta dar, altta genis)
        top_w = ROAD_WIDTH_TOP
        bot_w = ROAD_WIDTH_BOTTOM
        c.create_polygon(
            WIDTH / 2 - top_w / 2, HORIZON_Y,
            WIDTH / 2 + top_w / 2, HORIZON_Y,
            WIDTH / 2 + bot_w / 2, HEIGHT,
            WIDTH / 2 - bot_w / 2, HEIGHT,
            fill=COLOR_ROAD, outline=""
        )

        c.create_line(0, HORIZON_Y, WIDTH, HORIZON_Y, fill=COLOR_SKY_BOTTOM, width=2)

    def _blend(self, c1, c2, ratio):
        c1 = c1.lstrip("#")
        c2 = c2.lstrip("#")
        r1, g1, b1 = int(c1[0:2], 16), int(c1[2:4], 16), int(c1[4:6], 16)
        r2, g2, b2 = int(c2[0:2], 16), int(c2[2:4], 16), int(c2[4:6], 16)
        r = int(r1 + (r2 - r1) * ratio)
        g = int(g1 + (g2 - g1) * ratio)
        b = int(b1 + (b2 - b1) * ratio)
        return f"#{r:02x}{g:02x}{b:02x}"

    # ------------------------------------------------------------------ #
    # Akan serit cizgileri + kenar rumble seritleri
    # ------------------------------------------------------------------ #
    def _setup_markings(self):
        # her serit sinirinda birkac "dash" parcasi (t degeri farkli baslangicta)
        DASH_COUNT = 6
        for boundary in range(1, LANES):
            for slot in range(DASH_COUNT):
                t0 = slot / DASH_COUNT
                self.marking_defs.append(("lane", boundary, t0))

        # kenar rumble stripleri (sol=0, sag=LANES sinirlari)
        EDGE_COUNT = 10
        for side in (0, LANES):
            for slot in range(EDGE_COUNT):
                t0 = slot / EDGE_COUNT
                self.marking_defs.append(("edge", side, t0))

        for idx, _ in enumerate(self.marking_defs):
            self.marking_ids[idx] = None

    def _update_markings(self, dt):
        for idx, (kind, ref, t0) in enumerate(self.marking_defs):
            t = (t0 + self._marking_clock) % 1.0
            y = y_at(t)
            scale = scale_at(t)

            old = self.marking_ids.get(idx)
            if old is not None:
                self.canvas.delete(old)
                self.marking_ids[idx] = None

            if t < 0.02:
                continue  # ufukta tam noktada gorunmesin

            if kind == "lane":
                x = lane_boundary_x(ref, t)
                dash_h = 16 * scale
                dash_w = max(1.5, 3 * scale)
                item = self.canvas.create_rectangle(
                    x - dash_w / 2, y - dash_h / 2, x + dash_w / 2, y + dash_h / 2,
                    fill=COLOR_ROAD_LINE, outline=""
                )
            else:
                x = lane_boundary_x(ref, t)
                seg_h = 20 * scale
                seg_w = max(2, 6 * scale)
                color = COLOR_RUMBLE_RED if int(t0 * 10) % 2 == 0 else COLOR_RUMBLE_WHITE
                offset = -seg_w if ref == 0 else 0
                item = self.canvas.create_rectangle(
                    x + offset, y - seg_h / 2, x + offset + seg_w, y + seg_h / 2,
                    fill=color, outline=""
                )
            self.marking_ids[idx] = item

    # ------------------------------------------------------------------ #
    # MENU
    # ------------------------------------------------------------------ #
    def show_menu(self):
        self.state = STATE_MENU
        self._clear_items(self.menu_items)
        c = self.canvas
        items = []

        items.append(c.create_rectangle(0, 0, WIDTH, HEIGHT, fill="#000000", stipple="gray25", outline=""))
        items.append(c.create_text(WIDTH / 2, HEIGHT / 2 - 210, text="🚗 PSEUDO-3D ARABA OYUNU",
                                    fill=COLOR_WHITE, font=("Arial", 22, "bold")))
        items.append(c.create_text(WIDTH / 2, HEIGHT / 2 - 170, text=f"En Yüksek Skor: {self.high_score}",
                                    fill=COLOR_YELLOW, font=("Arial", 14, "bold")))

        btn = c.create_rectangle(WIDTH / 2 - 90, HEIGHT / 2 - 120, WIDTH / 2 + 90, HEIGHT / 2 - 70,
                                  fill=COLOR_PLAYER, outline="")
        btn_text = c.create_text(WIDTH / 2, HEIGHT / 2 - 95, text="BAŞLAT",
                                  fill="#02222b", font=("Arial", 18, "bold"))
        items.extend([btn, btn_text])

        instructions = [
            "← → veya A / D : Şerit değiştir",
            "W (basılı tut) : Nitro (hızlanma)",
            "S (basılı tut) : Fren / yavaşla",
            "ESC : Duraklat / Devam et",
        ]
        y = HEIGHT / 2 - 30
        for line in instructions:
            items.append(c.create_text(WIDTH / 2, y, text=line, fill="#dddddd", font=("Arial", 12)))
            y += 24

        items.append(c.create_text(WIDTH / 2, y + 20, text="Başlamak için tıkla veya SPACE'e bas",
                                    fill="#999999", font=("Arial", 11, "italic")))
        self.menu_items = items

    def on_click(self, event):
        if self.state in (STATE_MENU, STATE_GAME_OVER):
            self.start_game()

    # ------------------------------------------------------------------ #
    # Oyun kontrolu
    # ------------------------------------------------------------------ #
    def start_game(self):
        self._clear_items(self.menu_items)
        self._clear_items(self.gameover_items)
        self._clear_items(self.pause_items)

        for obs in self.obstacles:
            obs.delete()
        self.obstacles = []

        self.player_lane = 1
        self.player_x = lane_center_x(1, 1.0)
        self.player_target_x = self.player_x
        self.player_tween_from = self.player_x
        self.player_tween_frame = LANE_CHANGE_FRAMES
        self.player_lean = 0.0
        self._clear_items(self.player_items)

        if self.flame is None:
            self.flame = NitroFlame(self.canvas)

        self.score = 0
        self.speed = BASE_SPEED
        self.nitro = NITRO_MAX
        self.spawn_timer = 0
        self.spawn_interval = 55
        self._marking_clock = 0.0
        self.state = STATE_PLAYING

        self._build_hud()

    def _build_hud(self):
        self._clear_items(self.hud_items)
        c = self.canvas
        items = []
        items.append(c.create_text(14, 20, anchor="w", text="Skor: 0",
                                    fill=COLOR_WHITE, font=("Arial", 16, "bold")))
        items.append(c.create_text(14, 44, anchor="w", text="Nitro",
                                    fill=COLOR_YELLOW, font=("Arial", 11, "bold")))
        bar_bg = c.create_rectangle(14, 56, 114, 68, fill="#222222", outline="#555555")
        bar_fill = c.create_rectangle(14, 56, 114, 68, fill=COLOR_YELLOW, outline="")
        items.extend([bar_bg, bar_fill])
        self.hud_score_id = items[0]
        self.hud_nitro_bar_id = bar_fill
        self.hud_items = items

    # ------------------------------------------------------------------ #
    # Input
    # ------------------------------------------------------------------ #
    def on_key_press(self, event):
        key = event.keysym
        self.pressed_keys.add(key.lower())

        if self.state in (STATE_MENU, STATE_GAME_OVER):
            if key == "space":
                self.start_game()
            return

        if key == "Escape":
            self.toggle_pause()
            return

        if self.state != STATE_PLAYING:
            return

        if key in ("Left", "a", "A"):
            self.move_left()
        elif key in ("Right", "d", "D"):
            self.move_right()

    def on_key_release(self, event):
        self.pressed_keys.discard(event.keysym.lower())

    def toggle_pause(self):
        if self.state == STATE_PLAYING:
            self.state = STATE_PAUSED
            self._show_pause_overlay()
        elif self.state == STATE_PAUSED:
            self._clear_items(self.pause_items)
            self.state = STATE_PLAYING

    def _show_pause_overlay(self):
        c = self.canvas
        items = []
        items.append(c.create_rectangle(0, 0, WIDTH, HEIGHT, fill="#000000", stipple="gray50", outline=""))
        items.append(c.create_text(WIDTH / 2, HEIGHT / 2 - 20, text="DURAKLATILDI",
                                    fill=COLOR_WHITE, font=("Arial", 26, "bold")))
        items.append(c.create_text(WIDTH / 2, HEIGHT / 2 + 20, text="Devam etmek için ESC'e bas",
                                    fill="#cccccc", font=("Arial", 13)))
        self.pause_items = items

    def move_left(self):
        if self.player_lane > 0:
            self.player_lane -= 1
            self._begin_lane_tween()

    def move_right(self):
        if self.player_lane < LANES - 1:
            self.player_lane += 1
            self._begin_lane_tween()

    def _begin_lane_tween(self):
        self.player_tween_from = self.player_x
        self.player_target_x = lane_center_x(self.player_lane, 1.0)
        self.player_tween_frame = 0

    # ------------------------------------------------------------------ #
    # Update
    # ------------------------------------------------------------------ #
    def spawn_obstacle(self):
        lane = random.randint(0, LANES - 1)
        body, dark = random.choice(OBSTACLE_COLORS)
        self.obstacles.append(Obstacle(self.canvas, lane, body, dark))

    def update(self):
        if self.state != STATE_PLAYING:
            return

        nitro_held = "w" in self.pressed_keys and self.nitro > 0
        brake_held = "s" in self.pressed_keys

        if nitro_held:
            self.speed = BASE_SPEED * NITRO_MULTIPLIER
            self.nitro = max(0, self.nitro - NITRO_DRAIN_PER_TICK)
        elif brake_held:
            self.speed = max(0.0, self.speed - BRAKE_DECEL)
            self.nitro = min(NITRO_MAX, self.nitro + NITRO_REGEN_PER_TICK * 0.4)
        else:
            target_speed = BASE_SPEED + (self.score // 300) * 0.7
            self.speed += (target_speed - self.speed) * 0.08
            self.nitro = min(NITRO_MAX, self.nitro + NITRO_REGEN_PER_TICK)

        dt = self.speed / TOTAL_DEPTH_DISTANCE
        self._marking_clock = (self._marking_clock + dt) % 1.0
        self._update_markings(dt)

        # --- oyuncu serit gecisi: sabit sureli, ease-out tween + lean ---
        if self.player_tween_frame < LANE_CHANGE_FRAMES:
            self.player_tween_frame += 1
            progress = ease_out_cubic(self.player_tween_frame / LANE_CHANGE_FRAMES)
            new_x = self.player_tween_from + (self.player_target_x - self.player_tween_from) * progress
            velocity = new_x - self.player_x
            self.player_x = new_x
            remaining = 1 - (self.player_tween_frame / LANE_CHANGE_FRAMES)
            self.player_lean = max(-0.35, min(0.35, velocity * 0.9)) * remaining
        else:
            self.player_lean *= 0.8

        player_y = HEIGHT - 92
        self._redraw_player(self.player_x, player_y, 1.0, self.player_lean)
        self.flame.update(self.player_x, player_y, CAR_BASE_H, nitro_held)

        # --- rakip araclar ---
        for obs in self.obstacles:
            obs.t += dt
            obs.redraw()

        still_alive = []
        for obs in self.obstacles:
            if obs.t < 1.15:
                still_alive.append(obs)
            else:
                obs.delete()
        self.obstacles = still_alive

        if self.speed > 0.05:
            self.spawn_timer += 1
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0
            self.spawn_obstacle()

        self.score += max(1, int(self.speed))
        self.spawn_interval = max(30, 55 - (self.score // 250) * 3)

        self.canvas.itemconfig(self.hud_score_id, text=f"Skor: {self.score // 10}")
        bar_width = 100 * (self.nitro / NITRO_MAX)
        self.canvas.coords(self.hud_nitro_bar_id, 14, 56, 14 + bar_width, 68)
        nitro_color = COLOR_YELLOW if self.nitro > 20 else "#666666"
        self.canvas.itemconfig(self.hud_nitro_bar_id, fill=nitro_color)

        player_box = (self.player_x - CAR_BASE_W * 0.35, player_y - CAR_BASE_H * 0.4,
                      self.player_x + CAR_BASE_W * 0.35, player_y + CAR_BASE_H * 0.4)
        for obs in self.obstacles:
            if 0.75 < obs.t < 1.1 and rects_overlap(player_box, obs.bbox()):
                self.trigger_game_over()
                break

        # HUD ve efektlerin arabalarin onunde kalmasi icin en ustte tut
        for item in self.hud_items:
            self.canvas.tag_raise(item)

    def _redraw_player(self, x, y, scale, lean):
        for item in self.player_items:
            self.canvas.delete(item)
        self.player_items = draw_car(self.canvas, x, y, scale, COLOR_PLAYER, COLOR_PLAYER_DARK, lean=lean)

    def trigger_game_over(self):
        self.state = STATE_GAME_OVER
        self.flame.set_visible(False)
        final_score = self.score // 10
        if final_score > self.high_score:
            self.high_score = final_score
            save_high_score(self.high_score)

        c = self.canvas
        items = []
        items.append(c.create_rectangle(0, 0, WIDTH, HEIGHT, fill="#000000", stipple="gray50", outline=""))
        items.append(c.create_text(WIDTH / 2, HEIGHT / 2 - 60, text="ÇARPIŞMA!",
                                    fill=COLOR_RED, font=("Arial", 32, "bold")))
        items.append(c.create_text(WIDTH / 2, HEIGHT / 2 - 10, text=f"Skorun: {final_score}",
                                    fill=COLOR_WHITE, font=("Arial", 18, "bold")))
        items.append(c.create_text(WIDTH / 2, HEIGHT / 2 + 20, text=f"En Yüksek Skor: {self.high_score}",
                                    fill=COLOR_YELLOW, font=("Arial", 13, "bold")))
        items.append(c.create_text(WIDTH / 2, HEIGHT / 2 + 60, text="Tekrar oynamak için SPACE'e bas ya da tıkla",
                                    fill="#cccccc", font=("Arial", 12)))
        self.gameover_items = items

    # ------------------------------------------------------------------ #
    # Yardimcilar
    # ------------------------------------------------------------------ #
    def _clear_items(self, items):
        for item in items:
            self.canvas.delete(item)
        items.clear()

    # ------------------------------------------------------------------ #
    # Ana dongu
    # ------------------------------------------------------------------ #
    def loop(self):
        self.update()
        self.root.after(FPS_MS, self.loop)


if __name__ == "__main__":
    root = tk.Tk()
    Game(root)
    root.mainloop()