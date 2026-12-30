import ctypes
import math
import os
import shutil
import sys
import time
import unicodedata

# --- UTF-8 + VT100 для Windows ---
if os.name == "nt":
    os.system("chcp 65001 > nul")
    os.system("")
    try:
        kernel32 = ctypes.windll.kernel32
        user32 = ctypes.windll.user32
        kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
        hwnd = kernel32.GetConsoleWindow()
        if hwnd:
            user32.ShowWindow(hwnd, 3)
            time.sleep(0.08)
    except Exception:
        pass

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


class COORD(ctypes.Structure):
    _fields_ = [("X", ctypes.c_short), ("Y", ctypes.c_short)]


class SMALL_RECT(ctypes.Structure):
    _fields_ = [
        ("Left", ctypes.c_short),
        ("Top", ctypes.c_short),
        ("Right", ctypes.c_short),
        ("Bottom", ctypes.c_short),
    ]


class CONSOLE_SCREEN_BUFFER_INFO(ctypes.Structure):
    _fields_ = [
        ("dwSize", COORD),
        ("dwCursorPosition", COORD),
        ("wAttributes", ctypes.c_ushort),
        ("srWindow", SMALL_RECT),
        ("dwMaximumWindowSize", COORD),
    ]


def get_viewport_size():
    if os.name == "nt":
        try:
            handle = ctypes.windll.kernel32.GetStdHandle(-11)
            info = CONSOLE_SCREEN_BUFFER_INFO()
            if ctypes.windll.kernel32.GetConsoleScreenBufferInfo(handle, ctypes.byref(info)):
                w = info.srWindow.Right - info.srWindow.Left + 1
                h = info.srWindow.Bottom - info.srWindow.Top + 1
                if w > 50 and h > 20:
                    return w, h
        except Exception:
            pass
    ts = shutil.get_terminal_size((150, 44))
    return ts.columns, ts.lines


RAMP = " .,:;-~=+*irL7vVuUjY25FSX0QZBM8&%#@"

N_T = 130
N_W = 34


def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def lerp(a, b, t):
    return a + (b - a) * t


