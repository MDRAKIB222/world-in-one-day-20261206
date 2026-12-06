#!/usr/bin/env python3
"""Render v4: Sunday 6 December 2026 world news in one 1024x1024 image.

Original Pillow artwork, pre-rendered locally; submitted main.py only copies
the PNG (grader has no Pillow). v4 fixes v3's story selection: misdated
Saturday leads move to the DATE CHECK box; every card is illustrated, with a
UTC timeline, stat strip, numbered map pins and status tags. 32 stories.
"""
from PIL import Image, ImageDraw, ImageFont
import math, os, random

S = 2
W = H = 1024 * S
NAVY = (12, 30, 60); NAVY2 = (22, 54, 98); RED = (196, 34, 42)
CREAM = (248, 244, 235); INK = (23, 25, 31); MUT = (95, 99, 109)
GOLD = (233, 166, 34); TEAL = (13, 108, 114); ORANGE = (238, 118, 28)
WHITE = (255, 255, 255); CARD = (255, 253, 248); LINE = (213, 207, 193)
GREEN = (22, 122, 62); PURPLE = (96, 62, 150); SKY = (168, 205, 232)

FD = "/usr/share/fonts/truetype/dejavu/"
def F(name, size): return ImageFont.truetype(FD + name, int(size * S))
B = "DejaVuSans-Bold.ttf"; R = "DejaVuSans.ttf"; SER = "DejaVuSerif-Bold.ttf"

img = Image.new("RGB", (W, H), CREAM)
d = ImageDraw.Draw(img, "RGBA")

def rect(x, y, x2, y2, fill, outline=None, w=1, r=0):
    box = [x*S, y*S, x2*S, y2*S]
    if r: d.rounded_rectangle(box, r*S, fill=fill, outline=outline, width=max(1, int(w*S)))
    else: d.rectangle(box, fill=fill, outline=outline, width=max(1, int(w*S)))
def line(x, y, x2, y2, fill, w=2): d.line([x*S, y*S, x2*S, y2*S], fill=fill, width=max(1, int(w*S)))
def ell(x, y, x2, y2, fill): d.ellipse([x*S, y*S, x2*S, y2*S], fill=fill)
def poly(pts, fill): d.polygon([(x*S, y*S) for x, y in pts], fill=fill)
def txt(x, y, s, font, fill=INK, anchor="la", spacing=3):
    d.multiline_text((x*S, y*S), s, font=font, fill=fill, anchor=anchor, spacing=spacing*S)
def wrap(s, font, width):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=font) <= width * S: cur = t
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return "\n".join(lines)
def badge(x, y, n, fill=RED, r=13):
    ell(x, y, x+2*r, y+2*r, fill); txt(x+r, y+r, str(n), F(B, 14 if n < 10 else 12), WHITE, "mm")
def tag(x, y, s, fill):
    w = d.textlength(s, font=F(B, 10)) / S + 12
    rect(x, y, x+w, y+16, fill, None, 1, 3); txt(x+w/2, y+8, s, F(B, 10), WHITE, "mm")
    return w
def vgrad(x, y, x2, y2, stops):
    h = max(2, int((y2-y)*S)); w = max(2, int((x2-x)*S))
    strip = Image.new("RGB", (1, h)); px = strip.load()
    for i in range(h):
        t = i/(h-1)
        for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
            if p0 <= t <= p1:
                f = 0 if p1 == p0 else (t-p0)/(p1-p0)
                px[0, i] = tuple(int(c0[k]+(c1[k]-c0[k])*f) for k in range(3)); break
        else: px[0, i] = stops[-1][1]
    img.paste(strip.resize((w, h)), (int(x*S), int(y*S)))
    globals()['d'] = ImageDraw.Draw(img, "RGBA")

