#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
field — one scalar field, many worlds.

Zero-dependency generative art that runs in your terminal.
Every mode is the same idea: a function f(x, y, t) -> [0, 1], painted
through one shared palette and rendered as truecolor half-blocks, so
each character carries two pixels.

    python field.py
    python field.py --mode fire --palette ember
    python field.py --frame 120 --size 76x18 --no-color

Controls:  n next mode · p palette · space pause · 1-7 mode · q quit
"""

from __future__ import annotations

import argparse
import math
import os
import random
import select
import sys
import time
from shutil import get_terminal_size

__version__ = "1.0.0"

DEFAULT_FPS = 24
FRAME_TIME = 1.0 / 60.0  # seconds per step used by the still renderer

ESC = "\x1b["
RESET = ESC + "0m"
DIM = ESC + "2m"
CLEAR = ESC + "2J"
HOME = ESC + "H"
HIDE = ESC + "?25l"
SHOW = ESC + "?25h"
ALT_ON = ESC + "?1049h"
ALT_OFF = ESC + "?1049l"


# --------------------------------------------------------------------------
# Palettes. Every field is normalized to [0, 1] and painted through one LUT,
# so colour is the only thing that changes between looks.
# --------------------------------------------------------------------------

PALETTES = {
    "ember": [
        (0.00, (0, 0, 0)),
        (0.25, (70, 8, 10)),
        (0.50, (190, 45, 10)),
        (0.75, (250, 150, 30)),
        (0.90, (255, 230, 140)),
        (1.00, (255, 255, 255)),
    ],
    "ocean": [
        (0.00, (2, 6, 23)),
        (0.30, (8, 47, 94)),
        (0.60, (10, 120, 150)),
        (0.85, (90, 220, 220)),
        (1.00, (235, 255, 255)),
    ],
    "neon": [
        (0.00, (6, 2, 20)),
        (0.28, (58, 12, 163)),
        (0.55, (190, 20, 150)),
        (0.78, (80, 210, 255)),
        (1.00, (245, 255, 255)),
    ],
    "sunset": [
        (0.00, (10, 4, 30)),
        (0.30, (80, 20, 90)),
        (0.58, (200, 50, 90)),
        (0.80, (250, 140, 60)),
        (1.00, (255, 240, 170)),
    ],
    "toxic": [
        (0.00, (0, 6, 2)),
        (0.30, (0, 60, 20)),
        (0.60, (40, 200, 60)),
        (0.85, (190, 255, 80)),
        (1.00, (250, 255, 230)),
    ],
    "mono": [
        (0.00, (0, 0, 0)),
        (0.50, (110, 110, 110)),
        (1.00, (255, 255, 255)),
    ],
}

PALETTE_NAMES = list(PALETTES)


def _lerp(a, b, f):
    return a + (b - a) * f


def make_lut(stops):
    """Expand palette stops into 256 RGB entries."""
    lut = []
    for i in range(256):
        u = i / 255.0
        seg, nxt = stops[0], stops[-1]
        for k in range(len(stops) - 1):
            if stops[k][0] <= u <= stops[k + 1][0]:
                seg, nxt = stops[k], stops[k + 1]
                break
        p0, c0 = seg
        p1, c1 = nxt
        f = 0.0 if p1 <= p0 else (u - p0) / (p1 - p0)
        lut.append(tuple(round(_lerp(c0[c], c1[c], f)) for c in range(3)))
    return lut


# --------------------------------------------------------------------------
# Fields. A field owns the whole frame: it returns h rows of w values in
# [0, 1]. Most are pure functions of (x, y, t); fire and life carry state.
# --------------------------------------------------------------------------


class Field:
    name = "field"
    about = ""

    def __init__(self, seed=0):
        self.seed = seed

    def frame(self, w, h, t):
        raise NotImplementedError

    def warm(self, steps, w, h, t0=0.0):
        """Advance stateful fields before a still render. No-op by default."""


class Plasma(Field):
    name = "plasma"
    about = "the classic interference of sines"

    def frame(self, w, h, t):
        sin, hypot = math.sin, math.hypot
        out = []
        for j in range(h):
            y = (j + 0.5) / h
            row = []
            for i in range(w):
                x = (i + 0.5) / w
                v = (
                    sin(x * 6.0 + t * 1.1)
                    + sin(y * 7.0 - t * 0.9)
                    + sin((x + y) * 8.0 + t * 0.6)
                    + sin(hypot(x - 0.5, y - 0.5) * 16.0 - t * 1.7)
                )
                value = 0.5 + v * 0.17
                row.append(0.0 if value < 0.0 else (1.0 if value > 1.0 else value))
            out.append(row)
        return out


class Ripples(Field):
    name = "ripples"
    about = "three drifting sources, one interference pattern"

    CENTERS = ((0.50, 0.50, 1.0), (0.15, 0.80, 0.8), (0.85, 0.25, 0.7))

    def frame(self, w, h, t):
        hypot, sin = math.hypot, math.sin
        out = []
        for j in range(h):
            y = (j + 0.5) / h
            row = []
            for i in range(w):
                x = (i + 0.5) / w
                v = 0.0
                for cx, cy, amp in self.CENTERS:
                    v += amp * sin(hypot(x - cx, y - cy) * 27.0 - t * 2.2)
                value = 0.5 + v * 0.2
                row.append(0.0 if value < 0.0 else (1.0 if value > 1.0 else value))
            out.append(row)
        return out


class Tunnel(Field):
    name = "tunnel"
    about = "an infinite corridor, courtesy of atan2"

    def frame(self, w, h, t):
        hypot, atan2, sin = math.hypot, math.atan2, math.sin
        out = []
        for j in range(h):
            y = (j + 0.5) / h - 0.5
            row = []
            for i in range(w):
                x = (i + 0.5) / w - 0.5
                r = hypot(x, y) + 0.02
                a = atan2(y, x)
                row.append(0.5 + 0.5 * sin(8.0 * a + 0.55 / r - t * 2.0))
            out.append(row)
        return out


class Mandelbrot(Field):
    name = "mandelbrot"
    about = "escape-time, breathing on the whole set"

    MAXIT = 90

    def frame(self, w, h, t):
        sqrt = math.sqrt
        cx = -0.6 + 0.04 * math.sin(t * 0.031)
        cy = 0.04 * math.cos(t * 0.027)
        span = 2.7 + 0.15 * math.sin(t * 0.017)
        out = []
        for j in range(h):
            im = cy + ((j + 0.5) / h - 0.5) * span
            row = []
            for i in range(w):
                re = cx + ((i + 0.5) / w - 0.5) * span
                zr = zi = 0.0
                k = 0
                while k < self.MAXIT:
                    zr2 = zr * zr
                    zi2 = zi * zi
                    if zr2 + zi2 > 4.0:
                        break
                    zi = 2.0 * zr * zi + im
                    zr = zr2 - zi2 + re
                    k += 1
                row.append(sqrt(k / self.MAXIT) if k < self.MAXIT else 0.0)
            out.append(row)
        return out


class Julia(Field):
    name = "julia"
    about = "c orbits a boundary point; its Julia set does the rest"

    MAXIT = 60

    def frame(self, w, h, t):
        sqrt, cos, sin = math.sqrt, math.cos, math.sin
        # Orbit c in a small circle near the boundary of the Mandelbrot set.
        cr = -0.400 + 0.030 * cos(t * 0.15)
        ci = 0.600 + 0.030 * sin(t * 0.15)
        span = 2.2
        out = []
        for j in range(h):
            zi0 = ((j + 0.5) / h - 0.5) * span
            row = []
            for i in range(w):
                zr = ((i + 0.5) / w - 0.5) * span
                zi = zi0
                k = 0
                while k < self.MAXIT:
                    zr2 = zr * zr
                    zi2 = zi * zi
                    if zr2 + zi2 > 4.0:
                        break
                    zi = 2.0 * zr * zi + ci
                    zr = zr2 - zi2 + cr
                    k += 1
                row.append(sqrt(k / self.MAXIT) if k < self.MAXIT else 0.0)
            out.append(row)
        return out


class Fire(Field):
    name = "fire"
    about = "a heat field that rises, cools, and never repeats"

    def __init__(self, seed=0):
        super().__init__(seed)
        self.rng = random.Random(seed)
        self.grid = None

    def frame(self, w, h, t):
        rng = self.rng
        if self.grid is None or len(self.grid) != h or len(self.grid[0]) != w:
            self.grid = [[0.0] * w for _ in range(h)]
        g = self.grid
        if h < 2:
            return g

        bottom = g[h - 1]
        for i in range(w):
            bottom[i] = 0.85 + rng.random() * 0.15

        # One constant total fade, so the flame fills the frame at any height.
        cool = 0.9 / (h - 1)

        # Fire rises: row y feeds row y-1. Walk upward so sources survive.
        for y in range(h - 1, 0, -1):
            src = g[y]
            dst = g[y - 1]
            left = src[0]
            for x in range(w):
                mid = src[x]
                right = src[x + 1] if x + 1 < w else mid
                v = (left + 2.0 * mid + right) * 0.25 - cool
                if rng.random() < 0.08:
                    v -= 0.18
                dst[x] = v if v > 0.0 else 0.0
                left = mid
        return g

    def warm(self, steps, w, h, t0=0.0):
        for _ in range(steps):
            self.frame(w, h, t0)


class Life(Field):
    name = "life"
    about = "Conway's rule, painted by the age of each cell"

    STEP_SECONDS = 0.12

    def __init__(self, seed=0):
        super().__init__(seed)
        self.rng = random.Random(seed)
        self.grid = None
        self.age = None
        self.last = None

    def _init(self, w, h):
        self.grid = [[self.rng.random() < 0.22 for _ in range(w)] for _ in range(h)]
        self.age = [[0] * w for _ in range(h)]

    def _step(self, w, h):
        g, age = self.grid, self.age
        nxt = [[False] * w for _ in range(h)]
        nage = [[0] * w for _ in range(h)]
        for y in range(h):
            row_m = g[(y - 1) % h]
            row = g[y]
            row_p = g[(y + 1) % h]
            out_row = nxt[y]
            out_age = nage[y]
            for x in range(w):
                xm = (x - 1) % w
                xp = (x + 1) % w
                n = (
                    row_m[xm] + row_m[x] + row_m[xp]
                    + row[xm] + row[xp]
                    + row_p[xm] + row_p[x] + row_p[xp]
                )
                if row[x]:
                    alive = n == 2 or n == 3
                else:
                    alive = n == 3
                out_row[x] = alive
                if alive:
                    out_age[x] = age[y][x] + 1 if row[x] else 1
        self.grid, self.age = nxt, nage

    def frame(self, w, h, t):
        if self.grid is None or len(self.grid) != h or len(self.grid[0]) != w:
            self._init(w, h)
            self.last = t
        if self.last is None or t - self.last >= self.STEP_SECONDS:
            self._step(w, h)
            self.last = t
        g, age = self.grid, self.age
        out = []
        for y in range(h):
            row_g, row_a = g[y], age[y]
            out.append([
                (0.3 + min(row_a[x], 8) * 0.0875) if row_g[x] else 0.0
                for x in range(w)
            ])
        return out

    def warm(self, steps, w, h, t0=0.0):
        if self.grid is None or len(self.grid) != h or len(self.grid[0]) != w:
            self._init(w, h)
        for _ in range(steps):
            self._step(w, h)


FIELDS = {
    "plasma": Plasma,
    "fire": Fire,
    "ripples": Ripples,
    "tunnel": Tunnel,
    "mandelbrot": Mandelbrot,
    "julia": Julia,
    "life": Life,
}
MODE_NAMES = list(FIELDS)


def make_field(name, seed=0):
    return FIELDS[name](seed)


# --------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------


class Renderer:
    RAMP = " .:-=+*#%@"

    def __init__(self, color=True):
        self.color = color
        self._pair = {}

    def _clamp_index(self, v):
        if v <= 0.0:
            return 0
        if v >= 1.0:
            return 255
        return int(v * 255.0)

    def art(self, grid, lut):
        h = len(grid)
        w = len(grid[0]) if h else 0
        lines = []
        if self.color:
            pair = self._pair
            for y in range(0, h - 1, 2):
                top = grid[y]
                bottom = grid[y + 1]
                parts = []
                for x in range(w):
                    key = (self._clamp_index(top[x]), self._clamp_index(bottom[x]))
                    s = pair.get(key)
                    if s is None:
                        tr, tg, tb = lut[key[0]]
                        br, bg, bb = lut[key[1]]
                        s = (
                            "%s38;2;%d;%d;%dm%s48;2;%d;%d;%dm▀"
                            % (ESC, tr, tg, tb, ESC, br, bg, bb)
                        )
                        pair[key] = s
                    parts.append(s)
                lines.append("".join(parts) + RESET)
        else:
            ramp = self.RAMP
            n = len(ramp) - 1
            for row in grid:
                chars = []
                for v in row:
                    i = int(v * n + 0.5)
                    if i < 0:
                        i = 0
                    elif i > n:
                        i = n
                    chars.append(ramp[i])
                lines.append("".join(chars))
        return "\n".join(lines)


# --------------------------------------------------------------------------
# Keyboard
# --------------------------------------------------------------------------


class Keys:
    def __init__(self):
        self.win = os.name == "nt"
        self.saved = None
        self.fd = None
        if not self.win and sys.stdin.isatty():
            import termios
            import tty

            self.fd = sys.stdin.fileno()
            self.saved = termios.tcgetattr(self.fd)
            tty.setcbreak(self.fd)

    def read(self):
        if self.win:
            import msvcrt

            out = []
            while msvcrt.kbhit():
                ch = msvcrt.getwch()
                if ch in ("\x00", "\xe0"):  # arrow / function key prefix
                    if msvcrt.kbhit():
                        msvcrt.getwch()
                    continue
                out.append(ch)
            return out

        out = []
        if self.fd is None:
            return out
        while select.select([sys.stdin], [], [], 0)[0]:
            ch = sys.stdin.read(1)
            if not ch:
                break
            out.append(ch)
        return out

    def restore(self):
        if self.saved is not None and self.fd is not None:
            import termios

            termios.tcsetattr(self.fd, termios.TCSADRAIN, self.saved)
            self.saved = None


# --------------------------------------------------------------------------
# App
# --------------------------------------------------------------------------


def parse_size(text):
    try:
        w, h = text.lower().split("x")
        w, h = int(w), int(h)
    except (ValueError, AttributeError):
        raise SystemExit("field: --size expects WxH, e.g. 76x18")
    return max(8, w), max(4, h)


class App:
    def __init__(self, args):
        self.args = args
        self.mode = args.mode
        self.palette = args.palette
        self.paused = False
        self.t = 0.0
        self.fps = float(args.fps)
        self.field = make_field(self.mode, args.seed)
        self.lut = make_lut(PALETTES[self.palette])
        self.color = (not args.no_color) and sys.stdout.isatty()
        self.renderer = Renderer(self.color)
        self.fixed_size = parse_size(args.size) if args.size else None
        self.first = True
        self.last_size = None
        self.last_art = None

    def _dims(self):
        if self.fixed_size:
            return self.fixed_size
        cols, lines = get_terminal_size((80, 24))
        return max(20, cols - 1), max(6, lines - 1)

    def _set_mode(self, name):
        if name == self.mode:
            return
        self.mode = name
        self.field = make_field(name, self.args.seed)
        self.t = 0.0
        self.last_art = None

    def _next_mode(self, step=1):
        i = (MODE_NAMES.index(self.mode) + step) % len(MODE_NAMES)
        self._set_mode(MODE_NAMES[i])

    def _next_palette(self):
        i = (PALETTE_NAMES.index(self.palette) + 1) % len(PALETTE_NAMES)
        self.palette = PALETTE_NAMES[i]
        self.lut = make_lut(PALETTES[self.palette])
        self.last_art = None

    def _status(self, w):
        left = " field · %s · %s " % (self.mode, self.palette)
        if self.paused:
            left += "· paused "
        right = "n next  p palette  space pause  q quit"
        line = "%s· %2d fps" % (left, int(self.fps))
        if w >= 72:
            pad = w - len(line) - len(right) - 2
            if pad > 0:
                line += " " * pad + right
        line = line[:w].ljust(w)
        return line if not self.color else DIM + line + RESET

    def run(self):
        keys = Keys()
        out = sys.stdout
        out.write(ALT_ON + HIDE + CLEAR)
        out.flush()
        prev = time.perf_counter()
        try:
            while True:
                start = time.perf_counter()
                for ch in keys.read():
                    if ch in ("q", "Q"):
                        return
                    if ch in ("n", "N"):
                        self._next_mode()
                    elif ch in ("p", "P"):
                        self._next_palette()
                    elif ch == " ":
                        self.paused = not self.paused
                    elif ch.isdigit() and 1 <= int(ch) <= len(MODE_NAMES):
                        self._set_mode(MODE_NAMES[int(ch) - 1])

                now = time.perf_counter()
                dt = now - prev
                prev = now
                if not self.paused:
                    self.t += min(dt, 0.25)

                w, h = self._dims()
                if (w, h) != self.last_size:
                    out.write(CLEAR)
                    self.last_size = (w, h)
                    self.last_art = None

                if self.paused and self.last_art is not None:
                    art = self.last_art
                else:
                    ph = h * 2 if self.color else h
                    grid = self.field.frame(w, ph, self.t)
                    art = self.renderer.art(grid, self.lut)
                    self.last_art = art

                if dt > 1e-6:
                    self.fps = self.fps * 0.9 + (1.0 / dt) * 0.1

                if self.first:
                    out.write(CLEAR)
                    self.first = False
                out.write(HOME + self._status(w) + "\n" + art)
                out.flush()

                delay = 1.0 / max(1, self.args.fps) - (time.perf_counter() - start)
                if delay > 0:
                    time.sleep(delay)
        finally:
            keys.restore()
            out.write(SHOW + ALT_OFF + RESET + "\n")
            out.flush()


def run_still(args):
    w, h = parse_size(args.size or "76x20")
    color = (not args.no_color) and sys.stdout.isatty()
    f = make_field(args.mode, args.seed)
    ph = h * 2 if color else h
    t = args.frame * FRAME_TIME
    if args.frame > 0:
        f.warm(args.frame, w, ph)
    grid = f.frame(w, ph, t)
    renderer = Renderer(color)
    sys.stdout.write(renderer.art(grid, make_lut(PALETTES[args.palette])) + "\n")


def print_list():
    sys.stdout.write("modes:\n")
    for name in MODE_NAMES:
        sys.stdout.write("  %-11s %s\n" % (name, FIELDS[name].about))
    sys.stdout.write("palettes:\n  " + "  ".join(PALETTE_NAMES) + "\n")


def build_parser():
    p = argparse.ArgumentParser(
        prog="field",
        description="field — one scalar field, many worlds. Terminal generative art.",
        epilog="Controls: n next · p palette · space pause · 1-7 mode · q quit",
    )
    p.add_argument("--mode", choices=MODE_NAMES, default="plasma", help="starting field")
    p.add_argument("--palette", choices=PALETTE_NAMES, default="ember", help="colour map")
    p.add_argument("--fps", type=int, default=DEFAULT_FPS, help="target frames per second (default 24)")
    p.add_argument("--size", metavar="WxH", help="art area in characters, e.g. 76x18")
    p.add_argument("--frame", type=int, metavar="N", help="render a single still after N steps, then exit")
    p.add_argument("--seed", type=int, default=7, help="seed for fire/life (default 7)")
    p.add_argument("--no-color", action="store_true", help="plain text, no ANSI colour")
    p.add_argument("--list", action="store_true", help="list fields and palettes")
    p.add_argument("--version", action="version", version="field " + __version__)
    return p


def main(argv=None):
    if os.name == "nt":
        os.system("")  # enable VT escape processing on Windows consoles
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

    args = build_parser().parse_args(argv)

    if args.list:
        print_list()
        return 0
    if args.frame is not None:
        run_still(args)
        return 0
    try:
        App(args).run()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
