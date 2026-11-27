#!/usr/bin/env python3
"""Draw entry.png for make.fun news-image-20261126.

Front-page summary of world news on Thursday 26 November 2026 (UTC).
All stories come from the research brief; nothing is invented here.
Deterministic: same input always produces the same bytes.
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
F_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
F_REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")

NAVY = (16, 39, 63)
NAVY_DARK = (10, 26, 42)
RED = (192, 57, 43)
RED_DARK = (160, 44, 32)
GOLD = (212, 172, 60)
PAPER = (247, 243, 234)
INK = (24, 24, 24)
GREY = (96, 96, 96)
LINE = (216, 210, 196)
WHITE = (255, 255, 255)
PANEL_BG = (255, 255, 255)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, max_w):
    """Greedy word wrap by measured width; returns list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def trunc(d, text, fnt, max_w):
    """Truncate with an ellipsis so the text fits max_w."""
    if d.textlength(text, font=fnt) <= max_w:
        return text
    while text and d.textlength(text + "\u2026", font=fnt) > max_w:
        text = text[:-1]
    return text + "\u2026"


# ---------------------------------------------------------------- top stories
PANELS = [
    {
        "kicker": "MIDDLE EAST  \u00b7  KUWAIT",
        "title": "Drones kill two Italians at Kuwait military site",
        "body": ("A drone attack killed 2 Italian technicians and wounded 4. "
                 "Kuwait blames Iran; Iran denies it and offers a joint inquiry."),
        "art": "drone",
    },
    {
        "kicker": "TRADE WAR",
        "title": "US proposes tariffs on 14 partners",
        "body": ("Tariffs of up to 40% on China and 15% on Japan are proposed, "
                 "citing industrial overcapacity. China, the EU and Japan push back."),
        "art": "tariffs",
    },
    {
        "kicker": "UKRAINE WAR",
        "title": "Strikes traded as Trump urges pullback",
        "body": ("Russia and Ukraine traded overnight strikes; Kyiv says it downed "
                 "87 Russian missiles and drones. Trump says he asked Putin to pull back."),
        "art": "shield",
    },
]