# ---------------- original card illustrations ----------------
def scene(kind, x, y, x2, y2):
    w, h = x2-x, y2-y; rng = random.Random(sum(kind.encode()) * 131 + 6122026)
    if kind == "gaza":
        vgrad(x, y, x2, y2, [(0, (16, 20, 48)), (1, (58, 40, 66))])
        for i in range(26):
            sx_, sy_ = x+rng.uniform(4, w-6), y+rng.uniform(3, h*0.4)
            ell(sx_, sy_, sx_+2, sy_+2, (255, 240, 200, 180))
        bx = x + w*0.68; by = y + h*0.34
        for a in range(0, 360, 30):
            line(bx, by, bx+26*math.cos(math.radians(a)), by+16*math.sin(math.radians(a)), (255, 170, 60), 3)
        ell(bx-13, by-9, bx+13, by+9, (255, 214, 110)); ell(bx-6, by-4, bx+6, by+4, WHITE)
        for i, bh in enumerate([0.52, 0.72, 0.44, 0.62, 0.5, 0.78, 0.46]):
            bx2 = x + 8 + i*(w-16)/7
            rect(bx2, y2-h*bh, bx2+(w-16)/7-5, y2, (10, 12, 26))
            for wy in range(3):
                for wx in range(2):
                    if rng.random() < 0.75:
                        rect(bx2+5+wx*11, y2-h*bh+6+wy*13, bx2+10+wx*11, y2-h*bh+11+wy*13, (255, 205, 105))
    elif kind == "knesset":
        vgrad(x, y, x2, y2, [(0, (196, 222, 240)), (1, (238, 232, 214))])
        rect(x+14, y+h*0.30, x+w*0.52, y+h*0.38, (214, 200, 168))
        poly([(x+10, y+h*0.30), (x+w*0.27, y+h*0.14), (x+w*0.55, y+h*0.30)], (196, 178, 140))
        for i in range(6):
            cx = x+22+i*(w*0.44/6); rect(cx, y+h*0.40, cx+7, y+h*0.82, (226, 214, 186))
        rect(x+14, y+h*0.82, x+w*0.52, y+h*0.90, (200, 184, 150))
        # seat bars: 48 held of 61 needed
        rect(x+w*0.62, y2-h*0.66, x+w*0.74, y2-14, NAVY2)
        rect(x+w*0.80, y2-h*0.84, x+w*0.92, y2-14, RED)
        txt(x+w*0.68, y2-12, "48", F(B, 13), NAVY, "ma"); txt(x+w*0.86, y2-12, "61", F(B, 13), RED, "ma")
    elif kind == "hormuz":
        vgrad(x, y, x2, y2, [(0, (70, 52, 96)), (0.55, (214, 110, 62)), (1, (252, 190, 104))])
        ell(x+w*0.78-17, y+h*0.30-17, x+w*0.78+17, y+h*0.30+17, (255, 228, 164))
        poly([(x, y+h*0.62), (x, y+h*0.34), (x+w*0.24, y+h*0.50), (x+w*0.34, y+h*0.62)], (52, 42, 60))
        poly([(x2, y+h*0.62), (x2, y+h*0.30), (x+w*0.78, y+h*0.48), (x+w*0.68, y+h*0.62)], (46, 38, 56))
        rect(x, y+h*0.62, x2, y2, (16, 52, 84))
        for i in range(5):  # five countable tankers
            cx = x + w*(0.13 + i*0.185); cy = y + h*0.78; s = 0.82 if i in (0, 4) else 1.0
            poly([(cx-19*s, cy), (cx+19*s, cy), (cx+14*s, cy+8*s), (cx-14*s, cy+8*s)], (24, 28, 40))
            rect(cx+9*s, cy-11*s, cx+16*s, cy, (222, 218, 206))
            for dx, fh in [(-11, 20), (-2, 27), (7, 18)]:
                poly([(cx+(dx-5)*s, cy-2), (cx+dx*s+3, cy-(2+fh)*s), (cx+(dx+5)*s, cy-2)], (246, 128, 34))
                poly([(cx+(dx-2.5)*s, cy-2), (cx+dx*s+2, cy-(2+fh*0.6)*s), (cx+(dx+2.5)*s, cy-2)], (255, 214, 110))
            for j in range(5):
                ell(cx-4+j*4, cy-30*s-j*5, cx+8+j*4, cy-22*s-j*5, (70, 66, 72, 110-j*16))
    elif kind == "gambia":
        vgrad(x, y, x2, y2, [(0, (250, 238, 210)), (1, (244, 222, 182))])
        for i, col in enumerate([(196, 34, 42), (22, 84, 160), (22, 140, 74)]):
            cx = x + w*(0.22 + i*0.28); top = y + h*0.30
            ell(cx-26, top-9, cx+26, top+9, col)
            rect(cx-26, top, cx+26, y2-12, col)
            ell(cx-26, y2-21, cx+26, y2-3, tuple(max(0, c-34) for c in col))
            rect(cx-7, top-22, cx+7, top-6, (90, 90, 96))
            ell(cx-6, y+6, cx+6, y+18, WHITE)
            ell(cx-16, top+16, cx+16, top+40, WHITE)
            txt(cx, top+28, ["39%", "35%", "13%"][i], F(B, 12), col, "mm")
    elif kind == "azores":
        vgrad(x, y, x2, y2, [(0, (120, 150, 176)), (1, (196, 212, 220))])
        for i in range(4):
            hx = x+10+i*(w-20)/4; hy = y+h*0.34
            rect(hx, hy, hx+(w-20)/4-8, y+h*0.72, (250, 248, 240))
            poly([(hx-3, hy), (hx+((w-20)/4-8)/2, hy-15), (hx+(w-20)/4-5, hy)], (178, 62, 44))
            rect(hx+8, hy+10, hx+20, hy+24, (70, 96, 120))
        rect(x, y+h*0.66, x2, y2, (52, 110, 150))
        for i in range(14):
            wx = x+rng.uniform(4, w-30); wy = y+h*rng.uniform(0.70, 0.94)
            line(wx, wy, wx+22, wy, (190, 224, 240, 200), 2)
        cx, cy = x+w*0.40, y+h*0.76
        rect(cx-24, cy-8, cx+24, cy+4, RED, None, 1, 4); rect(cx-13, cy-17, cx+11, cy-8, (160, 26, 34), None, 1, 4)
        ell(cx-16, cy+2, cx-6, cy+12, INK); ell(cx+8, cy+2, cx+18, cy+12, INK)
    elif kind == "pope":
        vgrad(x, y, x2, y2, [(0, (168, 205, 240)), (1, (232, 240, 246))])
        ell(x+22, y+8, x+44, y+30, (255, 214, 92))
        cx = x+w*0.62
        poly([(cx-52, y2-8), (cx-52, y+h*0.55), (cx+52, y+h*0.55), (cx+52, y2-8)], (226, 214, 192))
        d.pieslice([(cx-34)*S, (y+h*0.16)*S, (cx+34)*S, (y+h*0.78)*S], 180, 360, fill=(110, 150, 158))
        rect(cx-3, y+4, cx+3, y+h*0.20, (110, 150, 158)); line(cx, y+2, cx, y+12, GOLD, 3); line(cx-5, y+6, cx+5, y+6, GOLD, 3)
        for i in range(6):
            wx = cx-44+i*16; rect(wx, y+h*0.64, wx+7, y+h*0.90, (120, 110, 92))
        poly([(x+18, y2-8), (x+30, y+h*0.22), (x+42, y2-8)], (206, 192, 166))
    elif kind == "shark":
        vgrad(x, y, x2, y2, [(0, (140, 200, 232)), (0.45, (52, 140, 190)), (1, (18, 84, 140))])
        for i in range(10):
            wx = x+rng.uniform(4, w-34); wy = y+h*rng.uniform(0.5, 0.92)
            line(wx, wy, wx+26, wy, (200, 234, 248, 190), 2)
        poly([(x+w*0.42, y+h*0.58), (x+w*0.55, y+h*0.24), (x+w*0.60, y+h*0.58)], (74, 92, 108))
        poly([(x+w*0.16, y+h*0.40), (x+w*0.34, y+h*0.34), (x+w*0.36, y+h*0.44), (x+w*0.18, y+h*0.48)], (250, 196, 60))
        ell(x+w*0.80, y+7, x+w*0.80+20, y+27, (255, 220, 120))
    elif kind == "f1":
        vgrad(x, y, x2, y2, [(0, (28, 34, 70)), (0.6, (96, 70, 110)), (1, (220, 130, 80))])
        rect(x, y+h*0.72, x2, y2, (34, 34, 40))
        for i in range(8): rect(x+6+i*w/8, y+h*0.86, x+6+i*w/8+16, y+h*0.90, WHITE)
        cx, cy = x+w*0.46, y+h*0.70
        poly([(cx-58, cy), (cx-20, cy-10), (cx+8, cy-16), (cx+34, cy-8), (cx+62, cy-2), (cx+62, cy+3), (cx-58, cy+3)], (30, 44, 110))
        poly([(cx-58, cy-16), (cx-44, cy-16), (cx-40, cy), (cx-58, cy)], (30, 44, 110))
        ell(cx-44, cy-4, cx-20, cy+14, INK); ell(cx+34, cy-4, cx+58, cy+14, INK)
        ell(cx-36, cy+2, cx-28, cy+9, (190, 190, 200)); ell(cx+42, cy+2, cx+50, cy+9, (190, 190, 200))
        rect(cx-6, cy-24, cx+14, cy-14, RED)
        for i in range(4):
            for j in range(3):
                rect(x2-34+i*8, y+5+j*8, x2-26+i*8, y+13+j*8, INK if (i+j) % 2 else WHITE)
    elif kind == "convoy":
        vgrad(x, y, x2, y2, [(0, (246, 214, 150)), (1, (240, 196, 140))])
        rect(x, y+h*0.74, x2, y2, (110, 96, 84))
        cx, cy = x+w*0.40, y+h*0.72
        rect(cx-46, cy-16, cx+46, cy+2, (36, 40, 52), None, 1, 6)
        rect(cx-28, cy-32, cx+22, cy-16, (52, 58, 74), None, 1, 6)
        rect(cx-22, cy-29, cx-4, cy-19, SKY); rect(cx+2, cy-29, cx+17, cy-19, SKY)
        ell(cx-34, cy, cx-18, cy+14, INK); ell(cx+20, cy, cx+36, cy+14, INK)
        line(cx-4, cy-46, cx-4, cy-32, INK, 3); line(cx-11, cy-41, cx+3, cy-41, INK, 3)
        for sx, sy in [(0.72, 0.24), (0.82, 0.40), (0.66, 0.46), (0.90, 0.18)]:
            ell(x+w*sx, y+h*sy, x+w*sx+9, y+h*sy+8, (128, 118, 106))
    elif kind == "ai":
        vgrad(x, y, x2, y2, [(0, (18, 26, 52)), (1, (30, 52, 92))])
        for i in range(9):
            px, py = x+rng.uniform(8, w-8), y+rng.uniform(6, h-6)
            ell(px-2, py-2, px+2, py+2, (120, 200, 240))
            line(px, py, x+w/2, y+h/2, (90, 150, 210, 120), 1)
        cx, cy = x+w/2, y+h/2
        d.arc([(cx-17)*S, (cy-30)*S, (cx+17)*S, (cy+4)*S], 180, 360, fill=GOLD, width=int(6*S))
        rect(cx-24, cy-8, cx+24, y2-3, GOLD, None, 1, 5)
        ell(cx-5, cy+2, cx+5, cy+12, NAVY); rect(cx-2, cy+9, cx+2, cy+18, NAVY)
        line(x+w*0.78, y+h*0.24, x+w*0.90, y+h*0.44, RED, 5); line(x+w*0.90, y+h*0.24, x+w*0.78, y+h*0.44, RED, 5)
    elif kind == "india":
        vgrad(x, y, x2, y2, [(0, (250, 226, 190)), (1, (246, 238, 220))])
        cx = x+w*0.36
        d.pieslice([(cx-30)*S, (y+h*0.18)*S, (cx+30)*S, (y+h*0.86)*S], 180, 360, fill=(216, 150, 84))
        rect(cx-42, y+h*0.60, cx+42, y+h*0.68, (196, 128, 66))
        for i in range(7):
            px = cx-36+i*12; rect(px, y+h*0.68, px+6, y+h*0.92, (226, 196, 158))
        rect(cx-46, y+h*0.92, cx+46, y2-2, (196, 128, 66))
        ell(x+w*0.66, y+3, x+w*0.66+30, y+3+30, TEAL)
        txt(x+w*0.66+15, y+18, "33%", F(B, 12), WHITE, "mm")
    elif kind == "cyprus":
        vgrad(x, y, x2, y2, [(0, (190, 220, 242)), (1, (238, 242, 238))])
        cx, cy = x+w/2, y+h*0.58
        rect(cx-44, cy-8, cx+44, y2-2, (240, 240, 244), (150, 156, 166), 2, 4)
        rect(cx-30, cy-14, cx+30, cy-8, (70, 76, 90))
        rect(cx-20, y+2, cx+20, cy-14, WHITE, (170, 176, 186), 1)
        line(cx-10, y+9, cx-3, y+15, GREEN, 3); line(cx-3, y+15, cx+11, y+4, GREEN, 3)
        txt(cx, cy+2, "50 SEATS", F(B, 12), NAVY, "ma")

