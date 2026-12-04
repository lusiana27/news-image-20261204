#!/usr/bin/env python3
"""The World in One Page - Friday 4 December 2026.

Draws a 1024x1024 newspaper front page summing up 4 December 2026's
world news: 50 numbered, sourced stories, a UTC timeline, a numbered
world map, and a DATE CHECK footer. Standard library only, fully
deterministic (same bytes on every run), no network, no fonts.
Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
"""
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 243, 232)
INK = (26, 26, 26)
RED = (176, 30, 30)
BLUE = (30, 79, 138)
AMBER = (176, 120, 20)
GREEN = (34, 110, 60)
PURPLE = (104, 60, 150)
ORANGE = (196, 90, 20)
TEAL = (20, 120, 120)
DARKPURPLE = (70, 40, 110)
GREY = (90, 90, 90)
LIGHT = (232, 226, 210)
MIDGREY = (180, 174, 158)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

REGION_COLORS = {
    "EUROPE": BLUE, "MIDDLE EAST": AMBER, "AMERICAS": GREEN,
    "ASIA": PURPLE, "AFRICA": ORANGE, "OCEANIA": TEAL,
    "SPACE": DARKPURPLE, "GLOBAL": GREY,
}

# 5x7 bitmap font: each glyph is 7 rows, each row a 5-bit value.
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "a": (0x00, 0x00, 0x0E, 0x01, 0x0F, 0x11, 0x0F),
    "b": (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x1E),
    "c": (0x00, 0x00, 0x0E, 0x11, 0x10, 0x11, 0x0E),
    "d": (0x01, 0x01, 0x0F, 0x11, 0x11, 0x11, 0x0F),
    "e": (0x00, 0x00, 0x0E, 0x11, 0x1F, 0x10, 0x0E),
    "f": (0x06, 0x08, 0x1E, 0x08, 0x08, 0x08, 0x08),
    "g": (0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "h": (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x11),
    "i": (0x04, 0x00, 0x0C, 0x04, 0x04, 0x04, 0x0E),
    "j": (0x02, 0x00, 0x06, 0x02, 0x02, 0x12, 0x0C),
    "k": (0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12),
    "l": (0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "m": (0x00, 0x00, 0x1A, 0x15, 0x15, 0x15, 0x15),
    "n": (0x00, 0x00, 0x1E, 0x11, 0x11, 0x11, 0x11),
    "o": (0x00, 0x00, 0x0E, 0x11, 0x11, 0x11, 0x0E),
    "p": (0x00, 0x00, 0x1E, 0x11, 0x11, 0x1E, 0x10),
    "q": (0x00, 0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01),
    "r": (0x00, 0x00, 0x16, 0x19, 0x10, 0x10, 0x10),
    "s": (0x00, 0x00, 0x0F, 0x10, 0x0E, 0x01, 0x1E),
    "t": (0x08, 0x08, 0x1E, 0x08, 0x08, 0x09, 0x06),
    "u": (0x00, 0x00, 0x11, 0x11, 0x11, 0x13, 0x0D),
    "v": (0x00, 0x00, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "w": (0x00, 0x00, 0x11, 0x15, 0x15, 0x15, 0x0A),
    "x": (0x00, 0x00, 0x11, 0x0A, 0x04, 0x0A, 0x11),
    "y": (0x00, 0x00, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "z": (0x00, 0x00, 0x1F, 0x02, 0x04, 0x08, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    ",": (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    ":": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ";": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    '"': (0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00, 0x00),
    "-": (0x00, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x00),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "+": (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    "=": (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    "x": (0x00, 0x00, 0x11, 0x0A, 0x04, 0x0A, 0x11),
    "*": (0x00, 0x04, 0x15, 0x0E, 0x15, 0x04, 0x00),
    "#": (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    "@": (0x0E, 0x11, 0x17, 0x15, 0x16, 0x10, 0x0E),
    "[": (0x0E, 0x08, 0x08, 0x08, 0x08, 0x08, 0x0E),
    "]": (0x0E, 0x02, 0x02, 0x02, 0x02, 0x02, 0x0E),
    "_": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x1F),
    "~": (0x00, 0x00, 0x00, 0x0E, 0x15, 0x00, 0x00),
    "^": (0x04, 0x0A, 0x11, 0x00, 0x00, 0x00, 0x00),
    "|": (0x04, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "\\": (0x10, 0x10, 0x08, 0x04, 0x02, 0x01, 0x01),
    "<": (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    ">": (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    "~": (0x00, 0x00, 0x00, 0x0E, 0x15, 0x00, 0x00),
}
# Map lookalikes to plain ASCII glyphs.
FONT["\u2013"] = FONT["-"]
FONT["\u2014"] = FONT["-"]
FONT["\u2019"] = FONT["'"]
FONT["\u201c"] = FONT['"']
FONT["\u201d"] = FONT['"']
FONT["\u00b7"] = (0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C, 0x00)
FONT["\u00d7"] = FONT["x"]
FONT["\u2192"] = (0x00, 0x00, 0x04, 0x02, 0x1F, 0x02, 0x04)
FONT["\u00e9"] = FONT["e"]
FONT["\u00ed"] = FONT["i"]
FONT["\u00e1"] = FONT["a"]
FONT["\u010d"] = FONT["c"]
FONT["?"] = FONT["?"]


def text_width(s, scale=1):
    return len(s) * 6 * scale - scale


class Canvas:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.px = bytearray(PAPER * w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:(yy * self.w + x1) * 3] = bytes(c) * (x1 - x0)

    def rect_outline(self, x, y, w, h, c, t=1):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=False):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                d = dx * dx + dy * dy
                if fill:
                    if d <= r * r:
                        self.set(cx + dx, cy + dy, c)
                else:
                    if r * r - r <= d <= r * r + r:
                        self.set(cx + dx, cy + dy, c)

    def poly(self, pts, c):
        # Fill a polygon by scanline.
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self.set(x, y, c)

    def glyph(self, ch, x, y, c, scale=1):
        g = FONT.get(ch)
        if g is None:
            g = FONT["?"]
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    self.rect(x + col * scale, y + row * scale, scale, scale, c)

    def text(self, s, x, y, c=INK, scale=1):
        cx = x
        for ch in s:
            self.glyph(ch, cx, y, c, scale)
            cx += 6 * scale
        return cx

    def text_center(self, s, cx, y, c=INK, scale=1):
        self.text(s, cx - text_width(s, scale) // 2, y, c, scale)

    def wrap(self, s, width, scale=1):
        """Greedy word wrap to a pixel width; returns list of lines."""
        maxchars = max(1, width // (6 * scale))
        words = s.split(" ")
        lines, cur = [], ""
        for wd in words:
            if not cur:
                cur = wd
            elif len(cur) + 1 + len(wd) <= maxchars:
                cur += " " + wd
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        c += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return c

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# ---------------------------------------------------------------- stories
# (n, region, headline, detail, source, map x, map y) -- map grid 200x70,
# None = no pin. All 50 happened or were first reported on 4 Dec 2026.
STORIES = [
    (1, "MIDDLE EAST", "HOUTHI STRIKE KILLS SYRIA NAVY CHIEF",
     "Houthis hit a Saudi base; Syria's navy commander and 3 officers killed.",
     "AP", 152, 34),
    (2, "MIDDLE EAST", "BESSENT HAILS IRAN SANCTIONS DRIVE",
     "US hails 'greatest sanctions campaign ever'.",
     "Just Security", 148, 31),
    (3, "MIDDLE EAST", "IRAN HOSTS EURASIAN SUMMIT",
     "Tehran gathers neighbours to defy US sanctions.",
     "Just Security", None, None),
    (4, "MIDDLE EAST", "500 TROOPS FOR GAZA IN 60 DAYS",
     "International force of about 500 to deploy as a stabilisation force.",
     "Al Jazeera", 146, 27),
    (5, "AMERICAS", "IRAN HACKERS STOLE US INMATE DATA",
     "Handala Team used prison tablets to send bomb threats to jails.",
     "Reuters", None, None),
    (6, "EUROPE", "KREMLIN READS OUT FAKE MACRON CALL",
     "Bogus transcript of Burnham-Macron call denounced as fake by Paris and London.",
     "AP", 98, 15),
    (7, "EUROPE", "LAVROV: MACRON CALL TAPE IS REAL",
     "Russian FM says Moscow has 'every reason' to believe the recording authentic.",
     "Reuters", 140, 10),
    (8, "EUROPE", "8 KILLED IN RUSSIAN STRIKES ON KYIV",
     "Four die at a shopping centre as Russia hits schools, bridges and energy.",
     "Paris Times", 124, 15),
    (9, "EUROPE", "DRONE HITS GERMAN EMBASSY IN KYIV",
     "Berlin summons Russian envoy and pledges more IRIS-T missiles to Ukraine.",
     "Euronews", 109, 13),
    (10, "EUROPE", "FRANCE AND UK PUSH ON SHADOW FLEET",
     "Paris and London plan coordinated action against Russia's shadow fleet.",
     "Paris Times", None, None),
    (11, "EUROPE", "3 BRITONS CHARGED OVER ARMS PLANT PLOT",
     "Trio accused of trying to enter Sheffield Forgemasters steel plant.",
     "Just Security", None, None),
    (12, "EUROPE", "5 DEAD IN FIRE AT SAROV NUCLEAR CENTRE",
     "Fire during 'serious incident'; radiation levels normal, officials say.",
     "BBC", 145, 9),
    (13, "EUROPE", "PARIS SEEKS FREEDOM FOR 16,000 CIVILIANS",
     "Campaign for Ukrainians held by Russia.",
     "Paris Times", None, None),
    (14, "EUROPE", "EU CUTS ASYLUM PLEDGES TO 30,000",
     "Relocation pool of 30,000 or 600m euros for 2027, below the 35,000 plan.",
     "Euronews", 103, 11),
    (15, "EUROPE", "VUCIC PARTY BOYCOTTS SERBIA VOTE",
     "Ruling party pulls out; Student List leads polls.",
     "Euronews", 114, 19),
    (16, "EUROPE", "RUBIO: RUSSIA 'NOT SERIOUS' ON PEACE",
     "US Secretary of State tells NATO allies Moscow is not negotiating in good faith.",
     "WSJ", None, None),
    (17, "EUROPE", "MANCHESTER ARENA EVACUATED IN CS SCARE",
     "Co-op Live cleared after suspected CS spray; police investigate.",
     "BBC", 92, 7),
    (18, "EUROPE", "US 'CONCERNED' OVER BBC FEE PLAN",
     "Washington objects to extending the licence fee to streaming platforms.",
     "BBC", None, None),
    (19, "EUROPE", "ESTONIA TO BAR RUSSIAN PROPERTY BUYERS",
     "Ban on Russian and Belarusian purchases from 2027.",
     "Iqmia", None, None),
    (20, "EUROPE", "KYIV OPERA BASSIST KILLED IN STRIKE",
     "Oleksandr Melnyk dies as Russian attacks hit the capital.",
     "All Voices", 126, 16),
    (21, "AMERICAS", "GONZALEZ RETURNS TO VENEZUELA",
     "Exiled opposition leader lands after two years in Spain; crowds chant 'elections now'.",
     "BBC", 42, 40),
    (22, "AMERICAS", "TRUMP SIGNS PERMITTING OVERHAUL",
     "Bipartisan bill signed; president promotes Keystone XL at ceremony.",
     "All Voices", None, None),
    (23, "AMERICAS", "TRUMP DENIES PLAN TO REPLACE HEGSETH",
     "President rejects report he will swap his defence secretary.",
     "Iqmia", None, None),
    (24, "AMERICAS", "NYC TO BAN FAST E-BIKES",
     "New York moves after fatal crashes involving fast electric bikes.",
     "BBC", 37, 18),
    (25, "AMERICAS", "CARNEY DROPS 2030 CLIMATE TARGET",
     "Canada's PM abandons the target as his major projects bill advances.",
     "BBC", 30, 13),
    (26, "AMERICAS", "HUANG GRILLED OVER CHIP SMUGGLING",
     "Nvidia chief admits chips were smuggled to China in bruising Senate hearing.",
     "BBC", 32, 21),
    (27, "GLOBAL", "TECH GIANTS WARN AI THREATENS CODES",
     "OpenAI, Google, Apple and more urge faster encryption upgrades.",
     "Stockbiz", None, None),
    (28, "GLOBAL", "OPENAI MISSES Q4 REVENUE TARGETS",
     "WSJ report rattles AI trade; Nasdaq futures slide 2.3%.",
     "WSJ", None, None),
    (29, "GLOBAL", "ANTHROPIC JOINS NASDAQ-100",
     "AI firm fast-tracked into the index weeks after its market debut.",
     "Morningstar", None, None),
    (30, "GLOBAL", "BITCOIN SINKS TO 2-YEAR LOW",
     "Falls 3.7% to about $51,500 after a 9% overnight plunge.",
     "Reuters", None, None),
    (31, "GLOBAL", "ASIAN STOCKS WHIPSAW: KOSPI -5%",
     "Early rally reverses; Nikkei -2.7% as AI fears return.",
     "Reuters", None, None),
    (32, "GLOBAL", "OIL FALLS: BRENT $92, WTI $83.50",
     "Rising inventories and record US output outweigh Gulf risks.",
     "Reuters", None, None),
    (33, "ASIA", "INDIA'S RBI HIKES 50 BPS TO 6%",
     "Central bank lifts growth forecast to 7.5% for FY27.",
     "CoinEdition", 162, 36),
    (34, "GLOBAL", "GOLD DOWN TO $3,647; SILVER -5.4%",
     "Metals slide ahead of the US jobs report.",
     "NordFX", None, None),
    (35, "GLOBAL", "FED HIKE OF 25 BPS FULLY PRICED",
     "Markets lock in a quarter-point rise at the Dec 8-9 meeting.",
     "NordFX", None, None),
    (36, "ASIA", "JOSHUA WONG APPEALS 10-YEAR TERM",
     "Hong Kong activist challenges collusion sentence.",
     "Paris Times", 178, 33),
    (37, "ASIA", "MYANMAR STRIKE KILLS 23 AT WEDDING",
     "Airstrike hits civilians preparing a wedding.",
     "Paris Times", 170, 35),
    (38, "ASIA", "ABBY CHOI KILLER CONVICTED",
     "Ex-husband and in-laws found guilty of the influencer's murder.",
     "BBC", 183, 36),
    (39, "ASIA", "INDIA A WOMEN THRASH ENGLAND A",
     "94-run win in Pune T20; India post 217/8, England 123/9.",
     "Daily Dose", None, None),
    (40, "OCEANIA", "SCORCHERS WIN WBBL IN SUPER OVER",
     "Perth tie 199 with Brisbane Heat, then win the shootout.",
     "Daily Dose", 170, 55),
    (41, "ASIA", "ANDHRA REACH MAIDEN SMAT FINAL",
     "Beat Punjab by 5 wickets; face Baroda on Sunday.",
     "Cricbuzz", None, None),
    (42, "AMERICAS", "TIGER WOODS RETURNS AT HERO",
     "Back in competition at the Hero World Challenge.",
     "Iqmia", 38, 30),
    (43, "ASIA", "THAILAND BEAT MALDIVES BY 6 WICKETS",
     "Senamontree takes five in T20I series win.",
     "Sports Now", 172, 38),
    (44, "AFRICA", "200+ MIGRANTS MISSING OFF SENEGAL",
     "Bargny municipality says boat crossings turn deadly.",
     "Paris Times", 86, 36),
    (45, "AFRICA", "TIKTOK PULLS MIGRATION CONTENT",
     "Platform acts after Senegal police say it fuels deadly crossings.",
     "Reuters", None, None),
    (46, "AFRICA", "YOUNG AFRICANS STAYING HOME",
     "Study: youth less likely to emigrate, more likely to return.",
     "Iqmia", 104, 44),
    (47, "SPACE", "GAIA MAPS THE MILKY WAY IN DETAIL",
     "Europe's telescope produces its most detailed map yet.",
     "BBC", None, None),
    (48, "SPACE", "GAIA FINDS 23 DORMANT BLACK HOLES",
     "Plus thousands of exoplanet candidates in new data.",
     "Iqmia", None, None),
    (49, "EUROPE", "EU HEAT COST $112BN, DOUBLE LAST YEAR",
     "Extreme summer weather bill doubles year on year.",
     "Iqmia", None, None),
    (50, "GLOBAL", "BILLIONAIRES HIT RECORD HIGH",
     "Banking giant counts more billionaires than ever.",
     "BBC", None, None),
]

HEROES = [1, 6, 21, 26]
SMALL = [2, 3, 4, 7, 8, 9, 14, 15, 22, 30, 31, 33]
BRIEFS = [n for (n, *_r) in STORIES if n not in HEROES and n not in SMALL]

TIMELINE = [
    ("00:30", "Sarov nuclear centre fire kills 5 (#12)"),
    ("06:29", "Gonzalez lands in Venezuela (#21)"),
    ("09:30", "RBI hikes 50 bps; EU cuts asylum pledges (#33/#14)"),
    ("12:00", "Huang grilled in Senate (#26)"),
    ("15:30", "US jobs data due; Kospi -5%, Nikkei -2.7% (#31)"),
    ("19:00", "Gaza force: 500 troops in 60 days (#4)"),
]

DATE_CHECK = [
    "US jobs report (Nov payrolls) - due 5 Dec, not out yet; only the wait is news.",
    "Serbia presidential election - 27 Dec; only today's boycott is news.",
    "Syed Mushtaq Ali final - 6 Dec; only today's semi-final is news.",
    "Gaza deployment - within 60 days; the announcement is news, not the arrival.",
]

# Simplified continent outlines on a 200x70 grid.
CONTINENTS = [
    [(6, 10), (16, 6), (30, 4), (44, 6), (54, 10), (58, 16), (52, 22), (46, 26), (44, 32), (38, 38), (30, 36), (24, 30), (16, 26), (8, 20)],
    [(56, 2), (64, 2), (66, 7), (58, 8)],
    [(40, 40), (50, 38), (58, 44), (56, 54), (48, 64), (42, 60), (38, 50)],
    [(92, 10), (96, 8), (97, 13), (93, 14)],
    [(94, 10), (100, 4), (108, 2), (116, 5), (124, 9), (122, 15), (112, 19), (104, 20), (96, 16)],
    [(98, 28), (112, 26), (126, 30), (134, 38), (130, 50), (120, 58), (108, 56), (100, 44), (96, 34)],
    [(128, 6), (150, 4), (172, 6), (190, 10), (194, 18), (188, 28), (176, 34), (164, 36), (152, 32), (138, 26), (130, 16), (126, 10)],
    [(158, 34), (166, 32), (164, 42), (156, 40)],
    [(170, 36), (178, 34), (180, 42), (172, 44)],
    [(168, 44), (176, 42), (178, 48), (170, 50)],
    [(162, 50), (182, 48), (190, 54), (184, 60), (168, 60)],
]

# ---------------------------------------------------------------- drawing
def by_num(n):
    for s in STORIES:
        if s[0] == n:
            return s
    raise KeyError(n)


def region_counts():
    counts = {}
    for s in STORIES:
        counts[s[1]] = counts.get(s[1], 0) + 1
    return counts


def draw_masthead(cv):
    cv.rect(0, 0, W, 6, RED)
    cv.text_center("THE WORLD IN ONE PAGE", 512, 14, INK, 4)
    cv.text_center("FRIDAY 4 DECEMBER 2026", 512, 48, RED, 2)
    cv.text_center("50 STORIES  -  8 REGIONS  -  UTC TIMELINE  -  DATE CHECK  -  ALL SOURCED",
                   512, 70, INK, 1)
    counts = region_counts()
    parts = []
    for r in ["EUROPE", "MIDDLE EAST", "AMERICAS", "ASIA", "AFRICA", "OCEANIA", "SPACE", "GLOBAL"]:
        parts.append("%s %d" % (r, counts.get(r, 0)))
    line = "  -  ".join(parts)
    cv.text_center(line, 512, 82, GREY, 1)
    cv.hline(8, 96, 1008, INK, 2)


def draw_timeline(cv):
    slot_w = 168
    for i, (t, ev) in enumerate(TIMELINE):
        x = 8 + i * slot_w
        if i:
            cv.vline(x - 4, 104, 34, MIDGREY, 1)
        cv.text(t, x, 104, RED, 1)
        for j, ln in enumerate(cv.wrap(ev, slot_w - 8, 1)[:2]):
            cv.text(ln, x, 114 + j * 9, INK, 1)
    cv.hline(8, 140, 1008, INK, 1)


def hero_scene(cv, n, x, y, w, h):
    if n == 1:
        cv.rect(x, y, w, h, (40, 48, 66))
        cv.circle(x + w - 40, y + 22, 12, (230, 170, 60), fill=True)
        cv.rect(x, y + h - 26, w, 26, (20, 22, 30))
        for bx, bw, bh in [(10, 30, 34), (48, 22, 48), (78, 34, 28), (120, 26, 40), (156, 30, 30), (196, 22, 44)]:
            cv.rect(x + bx, y + h - bh, bw, bh, (10, 12, 18))
        cx, cy = x + 110, y + 34
        for ang in range(0, 360, 30):
            import math
            r = 26
            x2 = cx + int(r * math.cos(math.radians(ang)))
            y2 = cy + int(r * math.sin(math.radians(ang)))
            cv.line(cx, cy, x2, y2, (255, 200, 40))
        cv.circle(cx, cy, 10, (255, 120, 20), fill=True)
        cv.circle(cx, cy, 5, (255, 220, 80), fill=True)
        cv.circle(x + 40, y + 16, 8, (140, 140, 140), fill=True)
        cv.circle(x + 190, y + 12, 6, (160, 160, 160), fill=True)
    elif n == 6:
        cv.rect(x, y, w, h, (232, 226, 210))
        cv.rect(x + 18, y + 10, 80, 56, WHITE)
        cv.rect_outline(x + 18, y + 10, 80, 56, INK, 1)
        for j in range(4):
            cv.rect(x + 26, y + 18 + j * 11, 64 - j * 8, 5, MIDGREY)
        cv.rect(x + 130, y + 16, 80, 50, WHITE)
        cv.rect_outline(x + 130, y + 16, 80, 50, INK, 1)
        for j in range(3):
            cv.rect(x + 138, y + 24 + j * 11, 64 - j * 10, 5, MIDGREY)
        cv.rect_outline(x + 62, y + 52, 120, 22, RED, 2)
        cv.text_center("FAKE", x + 122, y + 55, RED, 2)
    elif n == 21:
        cv.rect(x, y, w, h, (168, 205, 235))
        cv.circle(x + 200, y + 16, 10, (255, 220, 90), fill=True)
        cv.rect(x + 30, y + 30, 130, 14, WHITE)
        cv.poly([(x + 160, y + 30), (x + 195, y + 33), (x + 160, y + 44)], WHITE)
        cv.poly([(x + 70, y + 30), (x + 95, y + 10), (x + 115, y + 30)], WHITE)
        cv.poly([(x + 135, y + 30), (x + 150, y + 14), (x + 160, y + 30)], WHITE)
        cv.rect(x + 30, y + 30, 130, 14, WHITE)
        cv.rect(x + 8, y + 58, 90, 8, (255, 205, 0))
        cv.rect(x + 8, y + 66, 90, 8, (0, 60, 160))
        cv.rect(x + 8, y + 74, 90, 8, (200, 30, 30))
        for i in range(24):
            hx = x + 120 + (i % 8) * 14
            hy = y + 56 + (i // 8) * 9
            cv.circle(hx, hy, 3, INK, fill=True)
    else:  # n == 26
        cv.rect(x, y, w, h, (30, 34, 48))
        for i in range(3):
            cx = x + 40 + i * 70
            cv.rect(cx, y + 12, 18, 58, (210, 205, 190))
            cv.rect(cx - 4, y + 8, 26, 6, (210, 205, 190))
            cv.rect(cx - 4, y + 68, 26, 6, (210, 205, 190))
        cv.rect(x + 96, y + 26, 52, 52, (16, 18, 26))
        cv.rect_outline(x + 96, y + 26, 52, 52, (210, 180, 60), 2)
        cv.rect(x + 112, y + 42, 20, 20, (210, 180, 60))
        for k in range(4):
            cv.rect(x + 100 + k * 12, y + 18, 6, 6, (210, 180, 60))
            cv.rect(x + 100 + k * 12, y + 80, 6, 6, (210, 180, 60))
        cv.rect(x + 176, y + 56, 40, 8, (150, 100, 50))
        cv.line(x + 196, y + 56, x + 196, y + 34, (150, 100, 50))


def draw_hero(cv, n, x, y, w, h):
    s = by_num(n)
    _, region, head, detail, src, _, _ = s
    col = REGION_COLORS[region]
    cv.rect_outline(x, y, w, h, INK, 1)
    cv.rect(x, y, w, 5, col)
    hero_scene(cv, n, x + 1, y + 6, w - 2, 82)
    cv.text(str(n), x + 6, y + 10, WHITE, 1)
    lines = cv.wrap(head, w - 12, 2)
    yy = y + 94
    for ln in lines[:3]:
        cv.text(ln, x + 6, yy, INK, 2)
        yy += 15
    for ln in cv.wrap(detail, w - 12, 1)[:3]:
        cv.text(ln, x + 6, yy, INK, 1)
        yy += 9
    cv.text(region + "  -  " + src, x + 6, y + h - 12, col, 1)


def draw_small(cv, n, x, y, w, h):
    s = by_num(n)
    _, region, head, detail, src, _, _ = s
    col = REGION_COLORS[region]
    cv.rect_outline(x, y, w, h, MIDGREY, 1)
    cv.rect(x, y, 22, 14, col)
    cv.text(str(n), x + 2, y + 3, WHITE, 1)
    cv.text(region, x + 26, y + 3, col, 1)
    yy = y + 18
    for ln in cv.wrap(head, w - 10, 1)[:3]:
        cv.text(ln, x + 5, yy, INK, 1)
        yy += 9
    for ln in cv.wrap(detail, w - 10, 1)[:2]:
        cv.text(ln, x + 5, yy, GREY, 1)
        yy += 9
    cv.text(src, x + 5, y + h - 11, col, 1)


def draw_map(cv):
    cv.text("WHERE IT HAPPENED  -  25 STORIES PINNED", 8, 522, RED, 1)
    mx0, my0, mw, mh = 8, 538, 1008, 158
    cv.rect(mx0, my0, mw, mh, (178, 210, 232))
    for gx in range(25, 200, 25):
        cv.vline(mx0 + int(gx * mw / 200.0), my0, mh, (200, 224, 240), 1)
    for gy in range(14, 70, 14):
        cv.hline(mx0, my0 + int(gy * mh / 70.0), mw, (200, 224, 240), 1)
    cv.rect_outline(mx0, my0, mw, mh, INK, 1)
    sx = mw / 200.0
    sy = mh / 70.0

    def px(gx):
        return mx0 + int(gx * sx)

    def py(gy):
        return my0 + int(gy * sy)

    for poly in CONTINENTS:
        cv.poly([(px(a), py(b)) for a, b in poly], (226, 214, 180))
        for i in range(len(poly)):
            x0, y0 = poly[i]
            x1, y1 = poly[(i + 1) % len(poly)]
            cv.line(px(x0), py(y0), px(x1), py(y1), (120, 108, 84))
    pinned = [s for s in STORIES if s[5] is not None]
    for s in pinned:
        n, region = s[0], s[1]
        col = REGION_COLORS[region]
        cx, cy = px(s[5]), py(s[6])
        cv.circle(cx, cy, 7, col, fill=True)
        cv.circle(cx, cy, 7, INK, fill=False)
        num = str(n)
        cv.text(num, cx - text_width(num, 1) // 2, cy - 3, WHITE, 1)
    cv.text("ORBIT: GAIA MAPS THE MILKY WAY (#47, #48)", mx0 + 8, my0 + mh - 14, DARKPURPLE, 1)


def draw_briefs(cv):
    cv.text("THE REST OF THE DAY  -  BRIEFS", 8, 706, RED, 1)
    cv.hline(8, 718, 1008, INK, 1)
    cols = [BRIEFS[:17], BRIEFS[17:]]
    for ci, col in enumerate(cols):
        x = 8 + ci * 508
        for ri, n in enumerate(col):
            s = by_num(n)
            _, region, head, _, src, _, _ = s
            yy = 726 + ri * 13
            cv.text(str(n) + ".", x, yy, REGION_COLORS[region], 1)
            line = head + "  (" + src + ")"
            maxw = 500 - text_width(str(n) + ". ", 1) - 4
            while text_width(line, 1) > maxw and len(line) > 10:
                line = line[:-1]
            if text_width(line, 1) > maxw:
                line = line[:len(line) - 3] + "..."
            cv.text(line, x + text_width(str(n) + ". ", 1), yy, INK, 1)


def draw_footer(cv):
    y = 946
    cv.rect_outline(8, y, 1008, 62, RED, 2)
    cv.text("DATE CHECK  -  WHAT WE LEFT OUT ON PURPOSE", 16, y + 6, RED, 1)
    for i, ln in enumerate(DATE_CHECK):
        cv.text("- " + ln, 16, y + 18 + i * 10, INK, 1)
    cv.text_center("50 STORIES  -  ALL HAPPENED OR FIRST REPORTED FRIDAY 4 DECEMBER 2026",
                   512, 1014, GREY, 1)


def main():
    cv = Canvas()
    draw_masthead(cv)
    draw_timeline(cv)
    for i, n in enumerate(HEROES):
        draw_hero(cv, n, 8 + i * 252, 146, 244, 196)
    for i, n in enumerate(SMALL):
        col, row = i % 6, i // 6
        draw_small(cv, n, 8 + col * 168, 348 + row * 88, 164, 84)
    draw_map(cv)
    draw_briefs(cv)
    draw_footer(cv)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = write_png(cv, path)
    print("wrote %s %d bytes" % (path, size))


if __name__ == "__main__":
    main()
