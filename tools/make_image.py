#!/usr/bin/env python3
"""Draw the 28 November 2026 world-news front page, v1 (1024x1024 PNG).

Pure Pillow, no network, deterministic output. 40 stories, 10 regions,
13 main stories in 13 distinct fields, 4-tier HOW SURE, DATE CHECK with
earlier-day AND future-day exclusions, UTC timeline, numbers band.

Every story was checked to have happened or been first reported on
Saturday 28 November 2026 (UTC). Stories that belong to 26-27 Nov
(EU summit no deal, Germany budget, S&P France outlook, NZ hung count,
US tanker seizure, Iran tanker claim, MSF Gaza strike, Kuwait attack,
Jazan strike, ECB de Cos, Nvidia pause, Merkury sinking, Steelers 27-5,
Trabuco named) are named in DATE CHECK and left out; so are things
not yet happened on the 28th (Spain vote, OPEC+ meeting, Chess Game 5).

Layout follows the five-day champion template (22-26 Nov winners):
big date + subtitle, top bar, region chips, UTC timeline, 13 main
cards (3 big + 10 small) with vector scenes and number badges,
ALSO list, numbers band, DATE CHECK footer. Fonts kept large after
the 27 Nov judge feedback (small text dissolved at thumbnail size);
small-card bodies are fitted to one line with an ellipsis rather
than cut off mid-word; the world map stays out (unreadable at 300px).

Run:  python3 tools/make_image.py  ->  entry.png (next to this file's parent)
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)   # warm off-white
INK = (24, 24, 22)
DARK = (31, 42, 56)       # deep navy for masthead band
TEAL = (13, 84, 84)
RED = (178, 34, 34)
GOLD = (176, 124, 24)
GREY = (96, 96, 92)
LIGHT = (233, 227, 214)
CARD = (255, 253, 247)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


F = {
    "brand": font(SANS_B, 15),
    "sub": font(SERIF, 18),
    "bar": font(SANS_B, 15),
    "chip": font(SANS_B, 12),
    "tl_time": font(SANS_B, 12),
    "tl_text": font(SANS, 11),
    "place": font(SANS_B, 12),
    "badge": font(SANS_B, 10),
    "num": font(SERIF_B, 28),
    "title_big": font(SANS_B, 19),
    "title": font(SANS_B, 17),
    "body": font(SANS, 13),
    "src": font(SANS, 10),
    "also_h": font(SANS_B, 13),
    "also": font(SANS, 12),
    "also_n": font(SANS_B, 12),
    "stat_l": font(SANS, 10),
    "foot_h": font(SANS_B, 12),
    "foot": font(SANS, 10),
    "foot_b": font(SANS_B, 10),
}


def wrap(draw, text, fnt, width):
    """Greedy word wrap to pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_one_line(draw, text, fnt, width):
    """Truncate text with an ellipsis so it fits one line of `width` px.
    Character-level cut; a 1-2 letter stub of a cut word is dropped."""
    if draw.textlength(text, font=fnt) <= width:
        return text
    while text and draw.textlength(text + "…", font=fnt) > width:
        text = text[:-1]
    text = text.rstrip()
    if " " in text:
        head, tail = text.rsplit(" ", 1)
        if len(tail) <= 2 and draw.textlength(head + "…", font=fnt) <= width:
            text = head
    return text + "…"


def draw_text(draw, xy, text, fnt, fill=INK, anchor="la"):
    draw.text(xy, text, font=fnt, fill=fill, anchor=anchor)


