#!/usr/bin/env python3
"""Draw Friday 4 December 2026 world news as one broadsheet image.

Deterministic, PIL only, no network, no timestamps. Run:
    python3 build_entry.py
Writes entry.png (1024x1024) next to this script.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
PAPER = (248, 243, 230)
INK = (20, 20, 20)
RED = (163, 22, 33)
NAVY = (29, 53, 87)
GOLD = (138, 109, 27)
GREEN = (45, 106, 79)
BROWN = (122, 74, 33)
SEA = (207, 224, 232)
LAND = (217, 201, 163)
LAND_LINE = (138, 122, 90)
RULE = (60, 60, 60)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt)


# ---------------------------------------------------------------- data
# (place, status, headline, body, source) for the numbered stories.
LEADS = [
    ("KYIV", "CONFIRMED",
     "Ballistic missiles hit Kyiv homes: 2 dead, 12 hurt",
     "Evening strikes wreck six homes in Dniprovskyi; an earlier drone "
     "hit injured 4.",
     "Kyiv Independent"),
    ("HORMUZ", "REPORTED",
     "IRGC claims 3 tankers hit mines in the strait",
     "Tehran says three tankers caught fire overnight; no ships named, "
     "unverified.",
     "IRNA / Reuters"),
    ("SAROV", "CONFIRMED",
     "Blast at nuclear arms centre kills 5",
     "Fire at the Sarov weapons research site, reported Friday; no "
     "radiation leaked.",
     "Russian officials / AP"),
]

REST = [
    ("WASHINGTON", "CONFIRMED",
     "US jobs: 6,000 lost in November",
     "Payrolls shrink vs +90,000 forecast; jobless rate 4.0%. (BLS)"),
    ("MARKETS", "CONFIRMED",
     "Nvidia slides 8%; Bitcoin sinks to $51,000",
     "Filing delayed; Bitcoin at lowest since 2024. (CoinDesk)"),
    ("PAPUA", "CONFIRMED",
     "Police say 62 killed in Papua unrest",
     "Riots after a student killing; 11,100 displaced, mostly civilians. (AP)"),
    ("SENEGAL", "REPORTED",
     "Boat toll still unclear; UN fears 100+ dead",
     "Migrant pirogue from Bargny lost at sea; 171 survived. (UN / BBC)"),
    ("GAZA", "CONFIRMED",
     "Gaza force could enter within 30 days",
     "Shorter timeline from Board of Peace chief; police training soon. (AP)"),
    ("JERUSALEM", "REPORTED",
     "Eisenkot: new government next week, no Netanyahu",
     "Opposition leader says he will unveil a coalition without the PM. (AP)"),
    ("WARSAW", "CONFIRMED",
     "Russia warns Poland over NATO intercept plan",
     "Moscow threatens 'symmetrical actions' over jets plan. (Reuters)"),
    ("SEOUL", "CONFIRMED",
     "Yoon's drone-case sentence cut to 23 years",
     "Court trims 30-year term over N. Korea drone flights. (Yonhap)"),
    ("CARACAS", "CONFIRMED",
     "Gonzalez returns after 27 months in exile",
     "Opposition leader lands in Caracas to crowds; Machado greets him. (AP)"),
    ("PARIS", "CONFIRMED",
     "Europe vows tougher clampdown on shadow fleet",
     "Paris conference targets tankers moving Russian oil past sanctions. (AP)"),
    ("BEIRUT", "CONFIRMED",
     "Hezbollah backers block Beirut roads",
     "Supporters protest over a weapons case as tensions rise. (AP)"),
]

ALSO = [
    ("MANILA", "Philippine VP testifies in impeachment trial", "REPORTED"),
    ("KHARTOUM", "Sudan accuses Ethiopia of backing rebels", "REPORTED"),
    ("BOUGAINVILLE", "Leaders say independence non-negotiable", "CONFIRMED"),
    ("CANBERRA", "Coal expansion approved amid record heatwave", "CONFIRMED"),
    ("HORN OF AFRICA", "Guterres: famine 'never inevitable'", "CONFIRMED"),
    ("WASHINGTON", "Trump signs permitting reform into law", "CONFIRMED"),
    ("ABU DHABI", "UAE quits Sudan Quad with immediate effect", "CONFIRMED"),
    ("FRANCE", "Poverty hits 20-year high: 5.6m people", "CONFIRMED"),
    ("MEXICO CITY", "Tech exports surge, central bank data show", "REPORTED"),
    ("HAVANA", "Cubans strip sunken cargo ship in crisis", "CONFIRMED"),
    ("CALIFORNIA", "Storm kills 3, floods Tijuana crossings", "CONFIRMED"),
]

KPIS = [
    ("2", "KILLED", "Kyiv evening strikes"),
    ("3 *", "TANKERS CLAIMED HIT", "Hormuz mines, IRGC claim"),
    ("5", "KILLED", "Sarov nuclear centre"),
    ("62", "KILLED", "Papua unrest, police say"),
    ("-6,000", "US JOBS", "November payrolls"),
]

REGIONS = [
    ("EUROPE", 5, NAVY),
    ("MIDDLE EAST", 5, RED),
    ("AMERICAS", 7, GOLD),
    ("ASIA-PACIFIC", 5, GREEN),
    ("AFRICA", 3, BROWN),
]

TIMELINE = [
    ("00:30", "Yoon cut to 23 yrs"),
    ("02:00", "Gonzalez returns"),
    ("09:39", "IRGC: 3 tankers hit"),
    ("13:30", "US jobs -6,000"),
    ("19:22", "Kyiv missiles"),
]

# Rough continent outlines as (lon, lat) polygons, equirectangular.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 70), (-85, 66),
     (-75, 62), (-60, 55), (-55, 47), (-65, 45), (-75, 40), (-80, 32),
     (-85, 28), (-90, 21), (-95, 18), (-105, 20), (-110, 23), (-117, 32),
     (-125, 40), (-125, 48), (-140, 60), (-155, 58), (-165, 60)],
    [(-80, 9), (-75, 11), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -52),
     (-73, -50), (-73, -37), (-70, -20), (-80, -5), (-81, 3)],
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (3, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 59), (30, 60), (28, 62), (24, 65),
     (18, 69), (12, 70), (5, 60), (5, 58), (8, 55), (10, 54), (0, 50),
     (-2, 43), (-9, 37)],
    [(-17, 15), (-17, 21), (-10, 31), (-5, 35), (10, 37), (11, 34),
     (20, 32), (30, 31), (32, 31), (35, 28), (37, 22), (40, 15), (43, 11),
     (48, 11), (51, 12), (46, 5), (40, -5), (40, -15), (36, -25), (32, -29),
     (28, -33), (20, -35), (17, -29), (14, -22), (12, -17), (13, -10),
     (9, 4), (-8, 5), (-13, 8), (-17, 12)],
    [(28, 62), (40, 68), (60, 69), (70, 72), (90, 75), (110, 74),
     (130, 72), (150, 70), (170, 67), (178, 65), (170, 60), (162, 56),
     (158, 52), (142, 50), (140, 40), (135, 35), (130, 33), (127, 35),
     (122, 38), (120, 32), (122, 28), (118, 25), (110, 20), (108, 10),
     (105, 9), (103, 2), (100, 8), (97, 15), (94, 17), (91, 22), (88, 22),
     (85, 19), (80, 13), (77, 8), (74, 20), (70, 23), (66, 25), (61, 25),
     (57, 26), (52, 27), (48, 30), (44, 29), (40, 31), (36, 36), (30, 36),
     (28, 41), (26, 45), (24, 50), (22, 55), (24, 60)],
    [(95, 5), (105, -2), (110, -6), (115, -8), (120, -10), (125, -9),
     (130, -4), (135, -3), (140, -8), (135, -2), (130, 0), (120, 1),
     (110, 2), (100, 4)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
     (136, -35), (140, -38), (146, -39), (150, -37), (153, -32), (153, -27),
     (150, -22), (146, -19), (142, -11), (137, -12), (132, -11), (126, -14),
     (122, -17), (118, -20)],
    [(-45, 60), (-40, 64), (-30, 68), (-22, 70), (-20, 74), (-30, 76),
     (-45, 76), (-55, 72), (-58, 66), (-52, 60)],
    [(167, -45), (170, -42), (174, -39), (177, -38), (174, -41), (170, -43)],
    [(44, -16), (47, -15), (50, -17), (49, -22), (45, -25), (43, -21)],
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53)],
]

# (story number, lon, lat) pins on the map. Kept sparse so pins do not
# collide on the flat schematic: Gaza, Warsaw, Khartoum and Canberra
# are omitted (their stories are numbered in the text instead).
PINS = [
    (1, 30.5, 50.5), (2, 56.0, 26.5), (3, 43.3, 54.9), (4, -77.0, 39.0),
    (6, 140.0, -4.0), (7, -17.0, 14.7), (11, 127.0, 37.5),
    (12, -66.9, 10.5), (13, 2.3, 48.9), (17, 155.0, -6.0),
    (23, -99.0, 19.4), (25, -120.0, 37.0),
]

DATE_CHECK = (
    "3 Dec: Kyiv mall strike killed 5; Kim ended his Beijing visit; Gaza "
    "500-troop plan announced; Nepal declared 3,915 flood missing dead. "
    "2 Dec: 24 killed across Ukraine. 30 Nov: Duterte ICC hearing began. "
    "The 224 Senegal toll is a 3 Dec local estimate, unconfirmed."
)
DATE_CHECK_TAIL = (
    "All 25 stories above happened, or were first reported, on "
    "Friday 4 December 2026."
)


def badge_w(draw, status):
    return int(text_w(draw, status, font(SANS_B, 10))) + 12


def badge(draw, x, y, status):
    """Small CONFIRMED (navy) / REPORTED (red) tag."""
    w = badge_w(draw, status)
    colour = NAVY if status == "CONFIRMED" else RED
    draw.rounded_rectangle([x, y, x + w, y + 14], radius=3, fill=colour)
    draw.text((x + 6, y + 2), status, font=font(SANS_B, 10),
              fill=(255, 255, 255))
    return w


def section_head(draw, x, y, label, right_note=None):
    draw.text((x, y), label, font=font(SANS_B, 13), fill=INK)
    if right_note:
        f = font(SANS, 11)
        draw.text((W - 22 - text_w(draw, right_note, f), y + 1),
                  right_note, font=f, fill=(90, 90, 90))
    draw.line([(x, y + 17), (W - 22, y + 17)], fill=RULE, width=1)
    return y + 22


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    L, R = 22, 1002
    CW = R - L  # 980

    # ---- masthead
    f_mast = font(SERIF, 54)
    t = "THE WORLD IN ONE DAY"
    d.text(((W - text_w(d, t, f_mast)) / 2, 6), t, font=f_mast, fill=INK)
    d.line([(L, 64), (R, 64)], fill=INK, width=2)
    d.line([(L, 68), (R, 68)], fill=INK, width=1)

    # ---- date line
    f_date = font(SERIF, 38)
    t = "FRIDAY 4 DECEMBER 2026"
    d.text(((W - text_w(d, t, f_date)) / 2, 74), t, font=f_date, fill=RED)
    f_sub = font(SERIF_R, 14)
    t = ("25 stories from 5 regions - every one happened, or was first "
         "reported, on this day")
    d.text(((W - text_w(d, t, f_sub)) / 2, 114), t, font=f_sub,
           fill=(70, 70, 70))

    # ---- KPI strip
    y0, y1 = 132, 186
    gap = 6
    bw = (CW - gap * 4) // 5
    for i, (num, label, sub) in enumerate(KPIS):
        x0 = L + i * (bw + gap)
        d.rectangle([x0, y0, x0 + bw, y1], outline=INK, width=1)
        d.text((x0 + 8, y0 + 2), num, font=font(SANS_B, 24),
               fill=RED if i in (0, 2, 3) else INK)
        d.text((x0 + 8, y0 + 29), label, font=font(SANS_B, 10), fill=INK)
        d.text((x0 + 8, y0 + 40), sub, font=font(SANS, 9), fill=(80, 80, 80))

    # ---- region bar
    y = 192
    f_rh = font(SANS_B, 11)
    label = "WHERE THE NEWS CAME FROM  -  "
    d.text((L, y + 2), label, font=f_rh, fill=INK)
    x = L + int(text_w(d, label, f_rh)) + 4
    total = sum(n for _, n, _ in REGIONS)
    bar_w = R - x
    bx = x
    for name, n, colour in REGIONS:
        seg = int(bar_w * n / total)
        d.rectangle([bx, y, bx + seg - 1, y + 18], fill=colour)
        f_seg = font(SANS_B, 11)
        txt = f"{name} {n}"
        d.text((bx + (seg - text_w(d, txt, f_seg)) / 2, y + 3),
               txt, font=f_seg, fill=(255, 255, 255))
        bx += seg

    # ---- timeline (event labels above the axis, staggered in two rows)
    y = section_head(d, L, 216, "THE DAY IN UTC")
    axis_y = 264
    ax0, ax1 = 60, 980
    f_ev = font(SANS_B, 10)
    for i, (clock, what) in enumerate(TIMELINE):
        hh, mm = int(clock[:2]), int(clock[3:])
        frac = (hh + mm / 60) / 24
        px = ax0 + (ax1 - ax0) * frac
        lab = f"{clock}  {what}"
        tw = text_w(d, lab, f_ev)
        lx = min(max(px - tw / 2, L), R - tw)
        ly = 237 if i % 2 == 0 else 249
        d.text((lx, ly), lab, font=f_ev, fill=INK)
    d.line([(ax0, axis_y), (ax1, axis_y)], fill=INK, width=2)
    f_tick = font(SANS, 10)
    for h in range(0, 25, 6):
        tx = ax0 + (ax1 - ax0) * h / 24
        d.line([(tx, axis_y - 3), (tx, axis_y + 3)], fill=INK, width=1)
        lab = f"{h:02d}:00 UTC" if h in (0, 24) else f"{h:02d}:00"
        d.text((tx - text_w(d, lab, f_tick) / 2, axis_y + 6),
               lab, font=f_tick, fill=(80, 80, 80))
    for clock, _what in TIMELINE:
        hh, mm = int(clock[:2]), int(clock[3:])
        frac = (hh + mm / 60) / 24
        px = ax0 + (ax1 - ax0) * frac
        d.ellipse([px - 5, axis_y - 5, px + 5, axis_y + 5], fill=RED,
                  outline=(255, 255, 255), width=1)

    # ---- map
    y = section_head(d, L, 284, "WHERE IT HAPPENED",
                     "Numbered pins mark the day's stories")
    mx0, my0, mx1, my1 = L, y, R, y + 50
    d.rectangle([mx0, my0, mx1, my1], fill=SEA, outline=INK, width=1)

    def project(lon, lat):
        px = mx0 + (lon + 180) / 360 * (mx1 - mx0)
        py = my0 + (75 - lat) / 130 * (my1 - my0)
        return px, py

    for poly in CONTINENTS:
        pts = [project(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    f_pin = font(SANS_B, 9)
    for num, lon, lat in PINS:
        px, py = project(lon, lat)
        r = 6.5
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                  outline=(255, 255, 255), width=1)
        s = str(num)
        d.text((px - text_w(d, s, f_pin) / 2, py - 6.5), s,
               font=f_pin, fill=(255, 255, 255))

    # ---- leads
    y = section_head(d, L, 360, "THE LEADS")
    ly0, ly1 = y, y + 100
    lw = (CW - 12) // 3
    for i, (place, status, head, body, src) in enumerate(LEADS):
        x0 = L + i * (lw + 6)
        d.rectangle([x0, ly0, x0 + lw, ly1], outline=INK, width=1)
        d.text((x0 + 8, ly0 + 6), f"{i + 1}  {place}",
               font=font(SANS_B, 12), fill=RED)
        badge(d, x0 + lw - 8 - badge_w(d, status), ly0 + 6, status)
        f_h = font(SANS_B, 16)
        lines = wrap(d, head, f_h, lw - 16)
        hy = ly0 + 24
        for ln in lines[:2]:
            d.text((x0 + 8, hy), ln, font=f_h, fill=INK)
            hy += 18
        f_b = font(SANS, 12)
        for ln in wrap(d, body, f_b, lw - 16)[:2]:
            d.text((x0 + 8, hy), ln, font=f_b, fill=(40, 40, 40))
            hy += 13
        d.text((x0 + 8, ly1 - 13), f"Source: {src}",
               font=font(SANS, 10), fill=(100, 100, 100))

    # ---- rest of the day
    y = section_head(d, L, 486, "THE REST OF THE DAY")
    col_w = (CW - 24) // 2
    row_h = 54
    for idx, (place, status, head, body) in enumerate(REST):
        col = 0 if idx < 6 else 1
        row = idx if idx < 6 else idx - 6
        x0 = L + col * (col_w + 24)
        ry = y + row * row_h
        d.text((x0, ry), f"{idx + 4}  {place}", font=font(SANS_B, 12),
               fill=RED)
        badge(d, x0 + col_w - badge_w(d, status), ry, status)
        d.text((x0, ry + 15), head, font=font(SANS_B, 14), fill=INK)
        f_b = font(SANS, 12)
        blines = wrap(d, body, f_b, col_w)
        d.text((x0, ry + 33), blines[0] if blines else "",
               font=f_b, fill=(40, 40, 40))
        if len(blines) > 1:
            d.text((x0, ry + 46), blines[1], font=f_b, fill=(40, 40, 40))

    # ---- also
    y = section_head(d, L, 836, "ALSO ON FRIDAY")
    f_a = font(SANS, 12)
    f_ab = font(SANS_B, 12)
    for idx, (place, what, status) in enumerate(ALSO):
        col = 0 if idx < 6 else 1
        row = idx if idx < 6 else idx - 6
        x0 = L + col * (col_w + 24)
        ay = y + row * 16
        d.text((x0, ay), str(idx + 15), font=f_ab, fill=RED)
        px = x0 + 22
        d.text((px, ay), f"{place} - ", font=f_ab, fill=INK)
        tx = px + text_w(d, f"{place} - ", f_ab)
        d.text((tx, ay), what, font=f_a, fill=(40, 40, 40))
        badge(d, x0 + col_w - badge_w(d, status), ay + 1, status)

    # ---- date check footer
    y = 960
    d.line([(L, y), (R, y)], fill=RED, width=2)
    d.text((L, y + 5), "DATE CHECK - NOT 4 DECEMBER, LEFT OUT ON PURPOSE",
           font=font(SANS_B, 11), fill=RED)
    f_db = font(SANS, 10)
    lines = wrap(d, DATE_CHECK, f_db, CW)
    by = y + 21
    for ln in lines[:3]:
        d.text((L, by), ln, font=f_db, fill=(50, 50, 50))
        by += 12
    d.text((L, by + 2), DATE_CHECK_TAIL, font=font(SANS_B, 10), fill=INK)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG")
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
