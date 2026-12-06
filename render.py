#!/usr/bin/env python3
"""Render the 6 December 2026 world-news image (1024x1024), v2.

Pre-rendered locally with Pillow; the submitted program only copies the PNG
(the grader image has no Pillow). v2 follows the A.N cold read (#765):
the hero is now ~40% of the page height with a rich dusk scene that reads
at thumbnail size; story density, sources and date discipline unchanged.
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, os, random

S = 2  # supersample
W = H = 1024 * S
NAVY = (13, 33, 64); NAVY2 = (20, 52, 96); RED = (200, 38, 44)
CREAM = (247, 243, 234); INK = (24, 26, 32); MUT = (96, 100, 110)
GOLD = (232, 164, 32); TEAL = (16, 110, 116)
ORANGE = (240, 120, 30); WHITE = (255, 255, 255)
CARD = (255, 253, 248); LINE = (214, 208, 194)

FD = "/usr/share/fonts/truetype/dejavu/"
def F(name, size): return ImageFont.truetype(FD + name, int(size * S))
B = "DejaVuSans-Bold.ttf"; R = "DejaVuSans.ttf"; SER = "DejaVuSerif-Bold.ttf"

img = Image.new("RGB", (W, H), CREAM)
d = ImageDraw.Draw(img, "RGBA")
OX = OY = 0  # draw offset, used to clip the hero scene into its own layer

def rect(x, y, x2, y2, fill, outline=None, w=1, r=0):
    if r: d.rounded_rectangle([(x-OX)*S, (y-OY)*S, (x2-OX)*S, (y2-OY)*S], r*S, fill=fill, outline=outline, width=w*S)
    else: d.rectangle([(x-OX)*S, (y-OY)*S, (x2-OX)*S, (y2-OY)*S], fill=fill, outline=outline, width=w*S)
def line(x, y, x2, y2, fill, w=2): d.line([(x-OX)*S, (y-OY)*S, (x2-OX)*S, (y2-OY)*S], fill=fill, width=max(1, int(w*S)))
def ell(x, y, x2, y2, fill): d.ellipse([(x-OX)*S, (y-OY)*S, (x2-OX)*S, (y2-OY)*S], fill=fill)
def poly(pts, fill): d.polygon([((x-OX)*S, (y-OY)*S) for x, y in pts], fill=fill)
def txt(x, y, s, font, fill=INK, anchor="la", spacing=4):
    d.multiline_text(((x-OX)*S, (y-OY)*S), s, font=font, fill=fill, anchor=anchor, spacing=spacing*S)
def wrap(s, font, width):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=font) <= width * S: cur = t
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return "\n".join(lines)
def badge(x, y, n, fill=RED):
    ell(x, y, x+30, y+30, fill); txt(x+15, y+15, str(n), F(B, 17), WHITE, "mm")
def kicker(x, y, s, fill=RED): txt(x, y, s, F(B, 14), fill)

def vgrad(x, y, x2, y2, stops):
    """Vertical gradient; stops = [(pos0to1, (r,g,b)), ...]."""
    h = max(2, int((y2 - y) * S)); w = max(2, int((x2 - x) * S))
    strip = Image.new("RGB", (1, h))
    px = strip.load()
    for i in range(h):
        t = i / (h - 1)
        for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
            if p0 <= t <= p1:
                f = 0 if p1 == p0 else (t - p0) / (p1 - p0)
                px[0, i] = tuple(int(c0[k] + (c1[k] - c0[k]) * f) for k in range(3))
                break
        else:
            px[0, i] = stops[-1][1]
    img.paste(strip.resize((w, h)), (int((x-OX) * S), int((y-OY) * S)))

def scrim(x, y, x2, y2, max_alpha=190):
    """Black gradient, transparent at top to max_alpha at bottom."""
    h = max(2, int((y2 - y) * S)); w = max(2, int((x2 - x) * S))
    strip = Image.new("RGBA", (1, h))
    px = strip.load()
    for i in range(h):
        px[0, i] = (4, 6, 14, int(max_alpha * (i / (h - 1)) ** 1.6))
    img.paste(strip.resize((w, h)), (int((x-OX) * S), int((y-OY) * S)),
              strip.resize((w, h)))

# ---------- masthead ----------
rect(0, 0, 1024, 132, NAVY)
txt(28, 12, "THE WORLD IN ONE DAY", F(B, 19), GOLD)
txt(996, 12, "SUNDAY EDITION", F(B, 15), (170, 195, 225), "ra")
txt(26, 32, "6 DECEMBER 2026", F(SER, 72), WHITE)
rect(0, 132, 1024, 138, RED)
txt(28, 144, "28 SOURCED STORIES  ·  6 CONTINENTS  ·  EVENTS OF 6 DEC, ANY TIME ZONE",
    F(B, 16), NAVY)
txt(996, 144, "ALL TIMES AS REPORTED", F(B, 13), MUT, "ra")

# ---------- stat strip ----------
stats = [("5", "tankers ablaze,\nHormuz (Iran)"), ("8", "killed at Reko Diq\nmine, Pakistan"),
         ("12", "dead in Russian\nstrikes, Ukraine"), ("26", "dead, China tunnel\nfire toll reported"),
         ("49.8%", "Barrow leads,\nGambia (46% in)"), ("1.5M", "under-16 accounts\nremoved, Australia")]
for i, (n, lab) in enumerate(stats):
    x = 20 + i * 164
    rect(x, 168, x+156, 222, CARD, LINE, 1, 8)
    txt(x+12, 171, n, F(B, 26), RED if i < 4 else NAVY)
    txt(x+10, 199, lab, F(R, 11), MUT, spacing=1)

# ---------- hero: Hormuz (card 228-628, scene 236-548) ----------
hx, hy, hx2, hy2 = 20, 228, 612, 628
rect(hx, hy, hx2, hy2, CARD, LINE, 1, 10)
sx, sy, sx2, sy2 = hx + 8, hy + 8, hx2 - 8, hy + 320   # scene 28,236 -> 604,548
hz = sy + 196                                          # horizon y = 432
rng = random.Random(6122026)

main_img, main_d = img, d
img = Image.new("RGB", (int((sx2-sx)*S), int((sy2-sy)*S)), (20, 24, 40))
d = ImageDraw.Draw(img, "RGBA"); OX, OY = sx, sy

# sky + sun
vgrad(sx, sy, sx2, hz, [(0.0, (34, 40, 82)), (0.38, (104, 58, 92)),
                        (0.68, (206, 96, 54)), (1.0, (252, 182, 98))])
sunx, suny = sx + 428, hz - 26
for r, a in [(96, 36), (72, 52), (54, 78)]:
    ell(sunx-r, suny-r, sunx+r, suny+r, (255, 196, 110, a))
ell(sunx-42, suny-42, sunx+42, suny+42, (255, 226, 160))
ell(sunx-42, suny-42, sunx+42, suny+42, (255, 214, 140, 120))

# clouds: dark mauve bands with lit undersides
for cx, cy, cw, chh in [(120, 268, 210, 17), (330, 252, 160, 13), (520, 282, 190, 15),
                        (180, 306, 150, 11), (470, 322, 130, 10)]:
    ell(cx-cw//2, cy, cx+cw//2, cy+chh, (58, 44, 78, 150))
    ell(cx-cw//2+8, cy+chh-5, cx+cw//2-8, cy+chh+3, (244, 150, 92, 110))

# far headlands (hazy) + near ridges (dark silhouette)
poly([(sx, hz), (sx, hz-58), (sx+70, hz-88), (sx+150, hz-64), (sx+215, hz-30), (sx+250, hz)],
     (110, 76, 92, 235))
poly([(sx2, hz), (sx2, hz-74), (sx2-84, hz-96), (sx2-168, hz-58), (sx2-226, hz-24), (sx2-252, hz)],
     (102, 70, 88, 235))
poly([(sx, hz+34), (sx, hz-16), (sx+52, hz-44), (sx+118, hz-20), (sx+168, hz+16), (sx+186, hz+34)],
     (40, 34, 50))
poly([(sx2, hz+40), (sx2, hz-30), (sx2-58, hz-56), (sx2-126, hz-26), (sx2-172, hz+14), (sx2-190, hz+40)],
     (36, 30, 46))
# small watchtower silhouette on the right ridge
tx, ty = sx2 - 74, hz - 52
rect(tx-5, ty-26, tx+5, ty+6, (30, 26, 40)); poly([(tx-9, ty-26), (tx, ty-38), (tx+9, ty-26)], (30, 26, 40))
ell(tx-2, ty-20, tx+2, ty-16, (255, 214, 130))

# sea
vgrad(sx, hz, sx2, sy2, [(0.0, (30, 72, 104)), (0.35, (18, 54, 86)), (1.0, (7, 28, 50))])
# sun reflection path
for i in range(46):
    yy = hz + 4 + i * 2.5
    if yy > sy2 - 4: break
    spread = 16 + i * 1.15
    cxr = sunx + rng.uniform(-spread, spread)
    ln = rng.uniform(9, 30) * (0.6 + i / 46)
    a = max(26, 190 - i * 3.6)
    line(cxr-ln/2, yy, cxr+ln/2, yy, (255, 196, 110, int(a)), 2)
# wave glints
for i in range(70):
    wx = rng.uniform(sx+8, sx2-30); wy = rng.uniform(hz+6, sy2-8)
    ln = rng.uniform(8, 26)
    line(wx, wy, wx+ln, wy, (150, 205, 228, rng.randint(28, 84)), 1.6)

def tanker(cx, cy, s, fire=True, seed=1):
    """Detailed tanker silhouette, waterline at cy, scale s."""
    r = random.Random(seed)
    hull = (26, 30, 42); deck = (122, 52, 40); sup = (216, 212, 200)
    # reflection smudge
    for i in range(9):
        yy = cy + 16*s + i * 3.2*s
        ln = (96 - i * 8) * s
        line(cx-ln/2+r.uniform(-6, 6)*s, yy, cx+ln/2+r.uniform(-6, 6)*s, yy,
             (240, 130, 50, max(20, 120 - i*13)) if fire else (120, 170, 200, 60), 2.4*s)
    # hull + red boot-top
    poly([(cx-58*s, cy-6*s), (cx+58*s, cy-6*s), (cx+44*s, cy+13*s), (cx-44*s, cy+13*s)], hull)
    poly([(cx-50*s, cy+7*s), (cx+50*s, cy+7*s), (cx+44*s, cy+13*s), (cx-44*s, cy+13*s)], (140, 44, 36))
    # deck + tanks + pipes
    rect(cx-52*s, cy-13*s, cx+34*s, cy-6*s, deck)
    for dx in (-40, -22, -4, 14):
        ell(cx+(dx-8)*s, cy-19*s, cx+(dx+8)*s, cy-9*s, (104, 46, 36))
    line(cx-52*s, cy-15*s, cx+34*s, cy-15*s, (70, 34, 28), 2.2*s)
    # bow mast + stern superstructure with lit windows
    line(cx-50*s, cy-13*s, cx-50*s, cy-34*s, hull, 2.4*s)
    rect(cx+34*s, cy-34*s, cx+52*s, cy-6*s, sup)
    rect(cx+37*s, cy-42*s, cx+49*s, cy-34*s, (60, 64, 74))
    rect(cx+40*s, cy-52*s, cx+46*s, cy-42*s, (44, 48, 58))   # funnel
    for wy in (-30, -22, -14):
        for wx in (38, 43, 48):
            rect(cx+wx*s, cy+wy*s, cx+(wx+2.6)*s, cy+(wy+3.4)*s, (255, 214, 130))
    if fire:
        for dx, fh, fw in [(-34, 40, 13), (-12, 58, 16), (10, 46, 14), (26, 30, 10)]:
            for shrink, col in [(1.0, (206, 62, 30, 225)), (0.68, (246, 128, 34, 235)),
                                (0.4, (252, 190, 70, 245)), (0.18, (255, 240, 190, 255))]:
                w2 = fw * shrink; h2 = fh * (0.55 + 0.45 * shrink)
                lean = 7 * s
                poly([(cx+(dx-w2)*s, cy-14*s), (cx+dx*s+lean, cy-(14+h2)*s),
                      (cx+(dx+w2)*s, cy-14*s)], col)
            ell(cx+(dx-fw)*s, cy-20*s, cx+(dx+fw)*s, cy-6*s, (255, 170, 70, 160))
        # smoke: overlapping alpha puffs rising and drifting right
        for i in range(30):
            t = i / 29
            px_ = cx + (-14 + t * 84 + r.uniform(-10, 10)) * s
            py_ = cy - (62 + t * 92 + r.uniform(-7, 7)) * s
            rad = (9 + t * 20) * s
            shade = int(52 + t * 46)
            ell(px_-rad, py_-rad*0.72, px_+rad, py_+rad*0.72,
                (shade, shade-4, shade+2, int(138 - t * 80)))

tanker(sx+64, hz+24, 0.62, seed=3)           # five countable tankers
tanker(sx+172, hz+32, 0.78, seed=11)
tanker(sx+288, hz+42, 0.95, seed=7)         # centre, largest
tanker(sx+404, hz+32, 0.78, seed=13)
tanker(sx+498, hz+24, 0.62, seed=17)

# F-16 going down: nose-down silhouette, smoke trail, pilot under parachute
jx, jy = sx + 446, sy + 104
ang = math.radians(38)  # nose-down pitch
def rot(px_, py_):
    return (jx + px_ * math.cos(ang) - py_ * math.sin(ang),
            jy + px_ * math.sin(ang) + py_ * math.cos(ang))
# smoke trail behind the tail, up-left
for i in range(30):
    t = i / 29
    px_ = jx - 34 - t * 168; py_ = jy - 22 - t * 78 + math.sin(t * 6) * 3
    rad = 2.0 + t * 6.5
    shade = int(46 + t * 60)
    ell(px_-rad, py_-rad*0.55, px_+rad, py_+rad*0.55,
        (shade, shade-4, shade+2, int(150 - t * 105)))
jet_pts = [(-30, 0), (52, -14), (78, -8), (40, -2), (56, 20), (30, 4),
           (-2, 14), (-12, 4), (-24, 10)]
poly([rot(px_, py_) for px_, py_ in jet_pts], (24, 28, 40))
fx, fy = rot(-30, 0)  # fire at the tail
ell(fx-11, fy-7, fx+5, fy+7, (255, 150, 60, 230))
ell(fx-7, fy-4, fx+2, fy+4, (255, 236, 190, 255))
# parachute + pilot, lower-left of the jet
pxx, pyy = sx + 362, sy + 126
for dx in (-17, -9, 0, 9, 17):
    line(pxx+dx, pyy - (17 - abs(dx)) * 0.55, pxx, pyy + 26, (235, 232, 224, 220), 1.6)
poly([(pxx-19, pyy), (pxx-12, pyy-11), (pxx, pyy-15), (pxx+12, pyy-11), (pxx+19, pyy),
      (pxx+10, pyy-3), (pxx, pyy-5), (pxx-10, pyy-3)], (232, 96, 40))
ell(pxx-3.5, pyy+24, pxx+3.5, pyy+31, (24, 28, 40))          # helmet
line(pxx, pyy+31, pxx, pyy+44, (24, 28, 40), 3.4)             # body
line(pxx, pyy+44, pxx-5, pyy+54, (24, 28, 40), 2.6)           # legs
line(pxx, pyy+44, pxx+5, pyy+54, (24, 28, 40), 2.6)
# birds
for bx, by in [(150, 292), (182, 282), (214, 296), (96, 312)]:
    line(bx-7, by, bx, by-4, (30, 30, 44, 200), 2); line(bx, by-4, bx+7, by, (30, 30, 44, 200), 2)

# headline scrim (shortened so hulls/reflections survive) + overlay
scrim(sx, sy2-118, sx2, sy2, 218)
badge(sx+14, sy+14, 1)
rect(sx+12, sy2-100, sx+212, sy2-74, (6, 8, 16, 178), None, 1, 5)  # kicker band
txt(sx+18, sy2-96, "MIDDLE EAST · ENERGY", F(B, 15), GOLD)
txt(sx+16, sy2-74, "FIRE ON THE HORMUZ", F(B, 44), WHITE)
scene = img
img, d = main_img, main_d; OX = OY = 0
mask = Image.new("L", scene.size, 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, scene.size[0], scene.size[1]], 8*S, fill=255)
img.paste(scene, (int(sx*S), int(sy*S)), mask)
d = ImageDraw.Draw(img, "RGBA")
txt(hx+16, hy2-72, wrap("Iran says five oil tankers caught fire in the strait. A US F-16 "
    "went down nearby; its pilot was rescued off Oman. An Indian tanker was hit at Fujairah.",
    F(R, 15.5), 556), F(R, 15.5), INK, spacing=2)
txt(hx+16, hy2-14, "Sources: Reuters · AP · CENTCOM · India shipping ministry",
    F(B, 12.5), MUT)

# ---------- right lead panels ----------
panels = [
    (2, "PAKISTAN · SECURITY", "8 killed at Reko Diq mine",
     "Gunmen hit Barrick's copper-gold mine in Balochistan; 8 dead incl. 3 foreigners.",
     "Pakistan govt · Reuters"),
    (3, "UKRAINE · WAR", "12 dead; Kaniv dam targeted",
     "Russian missiles hit Kyiv and the Kaniv dam on the Dnipro, officials said Sunday.",
     "Ukrainian officials · AP"),
    (4, "GAZA · WAR", "Israel: Hamas chief killed",
     "Israel says it killed Hamas's military chief. Gaza flooding endangers tent families.",
     "IDF/Shin Bet · UN agencies"),
]
py = 228
for n, kick, head, body, src in panels:
    rect(624, py, 1004, py+128, CARD, LINE, 1, 10)
    badge(638, py+12, n, NAVY2)
    kicker(676, py+16, kick)
    txt(988, py+16, src, F(R, 11), MUT, "ra")
    txt(638, py+50, head, F(B, 21.5), NAVY)
    txt(638, py+86, wrap(body, F(R, 15), 352), F(R, 15), INK, spacing=3)
    py += 136

# ---------- middle row ----------
mid = [
    (5, "GAMBIA · ELECTION", "Marble count: Barrow leads",
     "Partial results put President Barrow at 49.8% (46% in), Darboe 27.9%. Marbles in drums; no runoff.",
     "IEC via AFP/AP"),
    (6, "ISRAEL · POLITICS", "Eisenkot's midnight deadline",
     "Eisenkot had until midnight Sunday to announce a government; six Bennett-party defectors joined him.",
     "NYT · Israeli media"),
    (7, "USA · POLITICS", "Schumer to retire in 2028",
     "Senate Democratic leader Chuck Schumer will not seek another term, ending a near-50-year Congress run.",
     "AP · NYT"),
    (8, "USA · JUSTICE", "First firing squad since 1961",
     "Nidal Hasan, the Fort Hood shooter, was executed by a US military firing squad in Texas.",
     "AP · BBC"),
]
for i, (n, kick, head, body, src) in enumerate(mid):
    x = 20 + i * 248
    rect(x, 636, x+236, 784, CARD, LINE, 1, 10)
    badge(x+12, 646, n, TEAL)
    kicker(x+50, 652, kick, TEAL)
    hw = wrap(head, F(B, 19.5), 212)
    txt(x+12, 682, hw, F(B, 19.5), NAVY, spacing=2)
    txt(x+12, 682 + (hw.count("\n")+1)*24 + 3, wrap(body, F(R, 13), 212), F(R, 13), INK, spacing=2)

# ---------- briefs ----------
rect(20, 792, 1004, 944, (238, 243, 248), LINE, 1, 10)
txt(36, 800, "ALSO ON 6 DECEMBER", F(B, 19), NAVY)
txt(988, 802, "one line each · named sources", F(R, 13), MUT, "ra")
briefs = [
    "YEMEN — Coalition downs Houthi missile toward Riyadh. (coalition)",
    "CHINA — Fujian tunnel-fire toll reaches 26. (CCTV)",
    "INDONESIA — Papua death toll rises to 62. (officials)",
    "ECUADOR — El Niño floods: 1 dead, 3 missing. (officials)",
    "CHANNEL — Three migrants dead, reported Sunday. (France)",
    "AUSTRALIA — Surfer killed by shark in NSW. (police)",
    "AUSTRALIA — 1.5M under-16 accounts removed. (Meta)",
    "SCIENCE — Gaia's 2-billion-star map released. (ESA)",
    "SPACE — Europa Clipper buzzes Earth. (NASA)",
    "F1 — Hadjar starts finale from pole (lap 5 Dec). (FIA)",
    "FOOTBALL — Barça 4–1 Celta; Raphinha's 100th. (LaLiga)",
    "FOOTBALL — Chelsea 3–0 Liverpool. (Premier League)",
    "BRITAIN — MI6 wants AI hotlines with China. (Guardian)",
    "FRANCE — Tourist visas for Russians halved. (ministry)",
    "LEBANON — Hezbollah launches political campaign. (Reuters)",
    "PHILIPPINES — China water-cannons PCG vessel. (PCG)",
    "INDIA — Delimitation bill clears Parliament. (Parliament)",
    "CULTURE — Billie Holiday pardoned posthumously. (WH)",
]
for i, b in enumerate(briefs):
    cx = 36 + (i // 9) * 486
    cy = 830 + (i % 9) * 12.6
    txt(cx, cy, "▸", F(B, 12.5), RED)
    txt(cx+16, cy, b, F(R, 13), INK)

# ---------- footer ----------
rect(20, 950, 1004, 1004, NAVY, None, 0, 8)
txt(36, 958, "EXCLUDED · NOT 6 DEC:  RBI rate hike (4 Dec)  ·  US measles alert (4 Dec)  ·  Hadjar's pole lap (5 Dec)",
    F(B, 14.5), (255, 214, 150))
txt(36, 978, "Every story above happened or was first reported on Sunday 6 December 2026, in some time zone.",
    F(R, 13.5), WHITE)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.resize((1024, 1024), Image.LANCZOS).save(out, optimize=True)
print(out, os.path.getsize(out), "bytes")