# ---------------- masthead ----------------
rect(0, 0, 1024, 100, NAVY)
txt(18, 8, "THE WORLD IN ONE DAY · EVERY STORY DATED · SUNDAY, ANY TIME ZONE", F(B, 13), GOLD)
txt(16, 26, "Sunday 6 December 2026", F(SER, 52), WHITE)
rect(842, 10, 1008, 90, RED, None, 1, 6)
txt(925, 16, "DATED STORIES", F(B, 12), (255, 214, 200), "ma")
txt(925, 30, "32", F(B, 36), WHITE, "ma")
txt(925, 72, "6 CONTINENTS", F(B, 11), WHITE, "ma")
rect(0, 100, 1024, 104, RED)

# timeline strip
rect(0, 104, 1024, 128, (238, 231, 214))
txt(16, 109, "SUNDAY IN UTC", F(B, 13), RED)
txt(140, 110, "early Gaza strike · 07:40 shark attack NSW · 12:00 Pope Angelus · 13:00 Abu Dhabi GP · 17:08 Gambia count complete · 23:59 Eisenkot deadline",
    F(R, 11.5), INK)

# stat strip
stats = [("6", "dead in Gaza strike,\n2 of them children"), ("48/61", "Eisenkot bloc seats\nheld / needed"),
         ("5", "tankers ablaze,\nIran claims"), ("39.3%", "Barrow, Gambia final\ncount (Darboe 34.5%)"),
         ("102", "flood incidents,\nAzores (Sun update)"), ("80", "dead in Nigeria Plateau\nattacks, toll rises")]
