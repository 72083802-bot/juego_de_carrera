import pygame
import math
import random
import sys

# --- INICIALIZACIÓN ---
pygame.init()
WIDTH, HEIGHT = 1280, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Turbo Jungle Kart - Campeonato 15 Niveles")
clock = pygame.time.Clock()

# --- FUENTES ---
font_xs = pygame.font.SysFont("impact", 16)
font_sm = pygame.font.SysFont("impact", 20)
font_md = pygame.font.SysFont("impact", 32)
font_lg = pygame.font.SysFont("impact", 48)
font_xl = pygame.font.SysFont("impact", 78)

def draw_text(surf, text, font, color, x, y, align="left", shadow=True):
    img = font.render(text, True, color)
    rect = img.get_rect()
    if align == "center":
        rect.center = (x, y)
    elif align == "right":
        rect.topright = (x, y)
    else:
        rect.topleft = (x, y)
    if shadow:
        sh = font.render(text, True, (0, 0, 0))
        surf.blit(sh, (rect.x + 3, rect.y + 3))
    surf.blit(img, rect)

# --- 15 NIVELES Y 5 BIOMAS ---
TOTAL_LEVELS = 15
TOTAL_LAPS = 3

BIOMES = [
    {
        "title": "JUNGLA DORADA",
        "sky": (155, 224, 220),
        "mtn1": (166, 139, 91), "mtn2": (140, 114, 70),
        "grass1": (120, 189, 56), "grass2": (110, 178, 50),
        "road1": (232, 172, 60), "road2": (221, 160, 50),
        "border1": (196, 82, 24), "border2": (181, 72, 18),
        "tree1": (59, 140, 42), "tree2": (78, 166, 56),
    },
    {
        "title": "CAÑÓN ATARDECER",
        "sky": (245, 166, 95),
        "mtn1": (184, 93, 56), "mtn2": (143, 66, 36),
        "grass1": (196, 154, 69), "grass2": (181, 140, 59),
        "road1": (156, 102, 68), "road2": (140, 88, 56),
        "border1": (230, 57, 70), "border2": (244, 162, 97),
        "tree1": (88, 129, 87), "tree2": (107, 148, 106),
    },
    {
        "title": "CUMBRE NEVADA",
        "sky": (108, 155, 207),
        "mtn1": (216, 226, 220), "mtn2": (168, 184, 200),
        "grass1": (238, 246, 252), "grass2": (220, 235, 247),
        "road1": (142, 202, 230), "road2": (122, 184, 214),
        "border1": (230, 57, 70), "border2": (255, 255, 255),
        "tree1": (255, 255, 255), "tree2": (217, 236, 255),
    },
    {
        "title": "VOLCÁN DE LAVA",
        "sky": (130, 35, 35),
        "mtn1": (74, 28, 28), "mtn2": (46, 15, 15),
        "grass1": (89, 24, 24), "grass2": (71, 18, 18),
        "road1": (61, 52, 56), "road2": (46, 39, 42),
        "border1": (255, 123, 0), "border2": (255, 208, 0),
        "tree1": (214, 40, 40), "tree2": (247, 127, 0),
    },
    {
        "title": "CIUDAD NEÓN",
        "sky": (32, 14, 64),
        "mtn1": (60, 24, 116), "mtn2": (36, 11, 76),
        "grass1": (28, 20, 51), "grass2": (21, 14, 41),
        "road1": (42, 36, 56), "road2": (33, 28, 45),
        "border1": (255, 0, 127), "border2": (0, 245, 212),
        "tree1": (155, 93, 229), "tree2": (0, 187, 249),
    },
]

LEVELS = []
for i in range(TOTAL_LEVELS):
    b = BIOMES[i % len(BIOMES)]
    lvl = dict(b)
    lvl["num"] = i + 1
    lvl["full_name"] = f"NIVEL {i + 1}/{TOTAL_LEVELS}: {b['title']}"
    lvl["curve_factor"] = 1.0 + i * 0.045
    lvl["hill_factor"] = 1.0 + i * 0.05
    lvl["enemy_bonus"] = i * 24
    LEVELS.append(lvl)