# ---------------------------------------------------------------- stories
# (n, place, field, badge, title, body, source, status, scene)
# All verified 28 Nov 2026 (UTC) first reports; see module docstring.
MAIN = [
    (1, "TAIPEI", "ELECTIONS", "7.43M YES",
     "Taiwan votes: KMT 11, DPP 10; nuclear power back",
     "Referendum passes 7.43m to 4.56m; DPP flips Taichung and five more seats.",
     "Central Election Commission", "OFFICIAL", "ballot"),
    (2, "MELBOURNE", "POLITICS", "LANDSLIDE",
     "Victoria landslide ends 12 years of Labor",
     "Coalition sweeps; Jess Wilson, 36, first woman elected premier.",
     "ABC", "REPORTED", "chart"),
    (3, "NEW YORK", "CULTURE", "100TH PARADE",
     "Macy's 100th parade marches — two days late",
     "Storm-delayed for the first time in 100 years; balloons fly on Saturday.",
     "AP · WSJ", "REPORTED", "balloon"),
    (4, "MONTEVIDEO", "SPORT", "1–0",
     "Palmeiras win Libertadores 1-0",
     "Sosa 52' goal",
     "Reuters · FIFA", "CLOSE", "football"),
    (5, "KUNAR", "DISASTER", "7 KILLED",
     "Kunar depot blast kills 7 pupils",
     "Up to 99 hurt",
     "AP · Reuters", "REPORTED", "school"),
    (6, "MOSCOW–KYIV", "WAR", "1,246 CLAIM",
     "Russia claims 1,246 drones downed",
     "Kyiv says 162",
     "Reuters · RFE/RL", "CLAIM", "drones"),
    (7, "RIYADH", "DEFENCE", "INTERCEPTED",
     "Saudi shield stops Houthi missile",
     "3rd in 72 hrs",
     "Saudi-led coalition", "REPORTED", "jets"),
    (8, "MOMBASA", "JUSTICE", "123 DEAD",
     "Cult leader guilty of 123 deaths",
     "29 also guilty",
     "Mombasa court", "OFFICIAL", "city"),
    (9, "UNITED STATES", "ECONOMY", "$13.1BN",
     "Black Friday sales hit $13.1bn",
     "Sales up 11%",
     "Adobe Analytics", "REPORTED", "gold"),
    (10, "MEXICO CITY", "DIPLOMACY", "BARRED",
     "UN envoy lands in Mexico after ban",
     "UN condemns",
     "Reuters", "REPORTED", "plane"),
    (11, "GENEVA", "CHESS", "2–2",
     "Gukesh–Sindarov draw again: 2-2",
     "Drawn in 34",
     "FIDE · Chess.com", "CLOSE", "chess"),
    (12, "WASHINGTON", "CRYPTO", "−50%",
     "Trump token crashes about 50%",
     "Down ~50%",
     "Reuters", "REPORTED", "cloud"),
    (13, "CANARY ISLANDS", "MIGRATION", "8 DEAD",
     "Eight dead on Canary migrant boat",
     "Six airlifted",
     "Spanish rescue service", "REPORTED", "boat"),
]