# ------------------------------------------------------------- timeline (48)
# (title, body) — one line each, from the research brief only.
TIMELINE = [
    ("Houthis hit Saudi refinery",
     "1 Nepali worker killed; Saudi strikes 50 Houthi targets in Yemen."),
    ("Iran oil revenue 'to hit zero'",
     "US blockade may cut Iran's oil export revenue to zero by mid-Dec."),
    ("Gaza strikes kill ~9",
     "Hamas deputy education minister among dead; 19 killed in 48 hours."),
    ("490,334 Russian soldiers dead",
     "BBC analysis of leaked data counts at least 490,334 dead."),
    ("Sudan drone attacks kill 15",
     "At least 15 killed in Blue Nile; WFP warns of a severe food shortage."),
    ("ISIL attack in NE Syria",
     "Suicide attack kills 2 security forces in Hasakah."),
    ("UK calls up 100,000 veterans",
     "UK contacts veterans to boost reserves; 5 nations buy 430 CV90s."),
    ("China\u2013Cambodia drills begin",
     "Golden Dragon 2026 exercises start with about 3,000 troops."),
    ("Venezuela lifts opposition ban",
     "Opposition ban to be repealed; exiled Gonzalez to return home."),
    ("Kim vows more nuclear arms",
     "North Korea's leader pledges a wider tactical nuclear push."),
    ("EU leaders clash over budget",
     "No deal on the 2028\u201334 budget; talks resume 17 Dec."),
    ("ECB picks next president",
     "Spain's Pablo Hernandez de Cos to succeed Lagarde in February 2027."),
    ("Brazil envoy withdrawn",
     "Brazil pulls envoy to Argentina; Trabuco named economy minister."),
    ("Spain votes on Sunday",
     "Right favoured in Sunday's election; final debate held on Thursday."),
    ("UK\u2013EU treaties published",
     "New treaties include a 10-year exit clause, documents show."),
    ("UK net migration falls",
     "Net migration falls to 77,000, lowest since 1997 (excl. pandemic)."),
    ("Abrego Garcia leaves US",
     "After 20 months of litigation, he departs for Spain."),
    ("Judge blocks birthright limits",
     "Court blocks Trump's latest limits on birthright citizenship."),
    ("Bank of Korea raises rate",
     "Rate rises 0.25 points to 3.25% as the bank tightens policy."),
    ("Deal for Lukoil assets",
     "US-backed Eldridge strikes a deal for sanctioned Lukoil assets abroad."),
    ("Huawei guilty of theft",
     "Huawei convicted on 10 of 12 counts of stealing US trade secrets."),
    ("Huang returns as Nvidia CEO",
     "Jensen Huang returns as CEO; AI server shipments reportedly halted."),
    ("Nasdaq nears bear market",
     "Wednesday's AI sell-off pushes the Nasdaq close to bear territory."),
    ("Poundland collapses",
     "Retailer enters administration; 11,000 jobs at risk."),
    ("Norse Atlantic halts flights",
     "Airline suspends all flights and may file for bankruptcy."),
    ("Bangladesh garment protests",
     "Workers protest the minimum wage; 140 factories closed."),
    ("Thanksgiving storms hit US",
     "800,000+ lose power; 1,000+ flights cancelled or delayed in the US."),
    ("Cairo tanker fire kills 31",
     "Tanker fire kills 31; a 21-year-old driver is detained."),
    ("Tanker capsizes off Ibiza",
     "Tanker Med Emre sinks off Ibiza; 1 dead, 17 rescued; 7,000 t diesel."),
    ("Bangkok refinery blast",
     "Bangchak refinery blast injures 9, three of them critically."),
    ("Java mine flood kills 13",
     "Illegal gold mine flood in West Java kills 13; 13 more missing."),
    ("California king tides",
     "Waves near 9 m batter the coast; part of Pacifica pier destroyed."),
    ("Ebola cases pass 12,000",
     "DR Congo passes 12,000 cases, ~5,900 deaths; 2nd-largest outbreak."),
    ("HIV jab reaches Africa",
     "Cheaper twice-yearly lenacapavir prevention jab arrives in Africa."),
    ("Pig kidney patient: 1 year",
     "Patient marks one year off dialysis after a pig kidney transplant."),
    ("FCC backs 1m satellites",
     "Regulator approves SpaceX plan for up to one million satellites."),
    ("First Pakistani in space",
     "First Pakistani astronaut reaches China's Tiangong station."),
    ("Crater on asteroid Dimorphos",
     "Hera images show a stadium-sized crater on asteroid Dimorphos."),
    ("Record-distant quasar found",
     "Quasar seen 630m years after the Big Bang, a new record distance."),
    ("Euclid finds its first comet",
     "ESA's Euclid telescope discovers its first comet."),
    ("Depardieu to stand trial",
     "Actor ordered to stand trial on a rape charge."),
    ("Andy Taylor dies at 65",
     "Andy Taylor, 65; Veruschka, 87; Michael Giles, 84 \u2014 all die."),
    ("Miss Universe: Puerto Rico",
     "Jennifer Barreto of Puerto Rico wins the crown in San Juan."),
    ("Pitt & Jolie settle",
     "Former couple settle their Chateau Miraval dispute."),
    ("Ramsay to host Top Gear",
     "Gordon Ramsay to host the revived motoring show."),
    ("Vietnam cuts death penalty",
     "Vietnam abolishes the death penalty for six more crimes."),
    ("Champions League night",
     "Liverpool 3\u20130 Club Brugge; Barcelona 4\u20131 Sabah; Lille 2\u20131 Bayern."),
    ("Bears edge Lions 39\u201335",
     "Thanksgiving NFL: late TD seals Chicago's win over Detroit."),
]

MARKETS_L1 = ("MARKETS \u2014 Euro Stoxx 50 +2.04%  \u00b7  FTSE 100 +1.75%  \u00b7  "
              "Bovespa +6.07%  \u00b7  Brent $91.73 +1.2%  \u00b7  Shanghai Comp. \u22122.01%")
MARKETS_L2 = ("US markets CLOSED for Thanksgiving  \u00b7  S&P 500 \u22127% over the month  "
              "\u00b7  Bitcoin \u221220% over the month")
FOOTER = ("Sources: BBC, Reuters, AP, Al Jazeera, The Guardian, France 24, NPR, CBC, "
          "CNBC, UPI, AFP, Yonhap, SCMP, DW, Euronews.  All events 26 November 2026 (UTC).")