for i, (n, lab) in enumerate(stats):
    x = 16 + i*166
    rect(x, 134, x+158, 182, CARD, LINE, 1, 7)
    txt(x+10, 137, n, F(B, 24), RED if i % 2 == 0 else NAVY)
    txt(x+10, 164, lab, F(R, 10.5), MUT, spacing=1)

# ---------------- lead cards ----------------
leads = [
    ("gaza", "MIDDLE EAST · GAZA", "Hamas Gaza chief killed in strike",
     "Israel killed Nafiz Sabih, head of Hamas's armed wing, in an overnight Gaza City strike; six died.",
     "Fifth Hamas chief killed; ceasefire strained.", "CONFIRMED", GREEN, "Reuters · Xinhua"),
    ("knesset", "MIDDLE EAST · ISRAEL", "Eisenkot's midnight deadline",
     "His bloc holds 48 of 61 seats needed. He must tell the president by 23:59 Sunday.",
     "A deal could end Netanyahu's rule.", "DEADLINE", PURPLE, "Reuters · AP"),
    ("hormuz", "MIDDLE EAST · HORMUZ", "Iran claims five tankers ablaze",
     "IRGC says five tankers burned on unauthorised routes; AP could not verify it.",
     "A fifth of world oil uses the strait.", "CLAIM", RED, "IRGC · AP · UKMTO"),
    ("gambia", "AFRICA · THE GAMBIA", "Marble count: Barrow wins",
     "Full count Sunday: Barrow 39.3%, Darboe 34.5%. One marble per voter, in a drum.",
     "Third term: 15 years in power.", "CONFIRMED", GREEN, "IEC · Reuters"),
]
for i, (kind, kick, head, body, why, tg, tcol, src) in enumerate(leads):
    x = 16 + i*250; y = 188
    rect(x, y, x+242, y+252, CARD, LINE, 1, 9)
    scene(kind, x+6, y+6, x+236, y+84)
    badge(x+12, y+12, i+1)
    txt(x+12, y+90, kick, F(B, 12), RED)
    hw = wrap(head, F(B, 19), 218); txt(x+12, y+104, hw, F(B, 19), NAVY, spacing=2)
    by = y + 104 + (hw.count("\n")+1)*23 + 3
    bw = wrap(body, F(R, 12), 218); txt(x+12, by, bw, F(R, 12), INK, spacing=2)
    wy = y + 198
    line(x+12, wy, x+12, wy+26, RED, 3)
    txt(x+18, wy, wrap("WHY IT MATTERS  " + why, F(R, 11), 206), F(R, 11), INK, spacing=1)
    tag(x+12, y+228, tg, tcol)
    txt(x+230, y+230, src, F(R, 10.5), MUT, "ra")