# (n, place, headline, source, status) — one line each
ALSO = [
    (14, "MANCHESTER", "Brentford rout Man Utd 4-0 on Pochettino's home debut", "Reuters", "CLOSE"),
    (15, "VRAEM", "Peru helicopter crash kills eight on rescue mission", "AP", "REPORTED"),
    (16, "PIURA", "El Niño floods hit Peru and Ecuador; 34 dead in Ecuador", "AP", "REPORTED"),
    (17, "MADRID", "Spain holds final rallies before Sunday snap vote", "AP", "REPORTED"),
    (18, "SEOUL", "Police raid justice ministry over suspected records leak", "Yonhap", "REPORTED"),
    (19, "WARSAW", "Poland extends Belarus border buffer zone by 90 days", "Govt of Poland", "OFFICIAL"),
    (20, "WASHINGTON", "US calls Iran's Hormuz claims 'fabricated lies'", "Reuters", "OFFICIAL"),
    (21, "TEHRAN", "Iran says operations to break port blockade have begun", "Reuters", "CLAIM"),
    (22, "KYIV", "Ukraine proposes Black Sea ceasefire for food exports", "Reuters", "REPORTED"),
    (23, "WASHINGTON", "Two American Airlines jets clip wingtips on ground", "AP", "REPORTED"),
    (24, "IOWA", "Water tests after Army blast show no lead contamination", "EPA", "OFFICIAL"),
    (25, "TIRANA", "Albania student protests against government turn violent", "AP", "REPORTED"),
    (26, "GENEVA", "UN warns hunger will deepen across the Middle East", "UN", "OFFICIAL"),
    (27, "BEIRUT", "UN peacekeepers prepare to leave southern Lebanon", "UN", "REPORTED"),
    (28, "TAIZ", "Saudi strike kills 11 in Yemen, Houthi media say", "Saba", "CLAIM"),
    (29, "GENEVA", "UN rights chief condemns Costa Rica over Albanese", "UN", "OFFICIAL"),
    (30, "GAZA CITY", "Hamas claims leader's son survived Israeli strike", "Hamas", "CLAIM"),
    (31, "WASHINGTON", "OpenAI countersues Apple over trade secrets", "Reuters", "REPORTED"),
    (32, "PARIS", "France in recession as Q3 falls more than expected", "INSEE", "REPORTED"),
    (33, "MOSCOW", "Putin presents a new nuclear submarine", "The Hindu", "REPORTED"),
    (34, "RIGA", "Drone enters Latvian airspace; NATO jets scramble", "The Hindu", "REPORTED"),
    (35, "LUBERO", "Ugandan army withdraws from Lubero in DR Congo", "France 24", "REPORTED"),
    (36, "BISSAU", "Guinea-Bissau junta extends transition two years", "Jeune Afrique", "REPORTED"),
    (37, "DAKAR", "Senegal's Sonko asks president to dissolve assembly", "France 24", "REPORTED"),
    (38, "ABIDJAN", "Côte d'Ivoire frees 234 arrested after October vote", "France 24", "REPORTED"),
    (39, "JUBA", "South Sudan voter registration ends; polls 11 Feb 2027", "NEC", "REPORTED"),
    (40, "BUENOS AIRES", "Argentina Senate bans online gambling advertising", "MercoPress", "REPORTED"),
]

REGIONS = [("EUROPE", 8, (31, 42, 56)), ("MIDDLE EAST", 7, (178, 34, 34)),
           ("LATIN AM", 5, (20, 140, 120)), ("AFRICA", 6, (200, 120, 20)),
           ("N. AMERICA", 6, (30, 90, 160)), ("EAST ASIA", 2, (176, 124, 24)),
           ("OCEANIA", 1, (150, 60, 30)), ("SOUTH ASIA", 1, (120, 60, 160)),
           ("RUSSIA–UKRAINE", 3, (90, 40, 90)), ("WORLD", 1, (96, 96, 92))]

TIMELINE = [
    ("07:00", "Victoria polls close (18:00 AEDT)"),
    ("08:00", "Taiwan polls close; count begins"),
    ("13:30", "Macy's 100th parade steps off, NYC"),
    ("14:00", "Chess Game 4 under way in Geneva"),
    ("16:00", "Taiwan count complete: KMT 11, DPP 10"),
    ("22:15", "Palmeiras lift the Libertadores"),
]

NUMBERS = [("1,246", "drones Russia claims downed"), ("$13.1BN", "Black Friday online sales"),
           ("7.43M", "yes votes: nuclear power back"), ("123", "deaths in Mackenzie verdict"),
           ("1–0", "Palmeiras win Libertadores"), ("34", "dead in Ecuador floods")]

EXCLUDED_EARLIER = (
    "EU summit no deal · Germany €556bn budget · S&P France outlook · NZ hung count · "
    "US tanker seizure · Iran tanker claim · MSF Gaza strike · Kuwait attack · Jazan strike · "
    "ECB de Cos · Nvidia pause · Merkury sinking (22–23 Nov) · Steelers 27–5 · Trabuco named — 22–27 Nov"
)
EXCLUDED_FUTURE = (
    "Spain snap vote (Sun 29 Nov) · OPEC+ meeting on 2027 output (Sun 29 Nov) · "
    "Chess Game 5 (Sun 29 Nov) · South Sudan polls (11 Feb 2027)"
)

