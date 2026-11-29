#!/usr/bin/env python3
"""Draw the 28 November 2026 world-news front page, v2 (1024x1024 PNG).

v2 changes vs v1 (same 40 verified stories): Kunar toll updated to the
Interior Ministry count (10 dead, 110 hurt, AP); the CLOSE tier renamed
CONFIRMED for verified results; the Taiwan card carries a KMT 11 / DPP 10
tally bar in its scene strip; the subtitle names the Kunar toll; three
truncating lines shortened; the numbers band swaps the Palmeiras 1-0 for
the Kunar 10.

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
from PIL import ImageFont, ImageDraw, Image

W = H = 1024
PAPER = (247, 243, 234)   # warm paper tone
INK = (24, 24, 22)        # near-black text
DARK = (31, 42, 56)       # navy for the masthead band
TEAL = (13, 84, 84)       # deep teal
RED = (178, 34, 34)       # brick red
GOLD = (176, 124, 24)     # ochre gold
GREY = (96, 96, 92)       # mid grey
LIGHT = (233, 227, 214)   # pale cream
CARD = (255, 253, 247)    # card face

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
SERIF = FONT_DIR + "DejaVuSerif.ttf"
SERIF_B = FONT_DIR + "DejaVuSerif-Bold.ttf"
SANS = FONT_DIR + "DejaVuSans.ttf"
SANS_B = FONT_DIR + "DejaVuSans-Bold.ttf"


def typeface(path, size):
    return ImageFont.truetype(path, size=size)


F = {
    "brand": typeface(SANS_B, 15),
    "sub": typeface(SERIF, 18),
    "bar": typeface(SANS_B, 15),
    "chip": typeface(SANS_B, 12),
    "tl_time": typeface(SANS_B, 12),
    "tl_text": typeface(SANS, 11),
    "place": typeface(SANS_B, 12),
    "badge": typeface(SANS_B, 10),
    "num": typeface(SERIF_B, 28),
    "title_big": typeface(SANS_B, 19),
    "title": typeface(SANS_B, 17),
    "body": typeface(SANS, 13),
    "src": typeface(SANS, 10),
    "also_h": typeface(SANS_B, 13),
    "also": typeface(SANS, 12),
    "also_n": typeface(SANS_B, 12),
    "stat_l": typeface(SANS, 10),
    "foot_h": typeface(SANS_B, 12),
    "foot": typeface(SANS, 10),
    "foot_b": typeface(SANS_B, 10),
}


def flow_text(pen, text, fnt, width):
    """Split text into lines that each fit `width` pixels (greedy)."""
    parts = text.split()
    out, line = [], ""
    for word in parts:
        cand = (line + " " + word).strip()
        if pen.textlength(cand, font=fnt) <= width:
            line = cand
        else:
            if line:
                out.append(line)
            line = word
    if line:
        out.append(line)
    return out


def shrink_line(pen, text, fnt, width):
    """Shorten text with an ellipsis until it fits one line of `width` px.
    Trims a character at a time; a 1-2 letter stub left of a cut word is dropped."""
    if pen.textlength(text, font=fnt) <= width:
        return text
    while text and pen.textlength(text + "…", font=fnt) > width:
        text = text[:len(text) - 1]
    text = text.rstrip(" ")
    if text.count(" ") > 0:
        bits = text.rsplit(" ", 1)
        if len(bits[1]) <= 2 and pen.textlength(bits[0] + "…", font=fnt) <= width:
            text = str(bits[0])
    return f"{text}…"


def put_text(pen, xy, text, fnt, fill=INK, anchor="la"):
    pen.text(xy, text, font=fnt, fill=fill, anchor=anchor)


# ---------------------------------------------------------------- stories
# (n, place, field, badge, title, body, source, status, scene)
# All verified 28 Nov 2026 (UTC) first reports; see module docstring.
MAIN = [
    (1, "TAIPEI", "ELECTIONS", "7.43M YES",
     "Taiwan votes: KMT 11, DPP 10; nuclear power back",
     "Referendum passes 7.43m–4.56m.",
     "Central Election Commission", "OFFICIAL", "tally"),
    (2, "MELBOURNE", "POLITICS", "LANDSLIDE",
     "Victoria landslide ends 12 years of Labor",
     "Jess Wilson, 36, first woman premier.",
     "ABC", "REPORTED", "chart"),
    (3, "NEW YORK", "CULTURE", "100TH PARADE",
     "Macy's 100th parade marches — two days late",
     "Storm-delayed, first time in 100 years.",
     "AP · WSJ", "REPORTED", "balloon"),
    (4, "MONTEVIDEO", "SPORT", "1–0",
     "Palmeiras win Libertadores 1-0",
     "Sosa 52'",
     "Reuters · FIFA", "CONFIRMED", "football"),
    (5, "KUNAR", "DISASTER", "10 KILLED",
     "Kunar depot blast kills 10 pupils",
     "110 hurt",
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
    (9, "USA", "ECONOMY", "$13.1BN",
     "Black Friday sales hit $13.1bn",
     "Sales up 11%",
     "Adobe Analytics", "REPORTED", "gold"),
    (10, "MEXICO", "DIPLOMACY", "BARRED",
     "UN envoy lands in Mexico after ban",
     "UN condemns",
     "Reuters", "REPORTED", "plane"),
    (11, "GENEVA", "CHESS", "2–2",
     "Gukesh–Sindarov draw again: 2-2",
     "Drawn in 34",
     "FIDE · Chess.com", "CONFIRMED", "chess"),
    (12, "WASHINGTON", "CRYPTO", "−50%",
     "Trump token crashes about 50%",
     "Down ~50%",
     "Reuters", "REPORTED", "cloud"),
    (13, "CANARY IS.", "MIGRATION", "8 DEAD",
     "Eight dead on Canary migrant boat",
     "Six airlifted",
     "Spanish rescue service", "REPORTED", "boat"),
]

# (n, place, headline, source, status) — one line each
ALSO = [
    (14, "MANCHESTER", "Brentford rout Man Utd 4-0 on Pochettino debut", "Reuters", "CONFIRMED"),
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
    (40, "BUENOS AIRES", "Argentina Senate bans gambling ads", "MercoPress", "REPORTED"),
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
           ("10", "killed in Kunar school blast"), ("34", "dead in Ecuador floods")]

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
                "CLAIM": (178, 34, 34), "CONFIRMED": (120, 60, 160)}


def paint_scene(pen, area, motif, hue, large=False):
    """Draw a small flat scene inside `area`: pale band, one motif."""
    ax, ay, bx, by = area
    pen.rectangle(area, fill=LIGHT, outline=(200, 192, 172))
    mx, my = (ax + bx) // 2, (ay + by) // 2
    k = 1.4 if large else 1.0
    if motif == "tally":  # KMT 11 / DPP 10 seat bars (Taiwan card)
        pen.text((mx - 46, my - 9), "KMT 11", font=typeface(SANS_B, 11), fill=INK, anchor="rm")
        pen.rectangle([mx - 40, my - 13, mx - 40 + 121, my - 5], fill=(30, 90, 160))
        pen.text((mx - 46, my + 9), "DPP 10", font=typeface(SANS_B, 11), fill=INK, anchor="rm")
        pen.rectangle([mx - 40, my + 5, mx - 40 + 110, my + 13], fill=(20, 140, 120))
    elif motif == "ballot":  # ballot box with a slip
        pen.rectangle([mx - 24 * k, my - 2, mx + 24 * k, my + 16], fill=hue)
        pen.rectangle([mx - 14 * k, my - 8, mx + 14 * k, my - 2], fill=(255, 255, 255))
        pen.polygon([(mx - 4, my - 18 * k), (mx + 8, my - 18 * k), (mx + 2, my - 6)], fill=TEAL)
    elif motif == "chart":  # rising bars
        heights = [8, 14, 10, 18, 22]
        for j, hh in enumerate(heights):
            bar_x = mx - 30 * k + j * 13 * k
            pen.rectangle([bar_x, my + 12 - hh, bar_x + 8 * k, my + 12], fill=hue if j == 4 else TEAL)
        pen.line([ax + 6, my + 12, bx - 6, my + 12], fill=INK, width=1)
    elif motif == "balloon":  # parade balloon on a string
        pen.ellipse([mx - 16 * k, my - 14, mx + 16 * k, my + 8], fill=hue)
        pen.ellipse([mx - 8 * k, my - 8, mx + 2 * k, my + 2], fill=(255, 255, 255))
        pen.line([mx, my + 8, mx + 4, my + 16], fill=INK, width=2)
        pen.line([ax + 6, my + 16, bx - 6, my + 16], fill=GREY, width=1)
    elif motif == "football":  # pitch stripes + ball
        pen.rectangle([ax + 8, my - 12, bx - 8, my + 12], fill=(34, 120, 60))
        for ox in (-24, -8, 8, 24):
            pen.line([mx + ox * k, my - 12, mx + ox * k, my + 12], fill=(255, 255, 255), width=1)
        pen.ellipse([mx - 8, my - 8, mx + 8, my + 8], fill=(139, 69, 19))
    elif motif == "school":  # schoolhouse with a door
        pen.polygon([(mx - 26 * k, my - 4), (mx, my - 20), (mx + 26 * k, my - 4)], fill=hue)
        pen.rectangle([mx - 20 * k, my - 4, mx + 20 * k, my + 14], fill=TEAL)
        pen.rectangle([mx - 5, my + 2, mx + 5, my + 14], fill=(255, 255, 255))
    elif motif == "drones":  # dots in the sky over a ground line
        for ox, oy in ((-30, -6), (-12, 6), (4, -10), (20, 4), (30, -4)):
            pen.ellipse([mx + ox * k - 3, my + oy - 3, mx + ox * k + 3, my + oy + 3], fill=hue)
        pen.line([ax + 6, by - 8, bx - 6, by - 8], fill=GREY, width=2)
    elif motif == "jets":  # two jet silhouettes
        for ox in (-18, 6):
            pen.polygon([(mx + ox * k, my - 10), (mx + ox * k + 16, my), (mx + ox * k, my + 10),
                          (mx + ox * k + 4, my)], fill=hue)
        pen.line([ax + 6, my + 12, bx - 6, my + 12], fill=GREY, width=1)
    elif motif == "city":  # skyline blocks
        for j, hh in enumerate([14, 22, 10, 18]):
            bar_x = mx - 30 * k + j * 15 * k
            pen.rectangle([bar_x, my + 12 - hh, bar_x + 11 * k, my + 12], fill=hue if j % 2 else TEAL)
    elif motif == "gold":  # three coins
        for ox in (-22, 0, 22):
            pen.ellipse([mx + ox * k - 9, my - 9, mx + ox * k + 9, my + 9], fill=GOLD,
                         outline=(120, 84, 10), width=2)
    elif motif == "plane":  # plane in profile
        pen.polygon([(mx - 30 * k, my), (mx - 8 * k, my - 8), (mx + 26 * k, my - 4),
                      (mx + 30 * k, my), (mx + 26 * k, my + 4), (mx - 8 * k, my + 8)], fill=hue)
        pen.polygon([(mx - 2, my - 14), (mx + 6, my - 2), (mx - 2, my)], fill=TEAL)
    elif motif == "chess":  # mini checkerboard + piece
        cell = 9 * k
        for rr in range(3):
            for cc in range(6):
                if (rr + cc) % 2 == 0:
                    pen.rectangle([mx - 27 * k + cc * cell, my - 13 + rr * cell,
                                    mx - 27 * k + (cc + 1) * cell, my - 13 + (rr + 1) * cell],
                                   fill=hue)
        pen.ellipse([mx - 6, my - 6, mx + 6, my + 6], fill=GOLD)
    elif motif == "cloud":  # cloud with a warning mark
        pen.ellipse([mx - 26 * k, my - 8, mx - 2, my + 10], fill=hue)
        pen.ellipse([mx - 12 * k, my - 14, mx + 14 * k, my + 10], fill=hue)
        pen.ellipse([mx + 2, my - 8, mx + 26 * k, my + 10], fill=hue)
        pen.text((mx - 3, my - 8), "!", font=typeface(SANS_B, 16), fill=(255, 255, 255))
    elif motif == "boat":  # hull on waves
        pen.polygon([(mx - 28 * k, my - 2), (mx + 28 * k, my - 2), (mx + 18 * k, my + 12),
                      (mx - 18 * k, my + 12)], fill=hue)
        pen.line([mx - 4, my - 14, mx - 4, my - 2], fill=TEAL, width=2)
        pen.line([ax + 6, my + 16, bx - 6, my + 16], fill=GREY, width=1)


def paint_card(pen, item, area, large):
    num, place, field, tag, title, body, credit, status, motif = item
    ax, ay, bx, by = area
    pen.rectangle(area, fill=CARD, outline=(200, 192, 172))
    hue = DARK if num % 3 == 1 else (TEAL if num % 3 == 2 else (128, 32, 32))
    pill = STATUS_COLOR[status]
    pill_w = pen.textlength(status, font=F["badge"]) + 10
    head = f"{place} · {field}"
    head_w = (bx - ax) - (pill_w + 20 if large else 16)
    while pen.textlength(head, font=F["place"]) > head_w and len(head) > 4:
        head = head[:-2] + "…"
    put_text(pen, (ax + 8, ay + 7), head, F["place"], fill=hue)
    if large:
        pen.rounded_rectangle([bx - pill_w - 6, ay + 6, bx - 6, ay + 21], radius=4, fill=pill)
        put_text(pen, (bx - pill_w - 1, ay + 8), status, F["badge"], fill=(255, 255, 255))
    # scene strip below the header
    strip_h = 40 if large else 24
    strip_y = ay + 26
    paint_scene(pen, (ax + 8, strip_y, bx - 8, strip_y + strip_h), motif, hue, large=large)
    # round number badge over the scene
    if large:
        pen.ellipse([ax + 12, strip_y + 4, ax + 42, strip_y + 34], fill=INK)
        put_text(pen, (ax + 27, strip_y + 19), str(num), F["num"],
                  fill=(255, 255, 255), anchor="mm")
    else:
        pen.ellipse([ax + 12, strip_y + 2, ax + 40, strip_y + 30], fill=INK)
        put_text(pen, (ax + 26, strip_y + 16), str(num), typeface(SERIF_B, 18),
                  fill=(255, 255, 255), anchor="mm")
    # headline, at most two lines
    title_fnt = F["title_big"] if large else F["title"]
    title_w = bx - ax - 16
    tlines = flow_text(pen, title, title_fnt, title_w)[:2]
    yy = strip_y + strip_h + 8
    for ln in tlines:
        put_text(pen, (ax + 8, yy), ln, title_fnt)
        yy += 22 if large else 20
    # body: large cards take as many lines as fit above the tag/source rows;
    # small cards take one full-width line (the taller card keeps it clear
    # of the status pill at bottom right)
    if large:
        body_rows = max(0, (by - 28 - yy) // 16)
        blist = flow_text(pen, body, F["body"], title_w)
        if len(blist) > body_rows:
            btxt = shrink_line(pen, body, F["body"], title_w) if body_rows <= 1 \
                else " ".join(blist[:body_rows])
            blist = [btxt] if body_rows <= 1 else flow_text(pen, btxt, F["body"], title_w)[:body_rows]
        else:
            blist = blist[:body_rows]
        for ln in blist:
            put_text(pen, (ax + 8, yy), ln, F["body"], fill=(60, 60, 58))
            yy += 16
        put_text(pen, (ax + 8, by - 24), tag, F["badge"], fill=RED)
        put_text(pen, (ax + 8, by - 12), credit, F["src"], fill=GREY)
    else:
        pill_w = pen.textlength(status, font=F["badge"]) + 10
        # two-line headlines put the body on the pill's row, so keep the
        # text clear of the pill; one-line headlines leave the row free
        free_w = title_w - pill_w - 10 if len(tlines) == 2 else title_w
        line = shrink_line(pen, body, F["body"], free_w)
        put_text(pen, (ax + 8, yy), line, F["body"], fill=(60, 60, 58))
        put_text(pen, (ax + 8, by - 12), credit, F["src"], fill=GREY)
        pen.rounded_rectangle([bx - pill_w - 6, by - 24, bx - 6, by - 10], radius=4,
                               fill=STATUS_COLOR[status])
        put_text(pen, (bx - pill_w - 1, by - 22), status, F["badge"], fill=(255, 255, 255))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 24  # margin

    # ---- masthead ----
    d.text((W // 2, 24), "T H E   W O R L D   I N   O N E   D A Y", font=F["brand"],
           fill=TEAL, anchor="ma")
    d.text((W // 2, 54), "SATURDAY 28 NOVEMBER 2026", font=typeface(SERIF_B, 52), fill=INK, anchor="ma")
    d.text((W // 2, 112),
           "Taiwan votes nuclear back  ·  Victoria landslide  ·  Kunar school blast kills 10",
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
        w = d.textlength(label, font=typeface(SANS_B, 11)) + 10
        d.rounded_rectangle([x, y, x + w, y + 19], radius=9, fill=col)
        d.text((x + w / 2, y + 10), label, font=typeface(SANS_B, 11), fill=(255, 255, 255), anchor="mm")
        x += w + 4
    assert x <= W - M, f"region chips overflow: {x}"
    # ---- UTC timeline ----
    d.line([M, 204, W - M, 204], fill=GREY, width=1)
    seg = (W - 2 * M) / len(TIMELINE)
    for i, (t, txt) in enumerate(TIMELINE):
        cx = M + seg * i + seg / 2
        d.ellipse([cx - 4, 200, cx + 4, 208], fill=RED)
        d.text((cx, 212), t, font=F["tl_time"], fill=RED, anchor="ma")
        lines = flow_text(d, txt, F["tl_text"], seg - 8)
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
        paint_card(d, MAIN[i], (gx0 + i * (cw + gap), row1_y,
                               gx0 + i * (cw + gap) + cw, row1_y + row1_h), large=True)
    # rows 2-3: 5 cards each, 136 tall (body line clears the status pill)
    cw5 = (gx1 - gx0 - 4 * gap) // 5
    for r in range(2):
        ry = 422 + r * 144
        for i in range(5):
            idx = 3 + r * 5 + i
            paint_card(d, MAIN[idx], (gx0 + i * (cw5 + gap), ry,
                                     gx0 + i * (cw5 + gap) + cw5, ry + 136), large=False)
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
        d.text((cx, ny + 8), num, font=typeface(SANS_B, 15), fill=(255, 255, 255), anchor="ma")
        d.text((cx, ny + 22), label, font=F["stat_l"], fill=(220, 230, 225), anchor="ma")
    # ---- footer: DATE CHECK ----
    fy = 958
    d.text((M, fy), "DATE CHECK — ALL 40 STORIES HAPPENED OR WERE FIRST REPORTED ON SAT 28 NOV 2026 (UTC)",
           font=F["foot_h"], fill=INK)
    ly = fy + 14
    for prefix, text in (("EXCLUDED — EARLIER: ", EXCLUDED_EARLIER),
                         ("NOT YET: ", EXCLUDED_FUTURE)):
        for ln in flow_text(d, prefix + text + ".", F["foot"], W - 2 * M):
            d.text((M, ly), ln, font=F["foot"], fill=(60, 60, 58))
            ly += 12
    d.text((M, ly),
           "HOW SURE:  OFFICIAL = on the record  ·  REPORTED = wires / outlets  ·  CLAIM = one side's account  ·  CONFIRMED = verified result  ·  Scenes are drawings, not photos.",
           font=F["foot"], fill=GREY)
    ly += 12
    assert ly <= H - 2, f"footer overflows: {ly}"
    img.save("entry.png", optimize=True)
    print("saved entry.png")


if __name__ == "__main__":
    main()