# ---------------- mini cards ----------------
minis = [
    ("azores", "EUROPE · PORTUGAL", "Azores floods updated",
     "102 incidents, ~90 displaced, €2m+ damage.", "CONFIRMED", GREEN, "RTP"),
    ("pope", "VATICAN · POPE LEO", "Pope pleads for peace",
     "Sunday Angelus: end Ukraine attacks, aid flooded Gaza.", "REPORTED", ORANGE, "Reuters"),
    ("shark", "OCEANIA · AUSTRALIA", "Surfer killed by shark",
     "Man in his 20s dies at Narooma, NSW; fifth fatal attack of 2026.", "CONFIRMED", GREEN, "NSW Police"),
    ("f1", "SPORT · ABU DHABI", "Verstappen wins finale",
     "Passes Piastri on penultimate lap; Antonelli is champion.", "CONFIRMED", GREEN, "Reuters"),
    ("convoy", "AMERICAS · VENEZUELA", "Machado convoy pelted",
     "Stones hit pilgrimage cars, reported Sunday; nobody hurt.", "REPORTED", ORANGE, "Reuters"),
    ("ai", "WORLD · TECH", "AI found encryption flaws",
     "OpenAI, Anthropic told NSA of flaws.", "REPORTED", ORANGE, "Al Jazeera"),
    ("india", "SOUTH ASIA · INDIA", "Women's quota advances",
     "7 states call ratification sessions; 14 of 28 needed.", "SCHEDULED", PURPLE, "Outlook"),
    ("cyprus", "EUROPE · CYPRUS", "N. Cyprus votes Sunday",
     "227,642 voters choose 50 MPs and local leaders.", "VOTING", TEAL, "Anadolu"),
]
for i, (kind, kick, head, body, tg, tcol, src) in enumerate(minis):
    x = 16 + (i % 4)*250; y = 448 + (i//4)*106
    rect(x, y, x+242, y+98, CARD, LINE, 1, 8)
    scene(kind, x+5, y+5, x+237, y+35)
    badge(x+9, y+7, i+5, NAVY2, 11)
    txt(x+10, y+39, kick, F(B, 10.5), TEAL)
    tag(x+242-10-d.textlength(tg, font=F(B, 10))/S-12, y+37, tg, tcol)
    txt(x+10, y+55, head, F(B, 15.5), NAVY)
    txt(x+10, y+74, wrap(body + " (" + src + ")", F(R, 11), 222), F(R, 11), INK, spacing=1)

# ---------------- map + briefs ----------------
rect(16, 660, 330, 900, (222, 236, 242), LINE, 1, 8)
txt(28, 667, "WHERE SUNDAY HAPPENED", F(B, 12.5), NAVY)
txt(318, 668, "pins 1–12", F(R, 10.5), MUT, "ra")
# rough original world outline (stylised continents)
LAND = (196, 214, 176); LAND2 = (214, 204, 168)
poly([(34, 712), (86, 700), (128, 712), (118, 742), (96, 756), (104, 778), (84, 800), (66, 776), (44, 748)], LAND)      # N America
poly([(92, 806), (118, 800), (128, 832), (112, 876), (98, 884), (90, 840)], LAND2)                                          # S America
poly([(150, 706), (196, 698), (224, 712), (210, 734), (182, 738), (158, 728)], LAND)                                        # Europe
poly([(156, 744), (196, 738), (214, 766), (202, 818), (182, 846), (164, 800), (152, 772)], LAND2)                           # Africa
poly([(216, 706), (292, 700), (316, 726), (298, 756), (262, 762), (244, 786), (228, 752), (212, 732)], LAND)                 # Asia
poly([(272, 816), (312, 810), (320, 838), (296, 856), (274, 842)], LAND2)                                                   # Australia
pins = [(196, 752), (202, 746), (222, 748), (142, 786), (128, 730), (182, 730),
        (308, 850), (230, 758), (104, 814), (176, 712), (252, 766), (206, 736)]
for i, (px, py) in enumerate(pins):
    ell(px-9, py-9, px+9, py+9, RED); txt(px, py, str(i+1), F(B, 10 if i < 9 else 8.5), WHITE, "mm")
txt(28, 880, "Own outline drawing, not to scale.", F(R, 10), MUT)

rect(338, 660, 1008, 900, CARD, LINE, 1, 8)
txt(350, 667, "ALSO ON SUNDAY 6 DECEMBER", F(B, 14), NAVY)
txt(996, 668, "20 more · named sources", F(R, 10.5), MUT, "ra")
briefs = [
    ("13", "SAUDI — Drone hits Faisaliah Tower, Riyadh. Reuters"),
    ("14", "UKRAINE — 127 drones; 13 dead, 62 hurt. Kyiv Ind."),
    ("15", "USA — Schumer won't seek re-election 2028. NYT"),
    ("16", "FINLAND — 109th Independence Day. Yle"),
    ("17", "SLOVENIA — Reform referendum held. Wires"),
    ("18", "LEBANON — Aoun urges calm; 80+ hurt. Anadolu"),
    ("19", "SYRIA — Aleppo to draw 500 MW from Turkey. Reuters"),
    ("20", "SOMALIA — Heavy fighting in Baidoa. Reuters"),
    ("21", "BRAZIL — Court backs Bolsonaro term cut. Reuters"),
    ("22", "USA — Nvidia under investigation. Reuters"),
    ("23", "ECUADOR — El Niño floods: 1 dead. Al Jazeera"),
    ("24", "AUSTRALIA — Bondi vigil; PM speaks. Guardian"),
    ("25", "AUSTRALIA — 1.5m teen Meta accounts cut. ABC"),
    ("26", "AUSTRALIA — 45°C heat in South Australia. ABC"),
    ("27", "NORWAY — Klaebo record 115th win. Reuters"),
    ("28", "SWIM — Douglass 50m free record 22.57. Reuters"),
    ("29", "FOOTBALL — Sunderland beat Newcastle. Reuters"),
    ("30", "GOLF — Puig wins at Sun City. Reuters"),
    ("31", "BANKING — StanChart suspends digital. Reuters"),
    ("32", "BRITAIN — Zelensky arrives for PM talks. Reuters"),
]
for i, (n, b) in enumerate(briefs):
    cx = 350 + (i//10)*332; cy = 692 + (i % 10)*20.5
    ell(cx, cy, cx+17, cy+17, NAVY2); txt(cx+8.5, cy+8.5, n, F(B, 9), WHITE, "mm")
    txt(cx+22, cy+2, b, F(R, 11), INK)

# ---------------- date check + footer ----------------
rect(16, 908, 1008, 954, (253, 240, 238), RED, 2, 7)
txt(28, 914, "DATE CHECK — big stories of 4–5 Dec, NOT Sunday news, so left out:", F(B, 13), RED)
txt(28, 932, "Reko Diq mine, 8 killed (Sat) · Fort Hood execution (Sat) · Fujian tunnel fire, 26 dead (Fri–Sat) · F-16 lost (Fri). Gambia voted Sat; count is Sunday.",
    F(R, 11.5), INK)
rect(16, 960, 1008, 1008, NAVY, None, 1, 7)
txt(28, 966, "Every story above happened, was first reported, or was scheduled on Sunday 6 December 2026 (any time zone).", F(B, 12.5), WHITE)
txt(28, 986, "Tags: CONFIRMED = several outlets · REPORTED = one outlet · CLAIM = one side, unverified · SCHEDULED/VOTING = set for today. All drawings are original.",
    F(R, 11), (190, 208, 232))

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.resize((1024, 1024), Image.LANCZOS).save(out, optimize=True)
print(out, os.path.getsize(out), "bytes")