def smoothstep(t):
    t = clamp(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def char_width(ch):
    """Визуальная ширина символа в терминале (1 или 2)."""
    if ch in ("\x00", "\u2800"):
        return 1
    if unicodedata.east_asian_width(ch) in ("W", "F"):
        return 2
    return 1


def visual_width(s):
    return sum(char_width(c) for c in s)


def generate_heart_mesh():
    verts = []
    depth_scale = 0.65
    for i in range(N_T):
        t = 2.0 * math.pi * i / N_T
        st = math.sin(t)
        ct = math.cos(t)
        x = st ** 3
        y = (13.0 * ct - 5.0 * math.cos(2.0 * t)
             - 2.0 * math.cos(3.0 * t) - math.cos(4.0 * t)) / 16.0
        dx = 3.0 * (st ** 2) * ct
        dy = (-13.0 * math.sin(t) + 10.0 * math.sin(2.0 * t)
              + 6.0 * math.sin(3.0 * t) + 4.0 * math.sin(4.0 * t)) / 16.0
        nx, ny = -dy, dx
        nlen = math.hypot(nx, ny)
        if nlen < 1e-6:
            nx, ny = 0.0, 1.0
        else:
            nx /= nlen
            ny /= nlen

        for j in range(N_W):
            w = -math.pi / 2.0 + math.pi * (j + 0.5) / N_W
            cw_, sw = math.cos(w), math.sin(w)
            bx = x * cw_
            by = y * cw_
            bz = depth_scale * sw
            bnx = nx * depth_scale * cw_
            bny = ny * depth_scale * cw_
            bnz = sw
            blen = math.hypot(bnx, bny, bnz) or 1.0
            verts.append((bx, by, bz, bnx / blen, bny / blen, bnz / blen))
    return verts


# --- ДЕВУШКА ---
GIRL_BRAILLE = [
    "⣿⣧⣿⣿⣿⣿⡟⢸⣿⣿⣿⣿⣿⣿⣿⡇⣿⣿⣿⣿⣿⣿⣿⣏⣿⣿",
    "⣿⢸⣿⡏⣿⣿⣹⢸⣿⣿⣿⣿⣿⣿⣿⡇⣿⣿⣿⣿⣿⣿⣿⣿⣿⡿",
    "⣿⢼⡟⣤⣿⣧⣿⣸⣿⣿⣿⣿⣿⣿⣿⢻⣸⣿⢿⣿⣿⣿⣿⣿⣿⡇",
    "⣿⢸⢧⣽⡼⣟⣛⣃⣿⠿⣿⣿⣿⣿⣿⢸⣏⣿⡘⣿⣿⣿⣿⡿⣿⢳",
    "⣿⡜⣸⡿⠷⠿⢿⣿⡼⡟⣼⡿⣿⣿⡿⡼⣿⣞⣆⡄⢭⢟⣻⡇⡿⣾",
    "⡜⣷⢻⣤⣿⡒⠄⠄⠉⣺⣿⣿⣾⣽⣇⣥⡯⠿⠾⣞⣮⣃⢻⣧⣇⣿",
    "⣿⣮⡞⣷⣯⣗⣙⣿⣧⣣⣿⣿⣿⣿⣿⣿⣇⠟⡂⣀⣀⠉⡫⢸⣸⣿",
    "⢿⣿⣿⣮⡻⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣷⣿⣿⣷⣬⣍⣎⣿⣿",
    "⣦⣭⣟⡿⣿⣿⣝⢿⣿⣿⣿⣼⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣜⣼⣿⣿",
    "⠋⠄⠄⠄⠄⠉⠻⢷⣝⡿⣿⠿⣿⣿⣿⣿⣿⣿⣿⣿⡿⠃⣼⣿⣿⣿",
    "⠄⠄⠄⠄⠄⠄⠄⠄⢙⢿⣮⡻⣿⣷⣿⣿⠿⣟⡯⢡⣾⣠⣿⣿⣿⣿",
]
GIRL_RAW_H = len(GIRL_BRAILLE)
GIRL_RAW_W = max(len(r) for r in GIRL_BRAILLE)
GIRL_BRAILLE = [r.ljust(GIRL_RAW_W, " ") for r in GIRL_BRAILLE]


def braille_girl_color(ch, r, c, t, pulse):
    if ch in " ⠄⠁⠂⠃":
        return None
    density = clamp((ord(ch) - 0x2800) / 255.0, 0.0, 1.0)
    shimmer = 0.80 + 0.20 * math.sin(t * 5.5 - r * 0.45 + c * 0.35)
    wave = 0.5 + 0.5 * math.sin(t * 2.8 + r * 0.25 - c * 0.20)
    base_r = lerp(235, 255, wave)
    base_g = lerp(75, 165, density * 0.7 + wave * 0.3)
    base_b = lerp(165, 255, (1.0 - wave) * 0.6 + density * 0.4)
    boost = pulse * 70.0
    return (
        int(clamp((base_r * shimmer + boost) * 0.95, 0, 255)),
        int(clamp((base_g * shimmer + boost * 0.4) * 0.95, 0, 255)),
        int(clamp((base_b * shimmer + boost * 0.5) * 0.95, 0, 255)),
    )


# --- КРЫЛАТОЕ СЕРДЕЧКО ---
WINGED_HEART_RAW = [
    "⢰⠉⠑⠢⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀",
    "⠀⠸⢄⠀⠀⠀⢢⠀⢀⣠⢄⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀",
    "⠀⠰⣄⠀⠀⠀⠀⣷⠃⢀⣀⣽⣆⠀⠀⣀⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀",
    "⠀⠀⢇⠉⠀⠀⠀⣿⠀⣿⣿⣿⣿⣴⣿⣿⣿⣷⡄⠀⠀⠀⠀⠀⠀⠀⠀",
    "⠀⠀⠈⢇⡀⣀⡠⢿⠉⣻⣿⣿⣿⣿⣿⣿⣿⣿⣧⠔⠒⠒⠒⠲⢤⡀⠀",
    "⠀⠀⠀⠀⠉⠁⠀⠈⢿⣿⣿⣿⣿⣿⣿⣿⣿⠟⠁⠀⠀⠀⠀⢀⡠⠃⠀",
    "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠻⣿⣿⣿⡿⠿⠛⡁⠀⠀⠠⢀⣀⣉⠏⠀⠀⠀",
    "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠱⢄⡀⠔⠒⠉",
]
WINGED_H = len(WINGED_HEART_RAW)
WINGED_W = max(len(r) for r in WINGED_HEART_RAW)
WINGED_HEART = [r.ljust(WINGED_W, " ") for r in WINGED_HEART_RAW]


def winged_heart_color(ch, r, c, t, pulse):
    """Розово-золотое крылатое сердечко."""
    if ch == " " or ch == "\u2800":
        return None
    density = clamp((ord(ch) - 0x2800) / 255.0, 0.0, 1.0)
    shimmer = 0.85 + 0.15 * math.sin(t * 6.0 - r * 0.5 + c * 0.4)
    wave = 0.5 + 0.5 * math.sin(t * 3.4 + r * 0.35 - c * 0.25)

    # Верх (крылья) — золотистый, низ (сердце) — розовый
    wing_bias = clamp(1.0 - (r / max(1, WINGED_H)) * 1.4, 0.0, 1.0)

    cr = (255 * shimmer) + pulse * 50
    cg = (lerp(95, 210, wing_bias) + 30 * wave) * shimmer + pulse * 30
    cb = (lerp(170, 120, wing_bias) + 40 * (1 - wave)) * shimmer + pulse * 30

    return (
        int(clamp(cr, 0, 255)),
        int(clamp(cg, 0, 255)),
        int(clamp(cb, 0, 255)),
    )


# --- СЕРДЕЧКО СО СТРЕЛОЙ ---
ARROW_HEART_RAW = [
    "⠀⠀⠀⠀⣀⠠⠤⢀⡀⠀⢀⠠⠤⠴⠆⢄",
    "⠀⢀⡰⠃⠀⠀⠀⠀⠀⡵⢏⠀⠀⠀⠀⠀⠰⡀",
    "⠀⣘⠀⠀⠀⠀⠀⠀⣰⠁⠈⡄⠀⠀⠀⠀⠀⠳",
    "⠀⢭⠀⠀⠀⠀⠀⠀⠙⣄⣀⠞⠀⠀⠀⠀⠀⠸⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⡖",
    "⠀⠈⡄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⡛⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠴⢶⣶⣶⣿⠀",
    "⠀⠀⠀⠦⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠜⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣰⠏⢻⣇",
    "⠀⠀⠀⠈⠑⢤⡀⠀⠀⠀⠀⠀⠀⢀⠔⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⡹⢿⠀⠀⠙",
    "⠀⠀⠀⠀⠀⠀⠈⠒⣄⡀⠀⡠⠜⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⠔⠋",
    "⠀⠀⠀⠀⠀⠀⠀⣀⠤⠛⠛⠠⠄⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⡀⠴⠐⠉",
    "⠤⠄⠴⠐⠚⠉⠀⠀⠀⠀⠀⠀⠀⠈⠙⠐⠒⠰⠄⠤⠄⠤⠄⠴⠐⠒⠘⠉",
]
ARROW_H = len(ARROW_HEART_RAW)
ARROW_W = max(len(r) for r in ARROW_HEART_RAW)
ARROW_HEART = [r.ljust(ARROW_W, " ") for r in ARROW_HEART_RAW]


def arrow_heart_color(ch, r, c, t, pulse):
    """Красно-розовое сердечко, пронзённое стрелой (золотой кончик)."""
    if ch == " " or ch == "\u2800":
        return None
    density = clamp((ord(ch) - 0x2800) / 255.0, 0.0, 1.0)
    shimmer = 0.85 + 0.15 * math.sin(t * 5.0 - r * 0.4 + c * 0.3)
    wave = 0.5 + 0.5 * math.sin(t * 3.0 + r * 0.3 - c * 0.2)

    # Правая часть (стрела) — золотистая, левая (сердце) — розово-красная
    arrow_bias = clamp((c / max(1, ARROW_W) - 0.55) / 0.45, 0.0, 1.0)

    cr = 255 * shimmer + pulse * 50
    cg = (lerp(70, 195, arrow_bias) + 40 * wave * (1 - arrow_bias)) * shimmer + pulse * 20
    cb = (lerp(130, 60, arrow_bias) + 60 * (1 - wave) * (1 - arrow_bias)) * shimmer + pulse * 25

    return (
        int(clamp(cr, 0, 255)),
        int(clamp(cg, 0, 255)),
        int(clamp(cb, 0, 255)),
    )


# --- КОТ (новый ASCII-арт) ---
CAT2_RAW = [
    "　　　　　　　　　　 ,'　　r'´￣",
    "　　　　　　　　　　　　 l　　 !",
    "　　　　　　　　　　　　 ゝ　　ゝ、",
    "　　　　　　　　　　　　　 ｀ヘ、 ｀ヽ、",
    "　　　　i luv u<3　 　　　　　　　ヽ　　Y",
    "　　　　　　　　　　　　　　　　　!　　j",
    "　　　　　　　　　　　　　　　,..ノ　　ﾉ",
    "　　　　　　　　　　, r----'´　　 ,ィ´",
    "　　　　　　 ト ､／　　　　　　 く",
    "ト､　　　　　l ﾄ､｀ヽ　　　　　　　l",
    "!ﾄ､｀ヽ- ------┘ゝ 　 ',　　　　　　 l",
    "l　 >　　　　　　　　 ',　　　　　　j",
    "Y　　　　　　　　　　 '.,　 -∠､ノ",
    "l　 >　　　　<　　　 ,.r┤　　　l",
    "',　　　-　　　　　 !、j'￣　 ﾉ",
    "　ゝ、　ｰ一'　　 _,ィ´ゝ---'",
]
CAT2_H = len(CAT2_RAW)
CAT2_VIS_W = max(visual_width(r) for r in CAT2_RAW)


def braille_cat_color(r, c, t, pulse):
    """Неоново-розовый цвет для кота."""
    shimmer = 0.85 + 0.15 * math.sin(t * 4.2 - r * 0.5 + c * 0.35)
    wave = 0.5 + 0.5 * math.sin(t * 2.8 + c * 0.32 + r * 0.45)
    cr = (230 + 25 * wave) * shimmer + pulse * 40.0
    cg = (100 + 70 * (1.0 - wave)) * shimmer + pulse * 18.0
    cb = (170 + 70 * wave) * shimmer + pulse * 30.0
    return (
        int(clamp(cr, 0, 255)),
        int(clamp(cg, 0, 255)),
        int(clamp(cb, 0, 255)),
    )


# --- БАННЕР ---
BIG_FONT_RAW = {
    "i": [" ### ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "],
    "l": [" ##  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "],
    "o": [" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    "v": ["#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  ", "  #  "],
    "e": [" ### ", "#   #", "#   #", "#####", "#    ", "#    ", "#    ", "#   #", " ### "],
    "u": ["#   #", "#   #", "#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    ";": ["     ", "     ", "  ## ", "  ## ", "     ", "     ", "  ## ", "  ## ", "  #  "],
    "3": [" ### ", "#   #", "    #", "    #", " ##  ", "    #", "    #", "#   #", " ### "],
    " ": ["   ", "   ", "   ", "   ", "   ", "   ", "   ", "   ", "   "],
}


def build_big_banner(text):
    rows = [""] * 9
    for ch in text:
        g = BIG_FONT_RAW.get(ch, BIG_FONT_RAW[" "])
        for r in range(9):
            rows[r] = (rows[r] + " " + g[r]) if rows[r] else g[r]
    return rows


THROW_STR = "i love u ;3"
BANNER_ROWS = build_big_banner(THROW_STR)
BANNER_H = len(BANNER_ROWS)
BANNER_W = max(len(r) for r in BANNER_ROWS)
BANNER_ROWS = [r.ljust(BANNER_W) for r in BANNER_ROWS]


def main():
    verts = generate_heart_mesh()
    lx, ly, lz = -0.25, 0.58, 0.77

    T_FILL = 3.8
    T_RED = 1.9
    T_SPIN = 3.2
    T_MOVE = 1.8
    T_HEART_END = T_FILL + T_RED + T_SPIN
    T_DANCE_START = T_HEART_END + T_MOVE

    THROW_INTERVAL = 2.3
    THROW_DUR = 3.6

    # Тайминги новых анимаций
    T_ARROW_START = T_DANCE_START + 1.5
    T_ARROW_SLIDE = 3.5
    T_ARROW_HOLD = 5.0
    T_ARROW_DUR = T_ARROW_SLIDE + T_ARROW_HOLD
    ARROW_PERIOD = 14.0

    T_WINGED_START = T_DANCE_START + 6.0
    T_WINGED_DUR = 5.5
    WINGED_PERIOD = 14.0

    T_CAT_START = T_DANCE_START + 0.7
    CAT_PERIOD = 12.0
    CAT_DUR = 7.0

    theta = 0.0
    t_total = 0.0
    last_time = time.perf_counter()

    sys.stdout.write("\x1b[2J\x1b[?25l")
    sys.stdout.flush()

    try:
        while True:
            now = time.perf_counter()
            dt = now - last_time
            last_time = now
            if dt > 0.1:
                dt = 0.1
            t_total += dt

            win_w, win_h = get_viewport_size()
            W_SCR = max(70, win_w - 1)
            H_SCR = max(24, win_h - 1)
            CX = W_SCR // 2
            CY = H_SCR // 2
            CX_GIRL = int(W_SCR * 0.74)

            SCALE_Y = min((H_SCR * 0.78) / 1.90, (W_SCR * 0.25) / 2.10)
            SCALE_X = SCALE_Y * 2.05

            g_scale_x = 2 if (H_SCR >= 27 and W_SCR >= 100) else 1
            g_scale_y = 2 if (H_SCR >= 27 and W_SCR >= 100) else 1

            girl_w = GIRL_RAW_W * g_scale_x
            girl_h = GIRL_RAW_H * g_scale_y

            show_water = False
            water_level = 0.95
            red_mix = 1.0
            beat_intensity = 1.0
            heart_cx = CX
            heart_scale = 1.0
            dissolve = 0.0
            morph_girl = 0.0

            if t_total < T_FILL:
                prog = t_total / T_FILL
                water_level = -1.15 + 2.05 * prog
                show_water = True
                red_mix = 0.0
                beat_intensity = 0.0
                theta += 0.42 * math.cos(t_total * 1.7) * dt
                alpha = 0.18
            elif t_total < T_FILL + T_RED:
                prog = (t_total - T_FILL) / T_RED
                show_water = True
                water_level = 0.95
                red_mix = smoothstep(prog)
                beat_intensity = prog
                theta += 2.2 * prog * dt
                alpha = 0.20
            elif t_total < T_HEART_END:
                theta += 1.9 * dt
                alpha = 0.20 + 0.08 * math.sin(t_total * 2.1)
            elif t_total < T_DANCE_START:
                prog = (t_total - T_HEART_END) / T_MOVE
                sm = smoothstep(prog)
                heart_cx = int(round(lerp(CX, CX_GIRL, sm)))
                heart_scale = lerp(1.0, 0.42, sm)
                dissolve = sm
                morph_girl = sm
                theta += 3.4 * dt
                alpha = 0.20 + 0.12 * math.sin(t_total * 3.5)
                beat_intensity = 1.0 - sm * 0.7
            else:
                morph_girl = 1.0
                beat_intensity = 0.0

            bt = (t_total * 1.25) % 1.0
            pulse = (0.12 * math.exp(-((bt - 0.12) / 0.055) ** 2)
                     + 0.07 * math.exp(-((bt - 0.30) / 0.065) ** 2))
            beat_scale = (1.0 + pulse * beat_intensity) * heart_scale

            cy_rot = math.cos(theta)
            sy_rot = math.sin(theta)
            cx_rot = math.cos(alpha)
            sx_rot = math.sin(alpha)

            zbuf = [[-1e9] * W_SCR for _ in range(H_SCR)]
            chars = [[" "] * W_SCR for _ in range(H_SCR)]
            colors = [[(0, 0, 0)] * W_SCR for _ in range(H_SCR)]

            t_wave = t_total * 7.0

            # --- 1. 3D-СЕРДЦЕ ---
            if t_total < T_DANCE_START + 0.15:
                for vi, (bx, by, bz, bnx, bny, bnz) in enumerate(verts):
                    if dissolve > 0.0:
                        hv = math.sin(vi * 12.9898) * 43758.5453
                        frac = hv - math.floor(hv)
                        if frac < dissolve * 0.98:
                            continue

                    px = bx * beat_scale
                    py = by * beat_scale
                    pz = bz * beat_scale

                    x1 = px * cy_rot + pz * sy_rot
                    y1 = py
                    z1 = -px * sy_rot + pz * cy_rot

                    x2 = x1
                    y2 = y1 * cx_rot - z1 * sx_rot
                    z2 = y1 * sx_rot + z1 * cx_rot

                    sx = heart_cx + int(round(x2 * SCALE_X))
                    sy = CY - int(round(y2 * SCALE_Y))

                    if not (0 <= sx < W_SCR and 0 <= sy < H_SCR):
                        continue
                    if z2 <= zbuf[sy][sx]:
                        continue

                    nx1 = bnx * cy_rot + bnz * sy_rot
                    ny1 = bny
                    nz1 = -bnx * sy_rot + bnz * cy_rot

                    nx2 = nx1
                    ny2 = ny1 * cx_rot - nz1 * sx_rot
                    nz2 = ny1 * sx_rot + nz1 * cx_rot

                    nlen = math.hypot(nx2, ny2, nz2) or 1.0
                    nx2 /= nlen
                    ny2 /= nlen
                    nz2 /= nlen

                    diff = max(0.0, nx2 * lx + ny2 * ly + nz2 * lz)
                    hx, hy, hz = lx, ly, lz + 1.0
                    hlen = math.hypot(hx, hy, hz) or 1.0
                    spec = max(0.0, (nx2 * hx + ny2 * hy + nz2 * hz) / hlen) ** 14
                    rim = (1.0 - abs(nz2)) ** 2.2

                    wave = 0.035 * math.sin(bx * 14.0 + t_wave) + 0.015 * math.sin(bx * 29.0 - t_wave * 1.3)
                    surface_y = water_level + wave
                    in_water = (py < surface_y)

                    lum = clamp(0.14 + 0.72 * diff + 0.35 * spec + 0.25 * rim, 0.0, 1.0)
                    char_idx = int(lum * (len(RAMP) - 1))
                    ch = RAMP[char_idx]

                    if show_water and not in_water:
                        rim_w = clamp(0.25 + 0.65 * rim + 0.25 * diff, 0.0, 1.0)
                        ch = RAMP[int(rim_w * (len(RAMP) - 1))]
                        r = 55.0 + diff * 65.0 + spec * 120.0
                        g = 95.0 + diff * 85.0 + spec * 140.0
                        b = 145.0 + diff * 95.0 + spec * 130.0
                    else:
                        caustic = 0.5 + 0.5 * math.sin(bx * 18.0 + py * 9.0 + t_wave * 1.5)
                        lum_w = clamp(lum * (0.85 + 0.25 * caustic) + 0.30 * spec, 0.0, 1.0)

                        if red_mix > 0.0:
                            wr = lerp(25, 255, red_mix * 0.85) + lum_w * 90 + spec * 90
                            wg = lerp(165, 35, red_mix) + lum_w * 80 + spec * 70
                            wb = lerp(245, 75, red_mix) + lum_w * 70 + spec * 80
                        else:
                            wr = 25 + lum_w * 95 + spec * 100
                            wg = 150 + lum_w * 90 + spec * 90
                            wb = 235 + lum_w * 20 + spec * 40

                        if red_mix < 0.85 and abs(py - surface_y) < 0.04:
                            wr = lerp(wr, 240, 0.8)
                            wg = lerp(wg, 255, 0.8)
                            wb = lerp(wb, 255, 0.8)
                            ch = RAMP[-3 - (vi % 3)]
                        r, g, b = wr, wg, wb

                    zbuf[sy][sx] = z2
                    chars[sy][sx] = ch
                    colors[sy][sx] = (
                        int(clamp(r, 0, 255)),
                        int(clamp(g, 0, 255)),
                        int(clamp(b, 0, 255)),
                    )

            # --- 2. ДЕВУШКА ---
            if morph_girl > 0.02:
                bob_y = int(round(math.sin(t_total * 4.2) * 1.4))
                sway_x = int(round(math.cos(t_total * 2.4) * 2.2))
                tilt = math.sin(t_total * 2.1) * 1.6

                g_cx = CX_GIRL + sway_x
                g_top = CY - girl_h // 2 + bob_y

                visible_rows = int(girl_h * clamp(morph_girl * 1.15, 0.0, 1.0)) if morph_girl < 1.0 else girl_h

                for r_i in range(min(girl_h, visible_rows)):
                    src_r = r_i // g_scale_y
                    row_str = GIRL_BRAILLE[src_r]
                    row_shift = int(round(tilt * math.sin(src_r * 0.35 + t_total * 1.5)))

                    for c_i in range(girl_w):
                        src_c = c_i // g_scale_x
                        ch_g = row_str[src_c]
                        if ch_g == " ":
                            continue

                        sx = g_cx - girl_w // 2 + c_i + row_shift
                        sy = g_top + r_i
                        if 0 <= sx < W_SCR and 0 <= sy < H_SCR:
                            col = braille_girl_color(ch_g, src_r, src_c, t_total, pulse)
                            if col is None:
                                continue
                            if morph_girl < 1.0:
                                col = (
                                    int(col[0] * morph_girl),
                                    int(col[1] * morph_girl),
                                    int(col[2] * morph_girl),
                                )
                            chars[sy][sx] = ch_g
                            colors[sy][sx] = col
                            zbuf[sy][sx] = 8.0

                if t_total >= T_DANCE_START - 0.2:
                    for k in range(16):
                        ang = k * 0.4 + t_total * 2.8
                        rad_x = girl_w * 0.52 + 2.5 * math.sin(t_total * 2.0 + k)
                        rad_y = girl_h * 0.46 + 1.5 * math.cos(t_total * 1.8 + k)
                        sx = g_cx + int(round(rad_x * math.cos(ang)))
                        sy = g_top + girl_h // 2 + int(round(rad_y * math.sin(ang)))
                        if 0 <= sx < W_SCR and 0 <= sy < H_SCR:
                            if chars[sy][sx] == " ":
                                chars[sy][sx] = "*" if k % 2 == 0 else "+"
                                tw = 0.55 + 0.45 * math.sin(t_total * 7.0 + k)
                                colors[sy][sx] = (
                                    int(255 * tw),
                                    int(205 * tw),
                                    int(230 * tw),
                                )

            # --- 3. БРОСОК БАННЕРА ---
            if t_total >= T_DANCE_START:
                g_top = CY - girl_h // 2
                origin_x = CX_GIRL - girl_w // 2 - 2
                origin_y = g_top + int(girl_h * 0.35)

                cur_slot = int((t_total - T_DANCE_START) // THROW_INTERVAL)
                for slot in range(max(0, cur_slot - 2), cur_slot + 1):
                    t_spawn = T_DANCE_START + slot * THROW_INTERVAL + 0.25
                    age = t_total - t_spawn
                    if age < 0.0 or age > THROW_DUR:
                        continue

                    p_start = clamp(age / 0.45, 0.0, 1.0)
                    ease_out = 1.0 - (1.0 - p_start) ** 3

                    dest_x = max(4, int(W_SCR * 0.16))
                    dest_y = CY - 5

                    cur_x = lerp(origin_x - BANNER_W // 2, dest_x, ease_out)
                    arc_y = -8.0 * math.sin(p_start * math.pi)
                    cur_y = lerp(origin_y, dest_y, ease_out) + arc_y

                    cur_x += math.sin(age * 3.0) * 2.0
                    cur_y += math.cos(age * 4.0) * 1.0

                    fade = 1.0
                    if age > THROW_DUR - 0.8:
                        fade = clamp((THROW_DUR - age) / 0.8, 0.0, 1.0)

                    bx0 = int(round(cur_x))
                    by0 = int(round(cur_y))

                    for tr in range(1, 6):
                        a_tr = age - tr * 0.07
                        if a_tr < 0:
                            continue
                        ps_tr = clamp(a_tr / 0.45, 0.0, 1.0)
                        eo_tr = 1.0 - (1.0 - ps_tr) ** 3
                        tx = lerp(origin_x - BANNER_W // 2, dest_x, eo_tr)
                        ty = lerp(origin_y, dest_y, eo_tr) - 8.0 * math.sin(ps_tr * math.pi)
                        for off_x in range(0, BANNER_W, 5):
                            sx_t = int(round(tx)) + off_x
                            sy_t = int(round(ty)) + (off_x // 7) % BANNER_H
                            if 0 <= sx_t < W_SCR and 0 <= sy_t < H_SCR:
                                if zbuf[sy_t][sx_t] < 5.0:
                                    chars[sy_t][sx_t] = "*" if tr <= 2 else "."
                                    colors[sy_t][sx_t] = (255, 190, 230)

                    for r_b in range(BANNER_H):
                        row_b = BANNER_ROWS[r_b]
                        for c_b, ch_b in enumerate(row_b):
                            if ch_b == " ":
                                continue
                            wave_off = int(round(math.sin(age * 8.0 + c_b * 0.22 + r_b * 0.3) * 1.0))
                            sx_b = bx0 + c_b
                            sy_b = by0 + r_b + wave_off
                            if not (0 <= sx_b < W_SCR and 0 <= sy_b < H_SCR):
                                continue

                            if age < 0.25:
                                r, g, b = 255, 248, 190
                            else:
                                grad = c_b / max(1, BANNER_W - 1)
                                wave_col = 0.5 + 0.5 * math.sin(age * 4.5 + grad * 4.0 + slot)
                                r = lerp(255, 120, grad * 0.65)
                                g = lerp(95, 225, wave_col)
                                b = lerp(185, 255, grad * 0.75)

                            chars[sy_b][sx_b] = ch_b
                            colors[sy_b][sx_b] = (
                                int(clamp(r * fade, 0, 255)),
                                int(clamp(g * fade, 0, 255)),
                                int(clamp(b * fade, 0, 255)),
                            )
                            zbuf[sy_b][sx_b] = 9.0

            # --- 4. СЕРДЕЧКО СО СТРЕЛОЙ (выплывает слева) ---
            if t_total >= T_ARROW_START:
                cat_elapsed = t_total - T_ARROW_START
                arrow_cycle = cat_elapsed % ARROW_PERIOD

                if arrow_cycle < T_ARROW_DUR:
                    if arrow_cycle < T_ARROW_SLIDE:
                        p = arrow_cycle / T_ARROW_SLIDE
                        ease = 1.0 - (1.0 - p) ** 3
                        # Небольшой bounce при остановке
                        if p > 0.85:
                            bounce = math.sin((p - 0.85) / 0.15 * math.pi) * 0.5
                            ease = min(1.0, ease + bounce * 0.03)
                    else:
                        ease = 1.0

                    # Финальная позиция — левая часть экрана
                    final_x = int(W_SCR * 0.10)
                    final_y = CY - ARROW_H // 2 - 3

                    # Выезд из-за левого края
                    cur_x_f = lerp(-ARROW_W - 2.0, final_x, ease)
                    # Плавное покачивание при движении
                    cur_x_f += math.sin(arrow_cycle * 3.0) * 0.8 * (1.0 - ease)

                    cur_y_f = final_y + math.sin(arrow_cycle * 2.5) * 1.0

                    # Затухание под конец
                    fade = 1.0
                    if arrow_cycle > T_ARROW_DUR - 1.0:
                        fade = clamp((T_ARROW_DUR - arrow_cycle) / 1.0, 0.0, 1.0)

                    abx = int(round(cur_x_f))
                    aby = int(round(cur_y_f))

                    # Шлейф искр при появлении
                    if arrow_cycle < T_ARROW_SLIDE + 0.3:
                        for tr in range(1, 4):
                            a_tr = arrow_cycle - tr * 0.08
                            if a_tr < 0:
                                continue
                            pt = clamp(a_tr / T_ARROW_SLIDE, 0.0, 1.0)
                            et = 1.0 - (1.0 - pt) ** 3
                            tx = lerp(-ARROW_W - 2.0, final_x, et)
                            for off_x in range(0, ARROW_W, 4):
                                for off_y in range(0, ARROW_H, 3):
                                    sx_t = int(round(tx)) + off_x
                                    sy_t = final_y + off_y
                                    if 0 <= sx_t < W_SCR and 0 <= sy_t < H_SCR:
                                        if zbuf[sy_t][sx_t] < 5.0:
                                            chars[sy_t][sx_t] = "*" if tr == 1 else "."
                                            colors[sy_t][sx_t] = (
                                                int(255 * fade * (0.8 - tr * 0.15)),
                                                int(180 * fade * (0.8 - tr * 0.15)),
                                                int(230 * fade * (0.8 - tr * 0.15)),
                                            )

                    for r_a in range(ARROW_H):
                        row_a = ARROW_HEART[r_a]
                        for c_a, ch_a in enumerate(row_a):
                            if ch_a == " " or ch_a == "\u2800":
                                continue
                            sx_a = abx + c_a
                            sy_a = aby + r_a
                            if not (0 <= sx_a < W_SCR and 0 <= sy_a < H_SCR):
                                continue
                            if zbuf[sy_a][sx_a] > 8.5:
                                continue

                            col_a = arrow_heart_color(ch_a, r_a, c_a, t_total, pulse)
                            if col_a is None:
                                continue
                            if fade < 1.0:
                                col_a = (
                                    int(col_a[0] * fade),
                                    int(col_a[1] * fade),
                                    int(col_a[2] * fade),
                                )
                            chars[sy_a][sx_a] = ch_a
                            colors[sy_a][sx_a] = col_a
                            zbuf[sy_a][sx_a] = 8.5

            # --- 5. КРЫЛАТОЕ СЕРДЕЧКО (летит вправо) ---
            if t_total >= T_WINGED_START:
                wing_elapsed = t_total - T_WINGED_START
                wing_cycle = wing_elapsed % WINGED_PERIOD

                if wing_cycle < T_WINGED_DUR:
                    p = wing_cycle / T_WINGED_DUR

                    # Полёт слева направо
                    start_x = -WINGED_W - 2.0
                    end_x = W_SCR + 2.0
                    cur_x_f = lerp(start_x, end_x, p)

                    # Плавное покачивание вверх-вниз (полёт)
                    base_y = CY - 10
                    wave_y = math.sin(wing_cycle * 3.5) * 3.0
                    cur_y_f = base_y + wave_y

                    # Лёгкий наклон / покачивание по X
                    cur_x_f += math.sin(wing_cycle * 2.0) * 1.5

                    wbx = int(round(cur_x_f))
                    wby = int(round(cur_y_f))

                    # Шлейф искр
                    for tr in range(1, 7):
                        t_back = wing_cycle - tr * 0.09
                        if t_back < 0:
                            continue
                        pb = t_back / T_WINGED_DUR
                        tx = lerp(start_x, end_x, pb)
                        ty = base_y + math.sin(t_back * 3.5) * 3.0
                        for off_x in range(0, WINGED_W, 3):
                            for off_y in range(0, WINGED_H, 2):
                                sx_t = int(round(tx)) + off_x
                                sy_t = int(round(ty)) + off_y
                                if 0 <= sx_t < W_SCR and 0 <= sy_t < H_SCR:
                                    if zbuf[sy_t][sx_t] < 9.1:
                                        chars[sy_t][sx_t] = "*" if tr <= 2 else "."
                                        tw = 1.0 - tr / 7.0
                                        colors[sy_t][sx_t] = (
                                            int(255 * tw),
                                            int(200 * tw),
                                            int(230 * tw),
                                        )
                                        zbuf[sy_t][sx_t] = 9.05

                    # Взмахи крыльев (лёгкая пульсация яркости)
                    flap = 0.7 + 0.3 * math.sin(wing_cycle * 9.0)

                    for r_w in range(WINGED_H):
                        row_w = WINGED_HEART[r_w]
                        for c_w, ch_w in enumerate(row_w):
                            if ch_w == " " or ch_w == "\u2800":
                                continue
                            sx_w = wbx + c_w
                            sy_w = wby + r_w
                            if not (0 <= sx_w < W_SCR and 0 <= sy_w < H_SCR):
                                continue

                            col_w = winged_heart_color(ch_w, r_w, c_w, t_total, pulse)
                            if col_w is None:
                                continue

                            # Взмах крыльев — модуляция яркости
                            col_w = (
                                int(clamp(col_w[0] * flap, 0, 255)),
                                int(clamp(col_w[1] * flap, 0, 255)),
                                int(clamp(col_w[2] * flap, 0, 255)),
                            )

                            chars[sy_w][sx_w] = ch_w
                            colors[sy_w][sx_w] = col_w
                            zbuf[sy_w][sx_w] = 9.2

            # --- 6. КОТ (новый ASCII-арт, с обработкой широких символов) ---
            if t_total >= T_CAT_START:
                cat_elapsed = t_total - T_CAT_START
                cat_cycle = cat_elapsed % CAT_PERIOD

                if cat_cycle < CAT_DUR:
                    cat_p = cat_cycle / CAT_DUR

                    # Справа налево через весь экран
                    cat_x_f = lerp(W_SCR + 2.0, -CAT2_VIS_W - 4.0, cat_p)
                    cat_x_f += math.cos(cat_cycle * 4.2) * 0.6

                    step_bob = math.sin(cat_cycle * 8.5) * 1.2

                    cat_bx = int(round(cat_x_f))
                    cat_y_base = H_SCR - CAT2_H - 1
                    cat_by = cat_y_base + int(round(step_bob))

                    # Отрисовка с учётом визуальной ширины
                    for r_c in range(CAT2_H):
                        row_c = CAT2_RAW[r_c]
                        sy_c = cat_by + r_c
                        if not (0 <= sy_c < H_SCR):
                            continue

                        x_vis = cat_bx
                        for ch_c in row_c:
                            w_ch = char_width(ch_c)

                            if ch_c not in (" ", "\u3000"):
                                if 0 <= x_vis < W_SCR:
                                    # Не перезаписываем, если клетка занята более приоритетным слоем
                                    if zbuf[sy_c][x_vis] <= 9.5:
                                        col_c = braille_cat_color(r_c, x_vis - cat_bx, t_total, pulse)
                                        chars[sy_c][x_vis] = ch_c
                                        colors[sy_c][x_vis] = col_c
                                        zbuf[sy_c][x_vis] = 9.5

                                # Для широких символов помечаем вторую клетку
                                if w_ch == 2:
                                    if 0 <= x_vis + 1 < W_SCR:
                                        chars[sy_c][x_vis + 1] = "\x00"
                                        if 0 <= x_vis + 1 < W_SCR:
                                            colors[sy_c][x_vis + 1] = (0, 0, 0)
                                        zbuf[sy_c][x_vis + 1] = 9.5

                            x_vis += w_ch

                    # Шлейф искр за котом
                    trail_x0 = cat_bx + CAT2_VIS_W + 1
                    for k in range(5):
                        tx = trail_x0 + k * 2
                        if not (0 <= tx < W_SCR):
                            continue
                        for ty_off in range(0, CAT2_H, 2):
                            ty = cat_by + ty_off
                            if not (0 <= ty < H_SCR):
                                continue
                            if chars[ty][tx] != " " and chars[ty][tx] != "\u2800":
                                continue
                            if zbuf[ty][tx] > 9.0:
                                continue
                            phase = t_total * 9.0 + k * 1.3 + ty_off * 0.7
                            if math.sin(phase) > 0.35:
                                chars[ty][tx] = "*" if k % 2 == 0 else "."
                                spark = 0.5 + 0.5 * math.sin(t_total * 7.0 + k)
                                colors[ty][tx] = (
                                    int(clamp(255 * spark, 0, 255)),
                                    int(clamp(140 * spark, 0, 255)),
                                    int(clamp(220 * spark, 0, 255)),
                                )

            # --- Вывод кадра ---
            out_parts = []
            for row in range(H_SCR):
                out_parts.append(f"\x1b[{row + 1};1H")
                last_col = None
                line = []
                for col in range(W_SCR):
                    ch = chars[row][col]
                    if ch == "\x00":
                        continue  # Сентинел широкого символа — пропускаем
                    if ch == " ":
                        line.append(" ")
                    else:
                        col_rgb = colors[row][col]
                        if col_rgb != last_col:
                            line.append(f"\x1b[38;2;{col_rgb[0]};{col_rgb[1]};{col_rgb[2]}m")
                            last_col = col_rgb
                        line.append(ch)
                line.append("\x1b[0m")
                out_parts.append("".join(line))

            sys.stdout.write("".join(out_parts))
            sys.stdout.flush()

            elapsed = time.perf_counter() - now
            sleep_time = 0.033 - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)

    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\x1b[0m\x1b[?25h\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()