# --- PODERES DE CADA PREMIO ---
POWER_TYPES = [
    {"id": "BOMBA",    "tag": "B", "color": (255, 59, 59),  "desc": "BOMBA TELEDERIGIDA"},
    {"id": "TURBO",    "tag": "T", "color": (0, 229, 255),  "desc": "TURBO SÓNICO"},
    {"id": "RAYO",     "tag": "R", "color": (255, 230, 0),  "desc": "RAYO ELÉCTRICO"},
    {"id": "ESCUDO",   "tag": "E", "color": (41, 230, 72),  "desc": "ESCUDO PROTECTOR"},
    {"id": "CONGELAR", "tag": "C", "color": (200, 85, 255), "desc": "CONGELAR RIVALES"},
]

# Puntos fijos de la pista donde aparecen los premios estáticos (segmento, carril, índice de poder)
FIXED_ITEM_SPOTS = [
    (22, -0.52, 1), (22, 0.0, 0), (22, 0.52, 3),
    (60, -0.45, 2), (60, 0.45, 4),
    (102, -0.52, 1), (102, 0.0, 3), (102, 0.52, 0),
    (150, -0.45, 4), (150, 0.45, 2),
    (195, -0.52, 0), (195, 0.0, 1), (195, 0.52, 2),
    (245, -0.45, 3), (245, 0.45, 4),
    (295, -0.52, 1), (295, 0.0, 2), (295, 0.52, 0),
    (345, -0.45, 4), (345, 0.45, 3),
    (395, -0.52, 2), (395, 0.0, 1), (395, 0.52, 0),
]

SEG_LEN = 100
TRACK_SEGS = 450
TOTAL_Z = TRACK_SEGS * SEG_LEN

