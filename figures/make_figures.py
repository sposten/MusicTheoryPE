"""Diagrams for the "Pro Enough" Guide to Music Theory & Songwriting. Hand-written SVG, no dependencies beyond the
guide's own code (engraved music comes from code/build.py). Meaning is never carried by color alone.
Run: uv run --no-project --with verovio --with mido python figures/make_figures.py"""
import sys
from math import cos, sin, pi, log2
from pathlib import Path
OUT = Path(__file__).resolve().parent; sys.path.insert(0, str(OUT.parent / "code"))
import theory as T
from grids import G
BLUE, ORANGE, INK, GRAY, PALE = "#2563eb", "#ea580c", "#0f172a", "#64748b", "#e2e8f0"


def t(x, y, s, size=13, fill=INK, a="middle", w="normal"):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{a}" font-weight="{w}">{str(s).replace("&", "&amp;")}</text>'
def ln(x1, y1, x2, y2, c=INK, w=1.5, d=""):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"' + (f' stroke-dasharray="{d}"' if d else "") + "/>"
def box(x, y, w, h, f="#fff", c=INK, sw=1.2, r=2): return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{f}" stroke="{c}" stroke-width="{sw}"/>'
def dot(x, y, r, f=BLUE, c=BLUE, sw=2): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{f}" stroke="{c}" stroke-width="{sw}"/>'
def path(d, c=BLUE, w=2.5, dash=""): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>"
def save(name, w, h, body):
    (OUT / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Helvetica, Arial, sans-serif"><rect width="{w}" height="{h}" fill="#fff"/>' + "".join(body) + "</svg>\n")
pretty = lambda s: s.replace("#", "♯").replace("b", "♭") if len(s) < 4 else s


def overtones():
    names = "A2 A3 E4 A4 C♯5 E5 G5 A5 B5 C♯6".split(); b = []; x0, w = 70, 58
    for n in range(1, 11):
        f = 110 * n; near = round(12 * log2(f / 440)); cents = 1200 * log2(f / 440) - 100 * near; x = x0 + (n - 1) * w; h = f / 1100 * 170
        off = abs(cents) > 10
        b += [box(x, 215 - h, 34, h, "#fff" if off else BLUE, ORANGE if off else BLUE, 2.5), t(x + 17, 207 - h, f"{f}", 11), t(x + 17, 233, n, 13, w="bold"), t(x + 17, 251, names[n - 1], 12), t(x + 17, 268, f"{cents:+.0f}", 11, GRAY)]
    b += [t(x0 - 10, 233, "partial", 11, GRAY, "end"), t(x0 - 10, 251, "nearest", 11, GRAY, "end"), t(x0 - 10, 268, "cents", 11, GRAY, "end"), t(x0 - 10, 60, "Hz", 12, GRAY, "end"),
          box(85, 18, 14, 14, BLUE, BLUE), t(105, 30, "filled: within 10 cents of a piano key", 12, a="start"), box(345, 18, 14, 14, "#fff", ORANGE, 2.5), t(365, 30, "outlined: noticeably off", 12, a="start")]
    save("fig_overtones", 670, 280, b)


def tuning():
    rows = [("minor third", 6, 5, 3), ("major third", 5, 4, 4), ("perfect fourth", 4, 3, 5), ("perfect fifth", 3, 2, 7), ("minor sixth", 8, 5, 8), ("major sixth", 5, 3, 9)]
    b = [ln(410, 30, 410, 235, INK, 1.5), t(410, 20, "pure ratio", 12)]
    for k, (n, p, q, s) in enumerate(rows):
        y = 48 + k * 34; c = 100 * s - 1200 * log2(p / q); x = 410 + c * 11
        b += [t(120, y + 4, n, 13, a="end"), t(160, y + 4, f"{p}:{q}", 13, GRAY), ln(410, y, x, y, BLUE if abs(c) < 3 else ORANGE, 4, "" if abs(c) < 3 else "6 4"), dot(x, y, 6, BLUE if abs(c) < 3 else "#fff", BLUE if abs(c) < 3 else ORANGE, 2.5),
              t(x + (14 if c >= 0 else -14), y + 4, f"{c:+.1f}", 12, a="start" if c >= 0 else "end")]
    b += [ln(230, 243, 590, 243, GRAY, 1)] + [z for c in (-15, -10, -5, 0, 5, 10, 15) for z in (ln(410 + c * 11, 243, 410 + c * 11, 248, GRAY, 1), t(410 + c * 11, 262, f"{c:+d}" if c else "0", 11, GRAY))]
    b += [t(410, 280, "cents the piano is narrower (−) or wider (+) than the pure ratio", 12, GRAY)]
    save("fig_tuning", 640, 290, b)


def ladders():
    rows = ["lydian", "major", "mixolydian", "dorian", "natural minor", "phrygian", "major pentatonic", "minor pentatonic", "minor blues"]
    lab = {"major": "Major (Ionian)", "natural minor": "Natural minor (Aeolian)"}; deg = "1 ♭2 2 ♭3 3 4 ♯4/♭5 5 ♭6 6 ♭7 7".split(); maj = {0, 2, 4, 5, 7, 9, 11}
    b = [t(212 + k * 36, 22, d, 12, GRAY) for k, d in enumerate(deg)]
    for r, s in enumerate(rows):
        y = 34 + r * 27 + (10 if r > 5 else 0); b.append(t(182, y + 15, lab.get(s, s.capitalize()), 13, a="end"))
        have = {T.INTERVALS[i][1] for i in T.SCALES[s].split()}
        for k in range(12):
            x = 196 + k * 36
            if k in have: b += [box(x, y, 32, 20, BLUE if k in maj else "#fff", BLUE if k in maj else ORANGE, 2.4), t(x + 16, y + 15, "●" if k in maj else "◆", 11, "#fff" if k in maj else ORANGE)]
            else: b.append(box(x, y, 32, 20, "#fff", PALE, 1))
    y = 34 + 9 * 27 + 22; b += [box(196, y, 20, 14, BLUE, BLUE), t(222, y + 12, "● note of the major scale", 12, a="start"), box(400, y, 20, 14, "#fff", ORANGE, 2.4), t(426, y + 12, "◆ altered note", 12, a="start")]
    save("fig_ladders", 640, y + 26, b)


def grid(lines, count, x, y, cw, title=None, mark=4):
    b, n = [], len(count.split())
    if title: b.append(t(x, y - 6, title, 13, a="start", w="bold")); y += 4
    for r, (name, pat) in enumerate(lines.items()):
        b.append(t(x + 68, y + r * 22 + 15, name, 12, a="end"))
        for i, c in enumerate(pat):
            X = x + 76 + i * cw
            b.append(box(X, y + r * 22, cw - 3, 19, "#f1f5f9" if i % (2 * mark) < mark else "#fff", "#cbd5e1", 1))
            if c == "x": b.append(dot(X + (cw - 3) / 2, y + r * 22 + 9.5, 5.5))
            if c == "X": b += [box(X + (cw - 3) / 2 - 7, y + r * 22 + 2.5, 14, 14, ORANGE, ORANGE, 1, 1)]
    for i, c in enumerate(count.split()):
        if c != ".": b.append(t(x + 76 + i * cw + (cw - 3) / 2, y + len(lines) * 22 + 13, c, 11, INK if c.isdigit() else GRAY, w="bold" if c.isdigit() else "normal"))
    return b, y + len(lines) * 22 + 22


def grids():
    b, y = [], 26
    for name, lines in G["pulse"][4]: g, y = grid(lines, G["pulse"][3], 20, y, 34, name); b += g; y += 22
    x0, w = 96, 540; b.append(t(20, y - 6, "Swing", 13, a="start", w="bold")); y += 6
    for lab, f, fill in (("Straight", .5, True), ("Swung", 2 / 3, False)):
        b += [t(88, y + 9, lab, 12, a="end"), ln(x0, y + 5, x0 + w, y + 5, GRAY, 1)]
        for k in range(4): b += [dot(x0 + k * w / 4 + 6, y + 5, 6), dot(x0 + (k + f) * w / 4 + 6, y + 5, 6, BLUE if fill else "#fff", BLUE if fill else ORANGE)]
        y += 26
    b += [t(x0 + k * w / 4 + 6, y + 6, k + 1, 11, w="bold") for k in range(4)]; save("fig_grid", 660, y + 16, b)
    b, y = [], 26
    for gid, cw, m, lab in (("three_two", 40, 3, "3 against 2 (six boxes)"), ("bell", 40, 3, "Seven-stroke bell pattern (twelve boxes)"), ("clave", 17.5, 4, "Son clave, 3-2 (two bars of sixteen)")):
        g, y = grid(G[gid][4][0][1], G[gid][3], 20, y, cw, lab, m); b += g; y += 22
    save("fig_poly", 660, y - 8, b)
    b, y = [], 26
    for gid, cw, m, lab in (("backbeat", 34, 4, "A. Backbeat"), ("four", 34, 4, "B. Four on the floor"), ("halftime", 34, 4, "C. Half-time"), ("twelve", 45, 3, "D. 12/8 sway")):
        g, y = grid(G[gid][4][0][1], G[gid][3], 20, y, cw, lab, m); b += g; y += 22
    save("fig_grooves", 660, y - 8, b)
    b, y = [], 26
    for gid, lab in (("lock_a", "Draft 1: everybody talking"), ("lock_b", "Final: room for a voice")):
        g, y = grid(G[gid][4][0][1], G[gid][3], 20, y, 34, lab); b += g; y += 22
    save("fig_songgroove", 660, y - 8, b)


def circle():
    maj = "C G D A E B G♭ D♭ A♭ E♭ B♭ F".split(); mi = "Am Em Bm F♯m C♯m G♯m E♭m B♭m Fm Cm Gm Dm".split(); sig = ["0", "1♯", "2♯", "3♯", "4♯", "5♯", "6♭", "5♭", "4♭", "3♭", "2♭", "1♭"]
    cx, cy, b = 210, 205, []
    b += [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{GRAY}" stroke-width="1"/>' for r in (180, 122, 78)]
    for k in range(12):
        a = k * pi / 6 - pi / 2; s = a + pi / 12
        b += [ln(cx + 78 * cos(s), cy + 78 * sin(s), cx + 180 * cos(s), cy + 180 * sin(s), PALE, 1.2)]
        hot = k in (11, 0, 1); p = lambda r: (cx + r * cos(a), cy + r * sin(a))
        if hot: x, y = p(147); b.append(dot(x, y - 1, 21, BLUE)); x, y = p(100); b.append(box(x - 19, y - 13, 38, 25, "#fff", ORANGE, 2.4, 4))
        x, y = p(147); b.append(t(x, y + 5, maj[k], 18, "#fff" if hot else INK, w="bold")); x, y = p(100); b.append(t(x, y + 4, mi[k], 13)); x, y = p(60); b.append(t(x, y + 4, sig[k], 11, GRAY))
    b += [dot(430, 90, 9, BLUE), t(448, 95, "I, IV and V of C", 13, a="start"), box(421, 118, 18, 14, "#fff", ORANGE, 2.4), t(448, 130, "vi, ii and iii of C", 13, a="start"),
          t(421, 172, "Clockwise: up a fifth,", 13, GRAY, "start"), t(421, 190, "one more sharp", 13, GRAY, "start"), t(421, 220, "Counterclockwise: up a", 13, GRAY, "start"), t(421, 238, "fourth, one more flat", 13, GRAY, "start")]
    save("fig_circle", 610, 410, b)


def contours():
    shapes = [("Arch", [0, 2, 4, 5, 4, 2, 0]), ("Rising", [0, 1, 1, 3, 3, 4, 6]), ("Falling", [6, 5, 5, 3, 3, 1, 0]), ("Wave", [2, 4, 2, 5, 2, 4, 2]), ("Leap and fill", [0, 5, 4, 3, 2, 1, 2]), ("Hover", [3, 3, 4, 3, 3, 2, 3])]
    b = []
    for k, (n, v) in enumerate(shapes):
        x, y = 20 + (k % 3) * 210, 20 + (k // 3) * 125; b.append(box(x, y, 195, 82, "#fff", PALE, 1.2, 4))
        pts = [(x + 18 + i * 26.5, y + 72 - h * 10) for i, h in enumerate(v)]; b.append(path("M" + " L".join(f"{a:.0f} {c:.0f}" for a, c in pts), GRAY, 1.5)); hi = max(v)
        b += [dot(a, c, 5, ORANGE if h == hi and v.count(hi) == 1 else BLUE, ORANGE if h == hi and v.count(hi) == 1 else BLUE) if not (h == hi and v.count(hi) == 1) else box(a - 6, c - 6, 12, 12, ORANGE, ORANGE, 1, 0) for (a, c), h in zip(pts, v)]
        b.append(t(x + 97, y + 101, n, 13, w="bold"))
    save("fig_contours", 650, 262, b)


def forms():
    F_ = [("12-bar blues", [("A", 4), ("A′", 4), ("B", 4)]), ("AABA", [("A", 8), ("A", 8), ("B", 8), ("A", 8)]), ("Strophic", [("V", 8), ("V", 8), ("V", 8), ("V", 8)]),
          ("Verse–chorus", [("V", 8), ("C", 8), ("V", 8), ("C", 8), ("Br", 8), ("C", 8)]), ("With a pre-chorus", [("V", 8), ("P", 4), ("C", 8), ("V", 8), ("P", 4), ("C", 8), ("Br", 8), ("C", 8)]), ("Build and drop", [("In", 8), ("Bld", 8), ("DROP", 16), ("Brk", 8), ("Bld", 8), ("DROP", 16)])]
    b, k = [], 8.0
    for r, (n, parts) in enumerate(F_):
        x, y = 140, 14 + r * 38; b.append(t(130, y + 19, n, 13, a="end"))
        for lab, bars in parts:
            hot = lab in ("C", "DROP") or (n == "AABA" and lab == "B"); w = bars * k
            b += [box(x, y, w - 3, 28, BLUE if hot else "#fff", BLUE if hot else GRAY, 1.6, 3), t(x + w / 2 - 1.5, y + 19, lab, 12 if w > 40 else 11, "#fff" if hot else INK, w="bold" if hot else "normal")]; x += w
    b.append(t(140, 14 + 6 * 38 + 12, "Width = number of bars. Filled = the part people wait for.", 12, GRAY, "start")); save("fig_forms", 660, 266, b)


def arrangement():
    from song import arrange
    trk, table = arrange(); W = 8.4; x0 = 70; b = []; total = sum(n for _, n, _, _ in table)
    short = {"Intro": "In", "Pre 1": "Pre", "Pre 2": "Pre", "Tag": "T", "Outro": "O"}
    for lab, n, _, st in table:
        x = x0 + float(st) * W; b += [box(x, 10, n * W - 2, 24, "#f1f5f9", GRAY, 1, 2), t(x + n * W / 2 - 1, 26, short.get(lab, lab.replace("Chorus", "Ch").replace("Verse", "V")), 11, w="bold")]
    for r, (n, ev) in enumerate(trk.items()):
        y = 44 + r * 26; b.append(t(x0 - 8, y + 15, n, 12, a="end")); on = {int(e[0]) for e in ev}
        for k in range(total): b.append(box(x0 + k * W, y, W - 1.4, 19, BLUE if k in on else "#fff", BLUE if k in on else PALE, 1, 1))
    y = 44 + 6 * 26 + 8; dens = [sum(1 for ev in trk.values() for e in ev if int(e[0]) == k) for k in range(total)]; m = max(dens)
    pts = [(x0 + (k + .5) * W, y + 62 - d / m * 54) for k, d in enumerate(dens)]
    b += [path("M" + " L".join(f"{a:.1f} {c:.1f}" for a, c in pts), ORANGE, 2.2), ln(x0, y + 63, x0 + total * W, y + 63, GRAY, 1), t(x0 - 8, y + 34, "notes", 11, GRAY, "end"), t(x0 - 8, y + 47, "per bar", 11, GRAY, "end")]
    b += [z for k in range(0, 65, 8) for z in (t(x0 + k * W, y + 78, k + 1 if k < 64 else "", 10, GRAY),)] + [t(x0 + total * W / 2, y + 94, "bar number", 11, GRAY)]
    save("fig_arrangement", 630, y + 102, b)


def ranges():
    R = [("Soprano (choir)", 60, 81), ("Alto", 55, 74), ("Tenor", 48, 67), ("Bass voice", 40, 60), ("Comfortable group singalong", 57, 74), ("“Never Changed the Lock”", 62, 76), ("Guitar, open strings to 12th fret", 40, 76), ("4-string bass, to 12th fret", 28, 55), ("Piano", 21, 108)]
    x = lambda m: 225 + (m - 20) * 4.7; b = []
    for o in range(1, 9): b += [ln(x(12 * (o + 1)), 14, x(12 * (o + 1)), 14 + 9 * 26, PALE, 1.2), t(x(12 * (o + 1)), 14 + 9 * 26 + 16, f"C{o}", 11, GRAY)]
    b += [ln(x(60), 14, x(60), 14 + 9 * 26, GRAY, 1.6, "4 3"), t(x(60), 14 + 9 * 26 + 32, "middle C", 11)]
    nm = lambda m: "C C♯ D E♭ E F F♯ G A♭ A B♭ B".split()[m % 12] + str(m // 12 - 1)
    for r, (n, lo, hi) in enumerate(R):
        y = 18 + r * 26; v = r in (4, 5); b += [t(200, y + 13, n, 11.5, a="end"), box(x(lo), y + 2, x(hi) - x(lo), 14, "#fff" if v else BLUE, ORANGE if v else BLUE, 2.4, 3)]
        b += [t(x(lo) - 4, y + 13, nm(lo), 10, GRAY, "end") if lo > 25 else "", t(x(hi) + 4, y + 13, nm(hi), 10, GRAY, "start") if hi < 100 else ""]
    save("fig_ranges", 670, 292, b)


for f in (overtones, tuning, ladders, grids, circle, contours, forms, arrangement, ranges): f()
print("figures written")
