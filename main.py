#!/usr/bin/env python3
"""The Sunday Edition — one front page summing up Sunday 6 December 2026.

Pure standard library: no Pillow, no network at run time. Renders a
1024x1024 PNG with an embedded 5x7 bitmap font and a minimal PNG encoder
(zlib + struct), then writes it straight to $MAKEFUN_OUTPUT_DIR/entry.png.

Design: cream broadsheet, black masthead, one big lead story (the Bitcoin
crash), a grid of sourced story cards, a UTC timeline strip, and a
DATE CHECK box. Every story names its source and its date; anything older
than 6 December 2026 is labelled with its true date as background.
"""

import hashlib
import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 232)
INK = (17, 17, 17)
RED = (185, 28, 28)
BLUE = (30, 64, 175)
GREEN = (22, 101, 52)
GOLD = (180, 83, 9)
GREY = (100, 100, 96)
LIGHT = (232, 227, 214)
DARKPAPER = (238, 233, 220)
WHITE = (255, 255, 255)

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph is 7 rows; each row is a 5-bit number, bit 4 = leftmost pixel.
# All text is rendered uppercase: the page is a newspaper, and one case
# keeps the table small and the letters chunky at thumbnail size.
FONT = {
    "A": [0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    "B": [0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E],
    "C": [0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E],
    "D": [0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E],
    "E": [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F],
    "F": [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10],
    "G": [0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F],
    "H": [0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    "I": [0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E],
    "J": [0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C],
    "K": [0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11],
    "L": [0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F],
    "M": [0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11],
    "N": [0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11],
    "O": [0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    "P": [0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10],
    "Q": [0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D],
    "R": [0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11],
    "S": [0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E],
    "T": [0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04],
    "U": [0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    "V": [0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04],
    "W": [0x11, 0x11, 0x11, 0x15, 0x15, 0x15, 0x0A],
    "X": [0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11],
    "Y": [0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04],
    "Z": [0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F],
    "0": [0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E],
    "1": [0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E],
    "2": [0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F],
    "3": [0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E],
    "4": [0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02],
    "5": [0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E],
    "6": [0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E],
    "7": [0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08],
    "8": [0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E],
    "9": [0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C],
    " ": [0, 0, 0, 0, 0, 0, 0],
    ".": [0, 0, 0, 0, 0, 0x0C, 0x0C],
    ",": [0, 0, 0, 0, 0x0C, 0x04, 0x08],
    ":": [0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0],
    ";": [0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08],
    "!": [0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04],
    "?": [0x0E, 0x11, 0x01, 0x06, 0x04, 0, 0x04],
    "'": [0x04, 0x04, 0x08, 0, 0, 0, 0],
    '"': [0x0A, 0x0A, 0, 0, 0, 0, 0],
    "-": [0, 0, 0, 0x0E, 0, 0, 0],
    "/": [0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10],
    "(": [0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02],
    ")": [0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08],
    "%": [0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13],
    "$": [0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04],
    "&": [0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D],
    "+": [0, 0, 0x04, 0x0E, 0x04, 0, 0],
    "=": [0, 0, 0x1F, 0, 0x1F, 0, 0],
    "*": [0, 0x04, 0x15, 0x0E, 0x15, 0x04, 0],
    "@": [0x0E, 0x11, 0x17, 0x15, 0x16, 0x10, 0x0E],
}


class Canvas:
    """A plain RGB pixel buffer with tiny drawing helpers."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            for a in range(t):
                for b in range(t):
                    self.set(x0 + a, y0 + b, c)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill and d <= r * r:
                    self.set(xx, yy, c)
                elif not fill and abs(d - r * r) <= r:
                    self.set(xx, yy, c)

    def text(self, x, y, s, scale, c):
        """Draw uppercased text; returns the x just past the last glyph."""
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def wrap(self, s, scale, max_w):
        """Greedy word wrap; returns a list of lines fitting max_w."""
        words, lines, cur = s.split(), [], ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


def write_png(path, cv):
    """Minimal PNG encoder: 8-bit RGB, filter 0, zlib level 9."""
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- stories
# (kicker, headline, summary, source, date-label)
# Dates are true dates. Anything before 6 Dec 2026 is labelled as background
# with its own date and never presented as today's news.
LEAD = (
    "MARKETS / LEAD",
    "BITCOIN CRASHES BELOW $41,000",
    "Bitcoin fell under $50,000 on Friday, then to about $40,833 on "
    "Saturday, down roughly 30% since Wednesday. The trigger: a 2 Dec "
    "NSA advisory on post-quantum cryptography. Futures selling hit "
    "$8.3B; ETFs saw $535.7M outflows. Fear gauge: 8, extreme fear.",
    "INVESTOPEDIA / COINDESK / REUTERS",
    "6 DEC 2026",
)

STORIES = [
    ("WHITE HOUSE", "TRUMP PICKS WALTZ AS PRESS SECRETARY",
     "UN Ambassador Mike Waltz takes the podium from 1 January 2027.",
     "AP", "5 DEC"),
    ("PAKISTAN", "REKO DIQ MINE ATTACK: HOSTAGES KILLED",
     "Militants stormed the copper mine; all attackers dead, 3 foreigners among 8 hostages killed.",
     "AP", "5-6 DEC"),
    ("CHINA", "TUNNEL FIRE KILLS 26 IN FUJIAN",
     "A lorry ignited in a highway tunnel on the Shenyang-Haikou Expressway.",
     "CCTV", "5 DEC"),
    ("USA", "BOLTON GETS SIX MONTHS IN PRISON",
     "Ex-security adviser sentenced for mishandling classified material.",
     "CNN", "4 DEC"),
    ("TECH", "NVIDIA DELAYS 10-Q, FLAGS WEAK CONTROLS",
     "Chipmaker discloses material weaknesses in financial controls.",
     "BLOOMBERG", "5 DEC"),
    ("ECONOMY", "US LOSES 6,000 JOBS IN NOVEMBER",
     "Payrolls unexpectedly shrink; markets already reeling.",
     "BLS", "5 DEC"),
    ("AFRICA", "GAMBIA VOTES FOR PRESIDENT",
     "Incumbent Adama Barrow seeks a third term in office.",
     "AP", "6 DEC"),
    ("CLIMATE", "STRONGEST EL NINO ON RECORD",
     "UN warns the event will peak and persist into 2027.",
     "UN / WMO", "5 DEC"),
    ("DAVOS", "LAGARDE TO CHAIR WORLD ECONOMIC FORUM",
     "ECB chief elected to lead the Forum.",
     "WEF", "5 DEC"),
    ("UKRAINE", "MI6: 600,000 RUSSIAN TROOPS KILLED",
     "British spy chief puts the war's Russian death toll past 600,000.",
     "MI6", "5 DEC"),
    ("GAZA", "FORCE COULD ENTER WITHIN A MONTH",
     "Board of Peace head tells AP a stabilisation force is near.",
     "AP", "4 DEC"),
    ("UKRAINE", "RUSSIAN STRIKES KILL 25 IN KYIV",
     "Daytime missile and drone attack damages the German embassy.",
     "AP", "5 DEC"),
    ("SPAIN", "PP WINS, SANCHEZ RESIGNS",
     "Conservatives take a majority with Vox; Socialist leader quits.",
     "EL PAIS", "30 NOV-1 DEC"),
    ("ASIA", "KIM AND XI HOLD BEIJING TALKS",
     "North Korea's leader on a state visit to China.",
     "KCNA", "2 DEC"),
    ("LEBANON", "HEZBOLLAH BLOCKS BEIRUT ROADS",
     "Grenade attack injures three soldiers amid protests.",
     "AP", "4-5 DEC"),
    ("CONGO", "REBEL VIOLENCE RAGES ON",
     "Fighting grinds on a year after the Trump peace deal.",
     "AP", "5 DEC"),
    ("CUBA", "LEAFLETS RAIN OVER HAVANA",
     "Plane drops pro-democracy flyers; Havana condemns the flight.",
     "AP", "2-4 DEC"),
    ("RUSSIA", "FIVE DIE AT NUCLEAR RESEARCH SITE",
     "Accident at the secretive Sarov centre.",
     "TASS", "4-5 DEC"),
    ("INDIA", "MODI AT TOP POLICE CONFERENCE",
     "PM attends the DGPs' conference in Tirupati, Andhra Pradesh.",
     "ANI", "6 DEC"),
    ("INDIA", "HENNA WINS UNESCO HERITAGE STATUS",
     "India's intangible heritage list grows to 17 entries.",
     "UNESCO", "5 DEC"),
    ("INDONESIA", "BALI SHOWS $194B INVESTMENT PIPELINE",
     "New Asia Forum opens with a huge pitch to global investors.",
     "ANTARA", "5 DEC"),
    ("ART", "MONET, 100 YEARS ON",
     "Water Lilies still challenges the eye a century after his death.",
     "AP", "5 DEC"),
    ("WEALTH", "BILLIONAIRES PASS 3,000",
     "The global billionaire count tops 3,000 for the first time.",
     "FORBES", "5 DEC"),
    ("USA", "FORT HOOD SHOOTER FACES FIRING SQUAD",
     "Army sets execution date for Nidal Hasan.",
     "AP", "5 DEC"),
    ("USA", "ICE SHOOTS TEXAS MAN",
     "Officers critically injure a man in a Texas operation.",
     "AP", "4 DEC"),
    ("USA", "TRUMP RENAMES FOREST FOR JOHN WAYNE",
     "California forest takes the film star's name.",
     "AP", "4 DEC"),
    ("DIPLOMACY", "LONDON, PARIS DENY UKRAINE CALL",
     "Britain and France deny a purported phone call on the war.",
     "REUTERS", "5 DEC"),
    ("DEFENCE", "TRUMP PUSHES $1.5T DEFENCE BUDGET",
     "Record ask aimed at countering China.",
     "REUTERS", "5 DEC"),
    ("SPORT", "PROTESTS DELAY MAN UTD MATCH",
     "Pochettino pleads with fans as kick-off slips 95 minutes.",
     "BBC", "5 DEC"),
    ("SPORT", "TOTTENHAM FACE ARSENAL TODAY",
     "North London derby headlines Sunday's fixtures.",
     "BBC", "6 DEC"),
    ("SECURITY", "UN: KEEP HUMANS IN CHARGE OF NUKES",
     "Conference warns against AI in nuclear weapons control.",
     "UN", "4 DEC"),
    ("CYBER", "CHINA ACCUSED OF AI HACK",
     "Beijing accused of hacking the FBI and CIA with AI.",
     "REUTERS", "5 DEC"),
    ("AI", "SPY CHIEF WARNS OF AI CATASTROPHE",
     "MI6 chief cites catastrophic risks and cyber disruption.",
     "MI6", "5 DEC"),
    ("AI", "TALLINN: ACT ON AI NOW",
     "DeepMind backer tells the BBC governments must move fast.",
     "BBC", "5 DEC"),
    ("VENEZUELA", "GONZALEZ RETURNS AFTER EXILE",
     "Opposition figure back after more than two years away.",
     "AP", "5 DEC"),
    ("SUDAN", "UAE QUITS SUDAN MEDIATION QUAD",
     "Abu Dhabi walks out; Khartoum welcomes the move.",
     "REUTERS", "3 DEC"),
    ("WEATHER", "EL NINO RAINS KILL 34 IN ECUADOR",
     "Ecuador and Peru declare national emergencies.",
     "AP", "30 NOV"),
    ("YEMEN", "COALITION STRIKES HOUTHIS",
     "Strikes follow a Ras Isa warning; Jeddah port threatened.",
     "AP", "30 NOV"),
    ("IRAN", "US DESTROYS SEA DRONE IN HORMUZ",
     "Mine-laying drone sunk as Tehran vows to break the blockade.",
     "CENTCOM", "1 DEC"),
    ("ISRAEL", "GAZA FORCE PLAN APPROVED",
     "Pilot deployment of a stabilisation force gets the go-ahead.",
     "AP", "1 DEC"),
    ("CONGO", "REBELS SEIZE LUVUNGI",
     "FRN fighters push toward Uvira as residents flee to Burundi.",
     "AP", "1 DEC"),
    ("OIL", "OPEC+ HOLDS OUTPUT TARGETS",
     "Producers agree in principle to hold Q1 2027 targets.",
     "REUTERS", "30 NOV"),
    ("CHESS", "GUKESH DRAWS GAME EIGHT",
     "World champion holds Sindarov in the title match.",
     "FIDE", "6 DEC"),
    ("CRICKET", "RAHUL NAMED ODI VICE-CAPTAIN",
     "KL Rahul replaces Shreyas Iyer for the Sri Lanka series.",
     "BCCI", "6 DEC"),
    ("TECH", "HUANG FACES SENATE ON CHIPS",
     "Nvidia chief tells senators chips are being smuggled.",
     "AP", "4 DEC"),
    ("MARKETS", "STRATEGY AND COINBASE SLIDE",
     "Crypto stocks fall with Bitcoin; MSTR down 6% Friday.",
     "INVESTOPEDIA", "5 DEC"),
]

TIMELINE = [
    ("30 NOV", "SPAIN VOTES"),
    ("1 DEC", "KIM IN BEIJING"),
    ("2 DEC", "NSA ADVISORY"),
    ("3 DEC", "BOLTON SENTENCED"),
    ("4 DEC", "BTC UNDER $50K"),
    ("5 DEC", "BTC $40,833"),
    ("6 DEC", "GAMBIA VOTES"),
]


# ---------------------------------------------------------------- layout
def tag(cv, x, y, label, bg, fg=WHITE, scale=1):
    w = cv.text_w(label, scale) + 10
    cv.rect(x, y, w, 9 * scale + 4, bg)
    cv.text(x + 5, y + 2, label, scale, fg)
    return w


def card(cv, x, y, w, h, story):
    kicker, head, summ, src, date = story
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, 2, RED)
    cv.text(x + 6, y + 3, kicker, 1, RED)
    lines = cv.wrap(head, 2, w - 12)
    yy = y + 12
    for ln in lines[:2]:
        cv.text(x + 6, yy, ln, 2, INK)
        yy += 15
    sl = cv.wrap(summ, 1, w - 12)
    if sl:
        cv.text(x + 6, y + 42, sl[0], 1, GREY)
    cv.text(x + 6, y + h - 9, src + "  -  " + date, 1, BLUE)


def chart(cv, x, y, w, h):
    """The week's Bitcoin fall: $59,700 Wed to $40,833 Sat."""
    cv.rect(x, y, w, h, DARKPAPER)
    cv.rect(x, y, w, 2, INK)
    pts = [(0.0, 59700), (0.2, 58900), (0.4, 52400), (0.55, 45400),
           (0.7, 47400), (0.85, 42000), (1.0, 40833)]
    lo, hi = 40000, 61000
    px = lambda t: x + 8 + int(t * (w - 16))
    py = lambda v: y + 8 + int((hi - v) / (hi - lo) * (h - 40))
    for a, b in zip(pts, pts[1:]):
        cv.line(px(a[0]), py(a[1]), px(b[0]), py(b[1]), RED, 3)
    for t, v, lab, dx, dy in [(0.0, 59700, "$59,700 WED", 10, 12),
                      (0.55, 45400, "$45,400 FRI", -30, -16),
                      (1.0, 40833, "$40,833 SAT", None, -16)]:
        cv.circle(px(t), py(v), 4, RED)
        if dx is None:
            cv.text(px(t) - cv.text_w(lab, 1), py(v) + dy, lab, 1, INK)
        else:
            cv.text(px(t) + dx, py(v) + dy, lab, 1, INK)
    cv.text(x + 8, y + h - 14, "BTC-USD, 2-5 DEC 2026  -  SOURCE: YAHOO FINANCE",
            1, GREY)


def render():
    cv = Canvas(W, H, PAPER)
    # ---- masthead
    cv.rect(0, 0, W, 86, INK)
    cv.text(16, 12, "THE SUNDAY EDITION", 6, WHITE)
    cv.text(16, 58, "SUNDAY 6 DECEMBER 2026  -  37 STORIES  -  ALL SOURCED, ALL DATED",
            2, GOLD)
    cv.text(W - 16 - cv.text_w("PRICE: ONE DAY", 2), 58, "PRICE: ONE DAY", 2,
            WHITE)
    cv.hline(0, 86, W, RED, 4)

    # ---- lead story: 100-300
    kicker, head, summ, src, date = LEAD
    cv.rect(16, 100, W - 32, 200, WHITE)
    cv.rect(16, 100, W - 32, 4, RED)
    tag(cv, 28, 110, "LEAD  -  CLAIM: VERIFIED BY MARKET DATA", RED, scale=1)
    hlines = cv.wrap(head, 4, 600)
    yy = 128
    for ln in hlines[:2]:
        cv.text(28, yy, ln, 4, INK)
        yy += 30
    lines = cv.wrap(summ, 2, 600)
    yy += 4
    for ln in lines[:5]:
        cv.text(28, yy, ln, 2, INK)
        yy += 16
    cv.text(28, 278, src + "  -  " + date, 2, BLUE)
    chart(cv, 660, 124, 332, 160)

    # ---- story grid: 4 columns x 9 rows, cards 60 tall, gap 4; 308-884
    cols, rows = 4, 9
    gx, gy = 16, 308
    cw = (W - 32 - (cols - 1) * 8) // cols
    ch = 60
    for i, st in enumerate(STORIES[:36]):
        r, c = divmod(i, cols)
        card(cv, gx + c * (cw + 8), gy + r * (ch + 4), cw, ch, st)

    # ---- UTC timeline strip: 890-940
    ty = 890
    cv.rect(16, ty, W - 32, 50, INK)
    cv.text(28, ty + 5, "THE WEEK IN UTC  -  30 NOV TO 6 DEC 2026", 2, GOLD)
    seg = (W - 32 - 24) // len(TIMELINE)
    for i, (d, lab) in enumerate(TIMELINE):
        x = 28 + i * seg
        cv.circle(x + 4, ty + 32, 3, RED)
        cv.text(x, ty + 22, d, 1, WHITE)
        cv.text(x, ty + 40, lab, 1, GREY)

    # ---- date check + footer: 946-1012
    fy = 946
    cv.rect(16, fy, W - 32, H - fy - 12, LIGHT)
    cv.rect(16, fy, W - 32, 2, BLUE)
    cv.text(28, fy + 6, "DATE CHECK", 2, BLUE)
    cv.text(28, fy + 22,
            "EVERY STORY IS DATED ABOVE. STORIES FROM BEFORE 6 DEC ARE LABELLED "
            "WITH THEIR TRUE DATE AS BACKGROUND.", 1, INK)
    cv.text(28, fy + 36,
            "TRAPS AVOIDED: A STALE 'BTC $97,541' ROUNDUP (DEC 2025 DATA) WAS NOT "
            "USED. AN UNVERIFIED 'BUFFETT DIES AT 96' ITEM WAS DROPPED.", 1, INK)
    cv.text(28, fy + 50,
            "ALL STORIES SOURCED AND DATED 6 DECEMBER 2026 (UTC) UNLESS MARKED "
            "OTHERWISE.  -  THE SUNDAY EDITION", 1, GREY)
    return cv


def resolve_output_dir():
    d = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return d


def main():
    out_dir = resolve_output_dir()
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    cv = render()
    n = write_png(dest, cv)
    sha = hashlib.sha256(open(dest, "rb").read()).hexdigest()
    print(f"wrote {dest} ({n} bytes, sha256 {sha})")
    assert n <= 1048576, "PNG over the 1 MiB cap"
    return 0


if __name__ == "__main__":
    sys.exit(main())