class GameState:
    def __init__(self):
        self.current_level = 0
        self.segments = []
        self.mini_pts = []
        self.orbs = []
        self.player = {}
        self.enemies = []
        self.bombs = []
        self.countdown = 3.2
        self.finished = False
        self.toast_text = ""
        self.toast_color = (255, 230, 0)
        self.toast_timer = 0.0
        self.world_scroll = 0.0
        self.elapsed = 0.0
        self.start_level(0)

    def start_level(self, lvl_idx):
        self.current_level = max(0, min(TOTAL_LEVELS - 1, lvl_idx))
        cfg = LEVELS[self.current_level]
        dir1 = 1 if self.current_level % 2 == 0 else -1
        dir2 = -1 if self.current_level % 3 == 0 else 1

        self.segments = []
        for i in range(TRACK_SEGS):
            curve = 0.0
            hill = 0.0
            if 25 <= i < 85:
                curve = 1.25 * dir1 * cfg["curve_factor"]
            elif 105 <= i < 165:
                curve = -1.35 * dir1 * cfg["curve_factor"]
            elif 180 <= i < 235:
                hill = math.sin((i - 180) / 8.5) * 14 * cfg["hill_factor"]
            elif 250 <= i < 310:
                curve = 1.4 * dir2 * cfg["curve_factor"]
            elif 335 <= i < 405:
                curve = -1.2 * dir2 * cfg["curve_factor"]

            self.segments.append({
                "index": i,
                "curve": curve,
                "hill": hill,
                "is_gate": 4 <= i <= 7,
                "tree": ("palm" if i % 10 == 0 else "round") if (i > 12 and i % 5 == 0) else None,
                "road": cfg["road1"] if (i // 2) % 2 == 0 else cfg["road2"],
                "border": cfg["border1"] if (i // 2) % 2 == 0 else cfg["border2"],
                "grass": cfg["grass1"] if (i // 3) % 2 == 0 else cfg["grass2"],
            })

        # Minimapa
        raw_pts = []
        mx, my, ang = 0.0, 0.0, -math.pi / 2
        for seg in self.segments:
            ang += seg["curve"] * 0.0155
            mx += math.cos(ang) * 2.2
            my += math.sin(ang) * 2.2
            raw_pts.append((mx, my))
        min_x = min(p[0] for p in raw_pts)
        max_x = max(p[0] for p in raw_pts)
        min_y = min(p[1] for p in raw_pts)
        max_y = max(p[1] for p in raw_pts)
        self.mini_pts = [
            (
                int(WIDTH - 175 + ((x - min_x) / max(1, max_x - min_x)) * 125),
                int(HEIGHT - 190 + ((y - min_y) / max(1, max_y - min_y)) * 115),
            )
            for x, y in raw_pts
        ]

        # Premios estáticos en puntos determinados de la pista
        self.orbs = []
        for seg_idx, lane, p_idx in FIXED_ITEM_SPOTS:
            power = POWER_TYPES[(p_idx + self.current_level) % len(POWER_TYPES)]
            self.orbs.append({
                "seg": seg_idx,
                "z": seg_idx * SEG_LEN,
                "lane": lane,
                "power": power,
                "cooldown": 0.0
            })

        self.player = {
            "name": "Crash",
            "color": (242, 118, 22),
            "z": 150.0,
            "total_z": 150.0,
            "x": 0.0,
            "speed": 0.0,
            "max_speed": 1780.0 + self.current_level * 12,
            "steer": 0.0,
            "drift": 0.0,
            "turbo": 0.0,
            "shield": 0.0,
            "power": None,
            "lap": 1,
            "lap_cd": 0.0,
            "time": 0.0,
        }

        bonus = cfg["enemy_bonus"]
        self.enemies = [
            {"name": "Coco",   "color": (255, 105, 180), "kart": (224, 66, 166), "z": 340.0, "total_z": 340.0, "x": -0.42, "base_speed": 1450.0 + bonus, "stun": 0.0, "freeze": 0.0},
            {"name": "Cortex", "color": (255, 208, 0),   "kart": (217, 38, 38),  "z": 270.0, "total_z": 270.0, "x": 0.42,  "base_speed": 1400.0 + bonus, "stun": 0.0, "freeze": 0.0},
            {"name": "Tiny",   "color": (69, 184, 84),   "kart": (44, 168, 68),  "z": 210.0, "total_z": 210.0, "x": -0.15, "base_speed": 1350.0 + bonus, "stun": 0.0, "freeze": 0.0},
        ]

        self.bombs = []
        self.countdown = 3.2
        self.finished = False
        self.world_scroll = 0.0

    def show_toast(self, text, color=(255, 230, 0)):
        self.toast_text = text
        self.toast_color = color
        self.toast_timer = 2.0

    def activate_power(self):
        p = self.player["power"]
        if not p or self.finished or self.countdown > 0.4:
            return
        self.player["power"] = None
        if p["id"] == "TURBO":
            self.player["turbo"] = 2.8
            self.show_toast("¡TURBO SÓNICO ACTIVADO!", p["color"])
        elif p["id"] == "BOMBA":
            self.bombs.append({"z": self.player["z"] + 90, "x": self.player["x"], "speed": 3000.0, "life": 3.2})
            self.show_toast("¡BOMBA LANZADA!", p["color"])
        elif p["id"] == "RAYO":
            for e in self.enemies:
                e["stun"] = 2.8
            self.show_toast("¡RAYO SOBRE LOS RIVALES!", p["color"])
        elif p["id"] == "ESCUDO":
            self.player["shield"] = 4.5
            self.player["turbo"] = 1.6
            self.show_toast("¡ESCUDO PROTECTOR ACTIVO!", p["color"])
        elif p["id"] == "CONGELAR":
            for e in self.enemies:
                e["freeze"] = 3.0
            self.show_toast("¡RIVALES CONGELADOS!", p["color"])

    def update(self, dt, keys):
        self.elapsed += dt
        if self.toast_timer > 0:
            self.toast_timer -= dt

        if self.countdown > 0:
            self.countdown -= dt

        can_drive = self.countdown <= 0.4 and not self.finished
        p = self.player
        if can_drive:
            p["time"] += dt
        if p["turbo"] > 0:
            p["turbo"] -= dt
        if p["shield"] > 0:
            p["shield"] -= dt
        if p["lap_cd"] > 0:
            p["lap_cd"] -= dt

        base_idx = int(p["z"] // SEG_LEN) % TRACK_SEGS
        cur_seg = self.segments[base_idx]

        top_spd = p["max_speed"] * 1.32 if p["turbo"] > 0 else p["max_speed"]
        if can_drive and (keys[pygame.K_UP] or keys[pygame.K_w]):
            p["speed"] = min(p["speed"] + 1080 * dt, top_spd)
        elif can_drive and (keys[pygame.K_DOWN] or keys[pygame.K_s]):
            p["speed"] = max(p["speed"] - 1700 * dt, -400)
        else:
            p["speed"] = max(0.0, p["speed"] - 750 * dt)

        if p["turbo"] > 0 and can_drive:
            p["speed"] = top_spd

        steer_in = 0
        if can_drive and (keys[pygame.K_LEFT] or keys[pygame.K_a]):
            steer_in = -1
        if can_drive and (keys[pygame.K_RIGHT] or keys[pygame.K_d]):
            steer_in = 1
        p["steer"] += (steer_in - p["steer"]) * 10 * dt

        drifting = (keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]) and steer_in != 0 and p["speed"] > 500
        if drifting:
            p["drift"] = min(100.0, p["drift"] + 55 * dt)
        else:
            if p["drift"] >= 80:
                p["turbo"] = 1.4
            p["drift"] = max(0.0, p["drift"] - 85 * dt)

        if p["speed"] > 20:
            ratio = p["speed"] / p["max_speed"]
            p["x"] += steer_in * (1.85 if drifting else 1.45) * min(1.2, ratio) * dt
            p["x"] -= ratio * cur_seg["curve"] * 0.68 * dt
            self.world_scroll += ratio * cur_seg["curve"] * 220 * dt

        p["x"] = max(-0.92, min(0.92, p["x"]))
        p["z"] += p["speed"] * dt
        p["total_z"] += p["speed"] * dt

        # Cruce de Partida / Meta Final
        if p["z"] >= TOTAL_Z:
            p["z"] -= TOTAL_Z
            if p["lap_cd"] <= 0 and not self.finished:
                p["lap_cd"] = 3.0
                if p["lap"] < TOTAL_LAPS:
                    p["lap"] += 1
                    if p["lap"] == TOTAL_LAPS:
                        self.show_toast("¡ÚLTIMA VUELTA! CRUZA LA META FINAL", (255, 59, 59))
                else:
                    self.finished = True

        # Rivales IA
        for e in self.enemies:
            spd = e["base_speed"] if can_drive else 0.0
            if e["freeze"] > 0:
                e["freeze"] -= dt
                spd = 0.0
            elif e["stun"] > 0:
                e["stun"] -= dt
                spd *= 0.25
            e["z"] = (e["z"] + spd * dt) % TOTAL_Z
            e["total_z"] += spd * dt

        # Recogida de Premios Estáticos
        for orb in self.orbs:
            if orb["cooldown"] > 0:
                orb["cooldown"] -= dt
            elif abs(p["z"] - orb["z"]) < 130 and abs(p["x"] - orb["lane"]) < 0.28:
                orb["cooldown"] = 4.5
                p["power"] = orb["power"]
                self.show_toast(f"PODER OBTENIDO: {orb['power']['desc']}", orb["power"]["color"])

        # Bombas lanzadas
        for b in self.bombs[:]:
            b["z"] = (b["z"] + b["speed"] * dt) % TOTAL_Z
            b["life"] -= dt
            hit = False
            for e in self.enemies:
                dz = (e["z"] - b["z"] + TOTAL_Z) % TOTAL_Z
                if dz < 1400:
                    b["x"] += (e["x"] - b["x"]) * 4.5 * dt
                if abs(e["z"] - b["z"]) < 120 and abs(e["x"] - b["x"]) < 0.35:
                    e["stun"] = 2.8
                    hit = True
            if hit or b["life"] <= 0:
                self.bombs.remove(b)

    def draw(self):
        cfg = LEVELS[self.current_level]
        horizon = int(HEIGHT * 0.43)

        # Cielo y suelo base
        screen.fill(cfg["sky"])
        pygame.draw.rect(screen, cfg["grass2"], (0, horizon, WIDTH, HEIGHT - horizon))

        # Montañas Low-Poly
        peaks = [(120, 260, 165), (340, 320, 205), (650, 290, 175), (920, 340, 220), (1240, 280, 180)]
        shift = (self.world_scroll * 0.45) % 1400
        for rep in range(-1400, WIDTH + 1400, 1400):
            for px0, pw, ph in peaks:
                px = rep + px0 - shift
                pygame.draw.polygon(screen, cfg["mtn1"], [(px - pw // 2, horizon), (px, horizon - ph), (px + int(pw * 0.12), horizon)])
                pygame.draw.polygon(screen, cfg["mtn2"], [(px, horizon - ph), (px + pw // 2, horizon), (px + int(pw * 0.12), horizon)])

        # Proyección de carretera 2.5D/3D
        p = self.player
        base_idx = int(p["z"] // SEG_LEN) % TRACK_SEGS
        projected = []
        x_acc, dx_curve, y_acc = 0.0, 0.0, 0.0
        draw_dist = 68
        road_half = 430.0

        for n in range(draw_dist):
            seg = self.segments[(base_idx + n) % TRACK_SEGS]
            z1 = max(5.0, n * SEG_LEN - (p["z"] % SEG_LEN))
            z2 = z1 + SEG_LEN
            s1 = 185.0 / z1
            s2 = 185.0 / z2

            cx1 = WIDTH / 2 + (x_acc - p["x"] * road_half) * s1
            dx_curve += seg["curve"] * 4.4
            x_acc += dx_curve
            cx2 = WIDTH / 2 + (x_acc - p["x"] * road_half) * s2

            y1 = horizon + (180 - y_acc) * s1
            y_acc += seg["hill"]
            y2 = horizon + (180 - y_acc) * s2

            projected.append((n, seg, cx1, y1, road_half * s1, s1, cx2, y2, road_half * s2, s2))

        for i in range(len(projected) - 1, -1, -1):
            n, seg, cx1, y1, w1, s1, cx2, y2, w2, s2 = projected[i]
            if y2 >= y1:
                continue

            pygame.draw.rect(screen, seg["grass"], (0, int(y2), WIDTH, int(y1 - y2) + 2))

            bw1, bw2 = w1 * 1.16, w2 * 1.16
            pygame.draw.polygon(screen, seg["border"], [(cx1 - bw1, y1), (cx1 + bw1, y1), (cx2 + bw2, y2), (cx2 - bw2, y2)])
            pygame.draw.polygon(screen, seg["road"], [(cx1 - w1, y1), (cx1 + w1, y1), (cx2 + w2, y2), (cx2 - w2, y2)])

            # Línea y Arco de Partida / Meta Final
            if seg["is_gate"]:
                cols = 10
                for c in range(cols):
                    col_rgb = (255, 255, 255) if (c + seg["index"]) % 2 == 0 else (15, 15, 15)
                    lx1 = cx1 - w1 + (w1 * 2 / cols) * c
                    rx1 = cx1 - w1 + (w1 * 2 / cols) * (c + 1)
                    lx2 = cx2 - w2 + (w2 * 2 / cols) * c
                    rx2 = cx2 - w2 + (w2 * 2 / cols) * (c + 1)
                    pygame.draw.polygon(screen, col_rgb, [(lx1, y1), (rx1, y1), (rx2, y2), (lx2, y2)])

                if seg["index"] == 6 and n > 1:
                    aw = int(w1 * 2.25)
                    ah = int(54 * s1)
                    ax = int(cx1 - aw // 2)
                    ay = int(y1 - 220 * s1)
                    if ah > 5:
                        pw = max(3, int(14 * s1))
                        pygame.draw.rect(screen, (217, 38, 38), (ax, ay, pw, int(y1 - ay)))
                        pygame.draw.rect(screen, (217, 38, 38), (ax + aw - pw, ay, pw, int(y1 - ay)))
                        banner_col = (217, 38, 38) if p["lap"] == TOTAL_LAPS else (27, 117, 208)
                        pygame.draw.rect(screen, banner_col, (ax, ay, aw, ah))
                        pygame.draw.rect(screen, (255, 208, 0), (ax, ay, aw, ah), 2)
                        if ah > 16:
                            g_txt = f"META FINAL - NIVEL {self.current_level + 1}" if p["lap"] == TOTAL_LAPS else f"PARTIDA - NIVEL {self.current_level + 1}"
                            draw_text(screen, g_txt, font_sm, (255, 255, 255), int(cx1), ay + ah // 2, align="center")

            # Árboles Low-Poly
            if seg["tree"] and n > 1 and s1 >= 0.05:
                for side in (-1, 1):
                    tx = int(cx1 + side * (bw1 + 65 * s1))
                    ty = int(y1)
                    tw = max(4, int(22 * s1))
                    th = int(95 * s1)
                    pygame.draw.rect(screen, (92, 58, 30), (tx - tw // 2, ty - th, tw, th))
                    if seg["tree"] == "palm":
                        cw, ch = int(135 * s1), int(26 * s1)
                        pygame.draw.polygon(screen, cfg["tree2"], [(tx - cw // 2, ty - th + 4), (tx, ty - th - ch), (tx + cw // 2, ty - th + 4)])
                    else:
                        r = max(8, int(56 * s1))
                        pygame.draw.circle(screen, cfg["tree1"], (tx, ty - th - int(r * 0.65)), r)
                        pygame.draw.circle(screen, cfg["tree2"], (tx - int(r * 0.25), ty - th - int(r * 0.85)), int(r * 0.55))

            # Premios Estáticos anclados a su carril fijo en la carretera
            for orb in self.orbs:
                if orb["cooldown"] <= 0 and orb["seg"] == seg["index"] and n > 1:
                    bx = int(cx1 + orb["lane"] * w1)
                    by = int(y1)
                    r = max(6, int(34 * s1))
                    cy = by - r - 2
                    # Base oscura fija en el pavimento
                    pygame.draw.ellipse(screen, (25, 25, 25), (bx - r, by - max(3, int(8 * s1)), r * 2, max(6, int(14 * s1))))
                    # Esfera estática del premio
                    pygame.draw.circle(screen, orb["power"]["color"], (bx, cy), r)
                    pygame.draw.circle(screen, (255, 255, 255), (bx, cy), r, max(1, int(3 * s1)))
                    if r >= 13:
                        draw_text(screen, orb["power"]["tag"], font_sm, (255, 255, 255), bx, cy, align="center")

            # Bombas lanzadas
            for b in self.bombs:
                if int(b["z"] // SEG_LEN) == seg["index"] and n > 1:
                    bx = int(cx1 + b["x"] * w1)
                    by = int(y1 - 24 * s1)
                    pygame.draw.circle(screen, (255, 42, 42), (bx, by), max(8, int(22 * s1)))

            # Rivales IA
            for e in self.enemies:
                if int(e["z"] // SEG_LEN) == seg["index"] and n > 1:
                    wobble = math.sin(self.elapsed * 20) * 24 * s1 if e["stun"] > 0 else 0
                    ex = int(cx1 + e["x"] * w1 + wobble)
                    ey = int(y1 - 8 * s1)
                    ew = max(26, int(124 * s1))
                    eh = max(14, int(52 * s1))
                    pygame.draw.rect(screen, e["kart"], (ex - ew // 2, ey - eh, ew, eh))
                    pygame.draw.rect(screen, (0, 0, 0), (ex - ew // 2, ey - eh, ew, eh), 2)
                    hr = max(10, int(24 * s1))
                    pygame.draw.circle(screen, e["color"], (ex, ey - eh - int(hr * 0.8)), hr)
                    pygame.draw.circle(screen, (0, 0, 0), (ex, ey - eh - int(hr * 0.8)), hr, 2)
                    if e["freeze"] > 0:
                        pygame.draw.rect(screen, (128, 229, 255), (ex - ew // 2, ey - eh - hr * 2, ew, eh + hr * 2), 3)

        self.draw_player_kart()
        self.draw_hud()

    def draw_player_kart(self):
        p = self.player
        cx, cy = WIDTH // 2, HEIGHT - 115
        tilt = int(p["steer"] * 15)
        bounce = int(math.sin(self.elapsed * 28) * 2) if p["speed"] > 80 else 0

        # Sombra
        pygame.draw.ellipse(screen, (30, 50, 20), (cx - 108, cy + 16, 216, 40))

        # Neumáticos traseros
        for wx in (cx - 104 + tilt // 2, cx + 72 + tilt // 2):
            pygame.draw.rect(screen, (28, 28, 32), (wx, cy - 4 + bounce, 32, 50))
            pygame.draw.rect(screen, (0, 0, 0), (wx, cy - 4 + bounce, 32, 50), 3)

        # Carrocería azul CTR
        body_pts = [
            (cx - 72 + tilt, cy + 32 + bounce),
            (cx + 72 + tilt, cy + 32 + bounce),
            (cx + 58 + tilt, cy - 14 + bounce),
            (cx - 58 + tilt, cy - 14 + bounce),
        ]
        pygame.draw.polygon(screen, (27, 117, 208), body_pts)
        pygame.draw.polygon(screen, (0, 0, 0), body_pts, 3)

        # Escapes cromados
        for ex in (cx - 44 + tilt, cx + 31 + tilt):
            pygame.draw.rect(screen, (208, 215, 222), (ex, cy - 26 + bounce, 13, 28))
            pygame.draw.rect(screen, (0, 0, 0), (ex, cy - 26 + bounce, 13, 28), 2)
            if p["turbo"] > 0:
                pygame.draw.circle(screen, (0, 229, 255), (ex + 6, cy - 32 + bounce), random.randint(10, 16))

        # Piloto Crash
        px = cx + int(tilt * 1.8)
        py = cy - 16 + bounce
        hy = py - 46
        pygame.draw.ellipse(screen, (242, 118, 22), (px - 32, py - 26, 64, 32))
        pygame.draw.circle(screen, (242, 118, 22), (px, hy), 25)
        pygame.draw.circle(screen, (0, 0, 0), (px, hy), 25, 2)
        pygame.draw.polygon(screen, (242, 118, 22), [(px - 18, hy - 10), (px - 48, hy - 36), (px - 8, hy - 22)])
        pygame.draw.polygon(screen, (242, 118, 22), [(px + 18, hy - 10), (px + 48, hy - 36), (px + 8, hy - 22)])
        pygame.draw.polygon(screen, (196, 35, 25), [(px - 10, hy - 22), (px, hy - 44), (px + 10, hy - 22)])

        if p["shield"] > 0:
            pygame.draw.circle(screen, (41, 230, 72), (cx, cy - 15), 118, 4)

    def draw_hud(self):
        cfg = LEVELS[self.current_level]
        p = self.player

        # Nivel y Tiempo (Superior Izquierda)
        pygame.draw.rect(screen, (20, 20, 26), (22, 14, 270, 30), border_radius=6)
        pygame.draw.rect(screen, (255, 208, 0), (22, 14, 270, 30), 2, border_radius=6)
        draw_text(screen, cfg["full_name"], font_xs, (0, 229, 255), 32, 19)

        draw_text(screen, "TIEMPO", font_xs, (255, 230, 0), 24, 50)
        mins = int(p["time"] // 60)
        secs = int(p["time"] % 60)
        cs = int((p["time"] % 1) * 100)
        draw_text(screen, f"{mins}:{secs:02d}:{cs:02d}", font_lg, (255, 230, 0), 24, 66)

        # Tabla de Posiciones
        standings = sorted([p] + self.enemies, key=lambda r: r["total_z"], reverse=True)
        rank = standings.index(p) + 1
        for idx, r in enumerate(standings):
            by = 132 + idx * 42
            border_c = (255, 208, 0) if r is p else (90, 90, 90)
            pygame.draw.rect(screen, (25, 25, 30), (24, by, 140, 34), border_radius=6)
            pygame.draw.rect(screen, border_c, (24, by, 140, 34), 2, border_radius=6)
            pygame.draw.rect(screen, r["color"], (30, by + 5, 24, 24), border_radius=4)
            draw_text(screen, f"{idx + 1}. {r['name']}", font_sm, (255, 255, 255), 62, by + 5)

        # Poder Activo (Superior Centro)
        orb_col = p["power"]["color"] if p["power"] else (255, 208, 0)
        pygame.draw.circle(screen, (25, 25, 32), (WIDTH // 2, 48), 34)
        pygame.draw.circle(screen, orb_col, (WIDTH // 2, 48), 34, 3)
        draw_text(screen, p["power"]["tag"] if p["power"] else "?", font_md, (255, 255, 255), WIDTH // 2, 48, align="center")
        draw_text(screen, p["power"]["id"] if p["power"] else "SIN PODER", font_sm, (255, 230, 0), WIDTH // 2, 95, align="center")
        draw_text(screen, "[ESPACIO] ACTIVAR", font_xs, (255, 255, 255), WIDTH // 2, 116, align="center")

        # Vuelta (Superior Derecha)
        draw_text(screen, "VUELTA", font_sm, (255, 255, 255), WIDTH - 28, 18, align="right")
        draw_text(screen, f"{p['lap']}/{TOTAL_LAPS}", font_lg, (255, 255, 255), WIDTH - 28, 42, align="right")

        # Posición y Velocidad (Inferior Izquierda)
        draw_text(screen, f"{rank}°", font_xl, (255, 140, 0), 28, HEIGHT - 125)
        draw_text(screen, f"{int(p['speed'] // 10)} Km/h", font_sm, (255, 255, 255), 32, HEIGHT - 42)

        # Minimapa y Barra de Derrape (Inferior Derecha)
        if len(self.mini_pts) > 2:
            pygame.draw.lines(screen, (255, 255, 255), True, self.mini_pts, 6)
            for r in [p] + self.enemies:
                idx = int((r["z"] % TOTAL_Z) // SEG_LEN) % TRACK_SEGS
                pt = self.mini_pts[idx]
                pygame.draw.circle(screen, r["color"], pt, 6 if r is p else 4)
                pygame.draw.circle(screen, (0, 0, 0), pt, 6 if r is p else 4, 1)

        bar_x, bar_y, bar_w, bar_h = WIDTH - 195, HEIGHT - 46, 170, 14
        pygame.draw.rect(screen, (20, 20, 20), (bar_x, bar_y, bar_w, bar_h), border_radius=7)
        fill_w = int(bar_w * (p["drift"] / 100.0))
        if fill_w > 0:
            pygame.draw.rect(screen, (255, 140, 0), (bar_x, bar_y, fill_w, bar_h), border_radius=7)
        pygame.draw.rect(screen, (255, 255, 255), (bar_x, bar_y, bar_w, bar_h), 2, border_radius=7)
        draw_text(screen, "DERRAPE (SHIFT)", font_xs, (255, 255, 255), bar_x + bar_w // 2, bar_y + 22, align="center")

        # Semáforo de Partida
        if self.countdown > 0:
            box_x, box_y = WIDTH // 2 - 80, 140
            pygame.draw.rect(screen, (24, 24, 30), (box_x, box_y, 160, 56), border_radius=12)
            pygame.draw.rect(screen, (255, 255, 255), (box_x, box_y, 160, 56), 3, border_radius=12)
            c1 = (255, 42, 42) if self.countdown > 0.4 else (41, 230, 72)
            c2 = (255, 217, 0) if 0.4 < self.countdown <= 2.2 else ((41, 230, 72) if self.countdown <= 0.4 else (55, 55, 55))
            c3 = (255, 217, 0) if 0.4 < self.countdown <= 1.3 else ((41, 230, 72) if self.countdown <= 0.4 else (55, 55, 55))
            for i, col in enumerate((c1, c2, c3)):
                pygame.draw.circle(screen, col, (box_x + 34 + i * 46, box_y + 28), 16)

            txt = "3" if self.countdown > 2.2 else ("2" if self.countdown > 1.3 else ("1" if self.countdown > 0.4 else "¡PARTIDA!"))
            tcol = (41, 230, 72) if self.countdown <= 0.4 else (255, 230, 0)
            draw_text(screen, txt, font_xl, tcol, WIDTH // 2, 245, align="center")

        # Aviso de poder obtenido
        if self.toast_timer > 0 and self.countdown <= 0:
            draw_text(screen, self.toast_text, font_md, self.toast_color, WIDTH // 2, 155, align="center")

        # Pantalla de Fin de Nivel
        if self.finished:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 190))
            screen.blit(overlay, (0, 0))
            is_last = (self.current_level + 1 >= TOTAL_LEVELS)
            title = "¡CAMPEONATO DE 15 NIVELES COMPLETADO!" if is_last else f"¡NIVEL {self.current_level + 1} DE {TOTAL_LEVELS} TERMINADO!"
            draw_text(screen, title, font_lg, (255, 230, 0), WIDTH // 2, HEIGHT // 2 - 80, align="center")
            draw_text(screen, f"POSICIÓN: {rank}° LUGAR   |   TIEMPO: {mins}:{secs:02d}:{cs:02d}", font_md, (255, 255, 255), WIDTH // 2, HEIGHT // 2 - 15, align="center")
            next_msg = "Presiona [ENTER] para jugar desde Nivel 1  |  [R] Repetir Nivel" if is_last else f"Presiona [ENTER] para pasar al NIVEL {self.current_level + 2}  |  [R] Repetir Nivel"
            draw_text(screen, next_msg, font_md, (41, 230, 72), WIDTH // 2, HEIGHT // 2 + 55, align="center")

# --- BUCLE PRINCIPAL ---
game = GameState()
while True:
    dt = min(clock.tick(60) / 1000.0, 0.05)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                game.activate_power()
            if game.finished:
                if event.key == pygame.K_RETURN:
                    nxt = 0 if game.current_level + 1 >= TOTAL_LEVELS else game.current_level + 1
                    game.start_level(nxt)
                elif event.key == pygame.K_r:
                    game.start_level(game.current_level)

    keys = pygame.key.get_pressed()
    game.update(dt, keys)
    game.draw()
    pygame.display.flip()