# ------------------------------------------------------------------ art
def draw_drone_art(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(22, 40, 58))
    # city skyline
    for bx, bw, bh in [(0, 46, 26), (52, 34, 38), (92, 52, 22), (150, 40, 32),
                       (196, 44, 26), (246, 38, 36), (290, 30, 24)]:
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(13, 26, 38))
        for wy in range(y + h - bh + 5, y + h - 4, 9):
            for wx in range(x + bx + 6, x + bx + bw - 4, 11):
                if (wx + wy) % 23 < 11:
                    d.rectangle([wx, wy, wx + 3, wy + 4], fill=(212, 172, 60))
    # explosion starburst, right side
    cx, cy = x + w - 26, y + 16
    for r, col in [(13, (230, 126, 34)), (8, (241, 196, 15)), (4, (255, 255, 255))]:
        pts = []
        for i in range(12):
            ang = 3.14159 * i / 6
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((cx + rr * __import__("math").cos(ang),
                        cy + rr * __import__("math").sin(ang)))
        d.polygon(pts, fill=col)
    # drone quadcopter, centre-left
    dx, dy = x + 118, y + 24
    d.ellipse([dx - 16, dy - 6, dx + 16, dy + 6], fill=(232, 232, 232),
              outline=(120, 120, 120))
    d.ellipse([dx - 4, dy - 3, dx + 4, dy + 3], fill=RED)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ax, ay = dx + sx * 26, dy + sy * 10
            d.line([dx + sx * 12, dy, ax, ay], fill=(200, 200, 200), width=2)
            d.ellipse([ax - 11, ay - 3, ax + 11, ay + 3],
                      outline=(220, 220, 220), width=2)
    d.line([dx, dy + 6, dx, dy + 18], fill=(200, 200, 200), width=2)
    d.ellipse([dx - 3, dy + 18, dx + 3, dy + 24], fill=(241, 196, 15))


def draw_tariff_art(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(253, 246, 227))
    d.line([x + 14, y + h - 12, x + w - 14, y + h - 12], fill=(120, 110, 90), width=2)
    bars = [("CHINA", "40%", 40, RED), ("JAPAN", "15%", 15, (214, 137, 16)),
            ("14 PARTNERS", "", 26, (90, 110, 140))]
    bw, gap = 62, 34
    bx = x + 34
    for label, pct, val, col in bars:
        bh = int(val * 0.65) + 3
        bar_top = y + h - 12 - bh
        d.rectangle([bx, bar_top, bx + bw, y + h - 12], fill=col)
        if pct:
            d.text((bx + bw / 2, bar_top - 3), pct,
                   font=font(F_BOLD, 13), fill=RED_DARK, anchor="mb")
        d.text((bx + bw / 2, y + h - 10), label, font=font(F_BOLD, 9),
               fill=(70, 60, 45), anchor="ma")
        bx += bw + gap
    d.text((x + w - 12, y + 6), "TARIFFS %", font=font(F_BOLD, 9),
           fill=(120, 110, 90), anchor="ra")


def draw_shield_art(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(27, 58, 92))
    # incoming missiles: short dotted trails in the corners
    for (x0, y0, x1, y1) in [(x + 12, y + 10, x + 74, y + 26),
                             (x + w - 12, y + 8, x + w - 66, y + 24),
                             (x + 16, y + h - 12, x + 66, y + h - 28)]:
        steps = 6
        for i in range(steps + 1):
            t = i / steps
            px = x0 + (x1 - x0) * t
            py = y0 + (y1 - y0) * t
            d.ellipse([px - 2, py - 2, px + 2, py + 2],
                      fill=(200, 210, 220) if i < steps else (241, 196, 15))
    # small burst, lower right
    cx, cy = x + w - 34, y + h - 16
    for r, col in [(9, (230, 126, 34)), (5, (241, 196, 15))]:
        pts = []
        for i in range(10):
            ang = 3.14159 * i / 5
            rr = r if i % 2 == 0 else r * 0.5
            pts.append((cx + rr * __import__("math").cos(ang),
                        cy + rr * __import__("math").sin(ang)))
        d.polygon(pts, fill=col)
    # shield, centre
    cx, cy = x + w / 2, y + h / 2 + 2
    d.polygon([(cx - 26, cy - 18), (cx + 26, cy - 18), (cx + 26, cy + 2),
               (cx, cy + 24), (cx - 26, cy + 2)], fill=(44, 95, 138),
              outline=GOLD, width=3)
    d.polygon([(cx - 26, cy - 18), (cx + 26, cy - 18), (cx + 26, cy + 2),
               (cx, cy + 24), (cx - 26, cy + 2)], outline=GOLD, width=3)
    d.text((cx, cy + 1), "\u2713", font=font(F_BOLD, 22), fill=GOLD, anchor="mm")