STATUS_COLOR = {"OFFICIAL": (13, 84, 84), "REPORTED": (31, 42, 56),
                "CLAIM": (178, 34, 34), "CLOSE": (120, 60, 160)}


def draw_scene(draw, box, kind, accent, big=False):
    """Simple vector scene: coloured band + geometric motif + big number badge."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=LIGHT, outline=(200, 192, 172))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    s = 1.4 if big else 1.0
    if kind == "ballot":  # ballot box + slip
        draw.rectangle([cx - 24 * s, cy - 2, cx + 24 * s, cy + 16], fill=accent)
        draw.rectangle([cx - 14 * s, cy - 8, cx + 14 * s, cy - 2], fill=(255, 255, 255))
        draw.polygon([(cx - 4, cy - 18 * s), (cx + 8, cy - 18 * s), (cx + 2, cy - 6)], fill=TEAL)
    elif kind == "chart":  # bar chart
        bars = [8, 14, 10, 18, 22]
        for i, hgt in enumerate(bars):
            bx = cx - 30 * s + i * 13 * s
            draw.rectangle([bx, cy + 12 - hgt, bx + 8 * s, cy + 12], fill=accent if i == 4 else TEAL)
        draw.line([x0 + 6, cy + 12, x1 - 6, cy + 12], fill=INK, width=1)
    elif kind == "balloon":  # parade balloon + string
        draw.ellipse([cx - 16 * s, cy - 14, cx + 16 * s, cy + 8], fill=accent)
        draw.ellipse([cx - 8 * s, cy - 8, cx + 2 * s, cy + 2], fill=(255, 255, 255))
        draw.line([cx, cy + 8, cx + 4, cy + 16], fill=INK, width=2)
        draw.line([x0 + 6, cy + 16, x1 - 6, cy + 16], fill=GREY, width=1)
    elif kind == "football":  # field + ball
        draw.rectangle([x0 + 8, cy - 12, x1 - 8, cy + 12], fill=(34, 120, 60))
        for dx in (-24, -8, 8, 24):
            draw.line([cx + dx * s, cy - 12, cx + dx * s, cy + 12], fill=(255, 255, 255), width=1)
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(139, 69, 19))
    elif kind == "school":  # schoolhouse
        draw.polygon([(cx - 26 * s, cy - 4), (cx, cy - 20), (cx + 26 * s, cy - 4)], fill=accent)
        draw.rectangle([cx - 20 * s, cy - 4, cx + 20 * s, cy + 14], fill=TEAL)
        draw.rectangle([cx - 5, cy + 2, cx + 5, cy + 14], fill=(255, 255, 255))
    elif kind == "drones":  # sky dots + ground line
        for dx, dy in ((-30, -6), (-12, 6), (4, -10), (20, 4), (30, -4)):
            draw.ellipse([cx + dx * s - 3, cy + dy - 3, cx + dx * s + 3, cy + dy + 3], fill=accent)
        draw.line([x0 + 6, y1 - 8, x1 - 6, y1 - 8], fill=GREY, width=2)
    elif kind == "jets":  # jets
        for dx in (-18, 6):
            draw.polygon([(cx + dx * s, cy - 10), (cx + dx * s + 16, cy), (cx + dx * s, cy + 10),
                          (cx + dx * s + 4, cy)], fill=accent)
        draw.line([x0 + 6, cy + 12, x1 - 6, cy + 12], fill=GREY, width=1)
    elif kind == "city":  # buildings
        for i, hgt in enumerate([14, 22, 10, 18]):
            bx = cx - 30 * s + i * 15 * s
            draw.rectangle([bx, cy + 12 - hgt, bx + 11 * s, cy + 12], fill=accent if i % 2 else TEAL)
    elif kind == "gold":  # coins
        for dx in (-22, 0, 22):
            draw.ellipse([cx + dx * s - 9, cy - 9, cx + dx * s + 9, cy + 9], fill=GOLD,
                         outline=(120, 84, 10), width=2)
    elif kind == "plane":  # plane silhouette
        draw.polygon([(cx - 30 * s, cy), (cx - 8 * s, cy - 8), (cx + 26 * s, cy - 4),
                      (cx + 30 * s, cy), (cx + 26 * s, cy + 4), (cx - 8 * s, cy + 8)], fill=accent)
        draw.polygon([(cx - 2, cy - 14), (cx + 6, cy - 2), (cx - 2, cy)], fill=TEAL)
    elif kind == "chess":  # checkerboard
        cell = 9 * s
        for r in range(3):
            for c in range(6):
                if (r + c) % 2 == 0:
                    draw.rectangle([cx - 27 * s + c * cell, cy - 13 + r * cell,
                                    cx - 27 * s + (c + 1) * cell, cy - 13 + (r + 1) * cell],
                                   fill=accent)
        draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=GOLD)
    elif kind == "cloud":  # cloud + warning
        draw.ellipse([cx - 26 * s, cy - 8, cx - 2, cy + 10], fill=accent)
        draw.ellipse([cx - 12 * s, cy - 14, cx + 14 * s, cy + 10], fill=accent)
        draw.ellipse([cx + 2, cy - 8, cx + 26 * s, cy + 10], fill=accent)
        draw.text((cx - 3, cy - 8), "!", font=font(SANS_B, 16), fill=(255, 255, 255))
    elif kind == "boat":  # hull + waves
        draw.polygon([(cx - 28 * s, cy - 2), (cx + 28 * s, cy - 2), (cx + 18 * s, cy + 12),
                      (cx - 18 * s, cy + 12)], fill=accent)
        draw.line([cx - 4, cy - 14, cx - 4, cy - 2], fill=TEAL, width=2)
        draw.line([x0 + 6, cy + 16, x1 - 6, cy + 16], fill=GREY, width=1)


def draw_card(draw, story, box, big):
    n, place, field, badge_txt, title, body, src, status, scene = story
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=CARD, outline=(200, 192, 172))
    accent = DARK if n % 3 == 1 else (TEAL if n % 3 == 2 else (128, 32, 32))
    sc = STATUS_COLOR[status]
    bw = draw.textlength(status, font=F["badge"]) + 10
    hdr = f"{place} · {field}"
    maxw = (x1 - x0) - (bw + 20 if big else 16)
    while draw.textlength(hdr, font=F["place"]) > maxw and len(hdr) > 4:
        hdr = hdr[:-2] + "…"
    draw_text(draw, (x0 + 8, y0 + 7), hdr, F["place"], fill=accent)
    if big:
        draw.rounded_rectangle([x1 - bw - 6, y0 + 6, x1 - 6, y0 + 21], radius=4, fill=sc)
        draw_text(draw, (x1 - bw - 1, y0 + 8), status, F["badge"], fill=(255, 255, 255))
    # scene strip
    sh = 40 if big else 24
    sy0 = y0 + 26
    draw_scene(draw, (x0 + 8, sy0, x1 - 8, sy0 + sh), scene, accent, big=big)
    # big number badge over scene (kept inside the strip + title gap)
    if big:
        draw.ellipse([x0 + 12, sy0 + 4, x0 + 42, sy0 + 34], fill=INK)
        draw_text(draw, (x0 + 27, sy0 + 19), str(n), F["num"],
                  fill=(255, 255, 255), anchor="mm")
    else:
        draw.ellipse([x0 + 12, sy0 + 2, x0 + 40, sy0 + 30], fill=INK)
        draw_text(draw, (x0 + 26, sy0 + 16), str(n), font(SERIF_B, 18),
                  fill=(255, 255, 255), anchor="mm")
    # title (max 2 lines)
    tf = F["title_big"] if big else F["title"]
    tw = x1 - x0 - 16
    lines = wrap(draw, title, tf, tw)[:2]
    ty = sy0 + sh + 8
    for ln in lines:
        draw_text(draw, (x0 + 8, ty), ln, tf)
        ty += 22 if big else 20
    # body: big cards get as many lines as fit above the badge/source lines;
    # small cards get one full-width line (the taller card keeps it clear
    # of the status pill at the bottom right)
    if big:
        max_body = max(0, (y1 - 28 - ty) // 16)
        blines = wrap(draw, body, F["body"], tw)
        if len(blines) > max_body:
            body_txt = fit_one_line(draw, body, F["body"], tw) if max_body <= 1 \
                else " ".join(blines[:max_body])
            blines = [body_txt] if max_body <= 1 else wrap(draw, body_txt, F["body"], tw)[:max_body]
        else:
            blines = blines[:max_body]
        for ln in blines:
            draw_text(draw, (x0 + 8, ty), ln, F["body"], fill=(60, 60, 58))
            ty += 16
        draw_text(draw, (x0 + 8, y1 - 24), badge_txt, F["badge"], fill=RED)
        draw_text(draw, (x0 + 8, y1 - 12), src, F["src"], fill=GREY)
    else:
        bw = draw.textlength(status, font=F["badge"]) + 10
        # 2-line titles put the body on the pill's row: keep the text
        # clear of the pill; 1-line titles have the row to themselves
        body_w = tw - bw - 10 if len(lines) == 2 else tw
        line = fit_one_line(draw, body, F["body"], body_w)
        draw_text(draw, (x0 + 8, ty), line, F["body"], fill=(60, 60, 58))
        draw_text(draw, (x0 + 8, y1 - 12), src, F["src"], fill=GREY)
        draw.rounded_rectangle([x1 - bw - 6, y1 - 24, x1 - 6, y1 - 10], radius=4,
                               fill=STATUS_COLOR[status])
        draw_text(draw, (x1 - bw - 1, y1 - 22), status, F["badge"], fill=(255, 255, 255))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 24  # margin

    # ---- masthead ----
    d.text((W // 2, 24), "T H E   W O R L D   I N   O N E   D A Y", font=F["brand"],
           fill=TEAL, anchor="ma")
    d.text((W // 2, 54), "SATURDAY 28 NOVEMBER 2026", font=font(SERIF_B, 52), fill=INK, anchor="ma")
    d.text((W // 2, 112),
           "Taiwan votes nuclear back  ·  Victoria landslide  ·  Palmeiras lift Libertadores",
           font=F["sub"], fill=(70, 70, 66), anchor="ma")
    # ---- top bar ----
    d.rectangle([M, 138, W - M, 162], fill=DARK)
    d.text((W // 2, 150), "40 STORIES  ·  10 REGIONS  ·  13 FIELDS  ·  ALL FROM SAT 28 NOV 2026",
           font=F["bar"], fill=(255, 255, 255), anchor="ma")
    # ---- region chips ----
    x = M
    y = 170
    for name, count, col in REGIONS:
        label = f"{name} {count}"
        w = d.textlength(label, font=font(SANS_B, 11)) + 10
        d.rounded_rectangle([x, y, x + w, y + 19], radius=9, fill=col)
        d.text((x + w / 2, y + 10), label, font=font(SANS_B, 11), fill=(255, 255, 255), anchor="mm")
        x += w + 4
    assert x <= W - M, f"region chips overflow: {x}"
    # ---- UTC timeline ----
    d.line([M, 204, W - M, 204], fill=GREY, width=1)
    seg = (W - 2 * M) / len(TIMELINE)
    for i, (t, txt) in enumerate(TIMELINE):
        cx = M + seg * i + seg / 2
        d.ellipse([cx - 4, 200, cx + 4, 208], fill=RED)
        d.text((cx, 212), t, font=F["tl_time"], fill=RED, anchor="ma")
        lines = wrap(d, txt, F["tl_text"], seg - 8)
        ly = 226
        for ln in lines[:2]:
            d.text((cx, ly), ln, font=F["tl_text"], fill=(60, 60, 58), anchor="ma")
            ly += 12
    # ---- main stories ----
    gx0, gx1 = M, W - M
    gap = 8
    # row 1: 3 big cards
    row1_y, row1_h = 250, 164
    cw = (gx1 - gx0 - 2 * gap) // 3
    for i in range(3):
        draw_card(d, MAIN[i], (gx0 + i * (cw + gap), row1_y,
                               gx0 + i * (cw + gap) + cw, row1_y + row1_h), big=True)
    # rows 2-3: 5 cards each, 136 tall (body line clears the status pill)
    cw5 = (gx1 - gx0 - 4 * gap) // 5
    for r in range(2):
        ry = 422 + r * 144
        for i in range(5):
            idx = 3 + r * 5 + i
            draw_card(d, MAIN[idx], (gx0 + i * (cw5 + gap), ry,
                                     gx0 + i * (cw5 + gap) + cw5, ry + 136), big=False)
    # ---- ALSO list ----
    ay = 706
    d.text((M, ay), "ALSO ON SATURDAY  —  27 MORE DATED BRIEFS", font=F["also_h"], fill=INK)
    d.text((W - M, ay), "14–40 · numbered by region colour", font=F["also"], fill=GREY, anchor="ra")
    d.line([M, ay + 17, W - M, ay + 17], fill=INK, width=1)
    col_w = (W - 2 * M - 24) // 2
    for ci in range(2):
        cx0 = M + ci * (col_w + 24)
        for ri in range(14):
            idx = ci * 14 + ri
            if idx >= len(ALSO):
                break
            n, place, head, src, status = ALSO[idx]
            ly = ay + 22 + ri * 13
            d.text((cx0, ly), f"{n}.", font=F["also_n"], fill=RED)
            sw = d.textlength(src, font=F["src"])
            maxw = col_w - 26 - sw - 6
            txt = f"{place} — {head}"
            while d.textlength(txt, font=F["also"]) > maxw and len(txt) > 10:
                txt = txt[:-4] + "…"
            d.text((cx0 + 22, ly), txt, font=F["also"], fill=INK)
            d.text((cx0 + col_w - sw, ly), src, font=F["src"], fill=GREY)
    # ---- numbers band ----
    ny = 916
    d.rectangle([M, ny, W - M, ny + 36], fill=TEAL)
    seg6 = (W - 2 * M) / 6
    for i, (num, label) in enumerate(NUMBERS):
        cx = M + seg6 * i + seg6 / 2
        d.text((cx, ny + 8), num, font=font(SANS_B, 15), fill=(255, 255, 255), anchor="ma")
        d.text((cx, ny + 22), label, font=F["stat_l"], fill=(220, 230, 225), anchor="ma")
    # ---- footer: DATE CHECK ----
    fy = 958
    d.text((M, fy), "DATE CHECK — ALL 40 STORIES HAPPENED OR WERE FIRST REPORTED ON SAT 28 NOV 2026 (UTC)",
           font=F["foot_h"], fill=INK)
    ly = fy + 14
    for prefix, text in (("EXCLUDED — EARLIER: ", EXCLUDED_EARLIER),
                         ("NOT YET: ", EXCLUDED_FUTURE)):
        for ln in wrap(d, prefix + text + ".", F["foot"], W - 2 * M):
            d.text((M, ly), ln, font=F["foot"], fill=(60, 60, 58))
            ly += 12
    d.text((M, ly),
           "HOW SURE:  OFFICIAL = on the record  ·  REPORTED = wires / outlets  ·  CLAIM = one side's account  ·  CLOSE = final result  ·  Scenes are drawings, not photos.",
           font=F["foot"], fill=GREY)
    ly += 12
    assert ly <= H - 2, f"footer overflows: {ly}"
    img.save("entry.png", optimize=True)
    print("saved entry.png")


if __name__ == "__main__":
    main()