ART = {"drone": draw_drone_art, "tariffs": draw_tariff_art, "shield": draw_shield_art}


# ------------------------------------------------------------------ draw
def build(out_path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- header ----
    d.rectangle([0, 0, W, 84], fill=NAVY)
    d.rectangle([0, 84, W, 88], fill=RED)
    d.text((20, 12), "THURSDAY 26 NOVEMBER 2026", font=font(F_BOLD, 33), fill=WHITE)
    d.text((20, 52), "THE WORLD IN ONE DAY  \u2014  One day's world news, 26 November 2026 (UTC)",
           font=font(F_REG, 15), fill=(205, 214, 224))
    d.text((W - 20, 52), "51 STORIES", font=font(F_BOLD, 15), fill=GOLD, anchor="ra")

    # ---- top stories ----
    px, pw, ph, gap = 20, 320, 186, 12
    py = 96
    for i, p in enumerate(PANELS):
        x = px + i * (pw + gap)
        d.rectangle([x, py, x + pw, py + ph], fill=PANEL_BG, outline=LINE, width=1)
        d.rectangle([x, py, x + pw, py + 4], fill=RED)
        ART[p["art"]](d, x + 1, py + 5, pw - 2, 58)
        ty = py + 70
        d.text((x + 14, ty), p["kicker"], font=font(F_BOLD, 10), fill=RED)
        title_lines = wrap(d, p["title"], font(F_BOLD, 16), pw - 28)[:2]
        yy = ty + 16
        for ln in title_lines:
            d.text((x + 14, yy), ln, font=font(F_BOLD, 16), fill=NAVY)
            yy += 20
        body_lines = wrap(d, p["body"], font(F_REG, 12), pw - 28)[:4]
        yy += 2
        for ln in body_lines:
            d.text((x + 14, yy), ln, font=font(F_REG, 12), fill=INK)
            yy += 15

    # ---- timeline header ----
    ty = 292
    d.text((20, ty), "THE DAY IN BRIEF", font=font(F_BOLD, 15), fill=NAVY)
    d.text((W - 20, ty + 2), "48 STORIES  \u00b7  ALL 26 NOV 2026 (UTC)",
           font=font(F_BOLD, 11), fill=GREY, anchor="ra")
    d.line([20, ty + 22, W - 20, ty + 22], fill=RED, width=2)

    # ---- timeline, two columns ----
    assert len(TIMELINE) == 48, len(TIMELINE)
    col_w, row_h = 478, 26
    cols = [TIMELINE[:24], TIMELINE[24:]]
    y0 = 322
    for ci, col in enumerate(cols):
        cx = 20 + ci * (col_w + 26)
        for ri, (title, body) in enumerate(col):
            ry = y0 + ri * row_h
            d.rectangle([cx, ry + 3, cx + 7, ry + 10], fill=RED)
            t = trunc(d, title, font(F_BOLD, 12), col_w - 12)
            b = trunc(d, body, font(F_REG, 11), col_w - 12)
            d.text((cx + 12, ry), t, font=font(F_BOLD, 12), fill=INK)
            d.text((cx + 12, ry + 13), b, font=font(F_REG, 11), fill=(64, 64, 64))

    # ---- markets strip ----
    my = 952
    d.rectangle([0, my, W, my + 38], fill=NAVY)
    d.text((20, my + 4), MARKETS_L1, font=font(F_BOLD, 12), fill=WHITE)
    d.text((20, my + 21), MARKETS_L2, font=font(F_REG, 12), fill=(205, 214, 224))

    # ---- footer ----
    d.text((20, 1000), FOOTER, font=font(F_REG, 10), fill=GREY)

    img.save(out_path, "PNG", optimize=True)
    data = open(out_path, "rb").read()
    print(f"{out_path}: {len(data)} bytes, sha256={hashlib.sha256(data).hexdigest()}")
    assert len(data) <= 1048576, "entry.png exceeds 1 MiB"
    return data


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "entry.png")
