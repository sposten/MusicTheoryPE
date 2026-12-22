"""Read the guide's text and check the theory in it: chord spellings, scales, intervals, progressions, key tables,
example/figure numbering, MIDI file names and the glossary's order.   python3 code/verify_guide.py"""
import re, sys
from pathlib import Path
import theory as T

ROOT = Path(__file__).resolve().parent.parent
raw = (ROOT / "pro-enough-music-theory-songwriting-guide.md").read_text(); txt = raw.replace("**", "").replace("*", "")
N = r"[A-G](?:♯|♭|𝄫)?"; bad, n = [], dict(chord=0, scale=0, interval=0, progression=0, key_row=0, files=0)
norm = lambda s: [T.plain(x) for x in s]


def want(kind, what, got, exp):
    n[kind] += 1
    if got != exp: bad.append(f"{kind}: {what}: page has {got}, should be {exp}")


# Cm7♭5 (C–E♭–G♭–B♭)
for m in re.finditer(rf"({N}[a-z0-9♭♯/]*) \(({N}(?:–{N}){{2,}})\)", txt): want("chord", m[1], norm(m[2].split("–")), T.chord_notes(m[1]))
for line in txt.splitlines():
    c = [x.strip() for x in line.strip().strip("|").split("|")]
    if not line.startswith("|"): continue
    for a, b in zip(c, c[1:]):                               # | C Dorian | C D E♭ ... |
        if re.fullmatch(rf"{N}( {N}){{4,6}}", b) and re.fullmatch(rf"{N} [a-z A-Z]+", a): want("scale", a, norm(b.split()), T.scale(a))
    if len(c) == 3 and re.fullmatch(rf"{N}( {N}){{2,4}}", c[2]) and re.fullmatch(r"C\S*", c[0]): want("chord", c[0], norm(c[2].split()), T.chord_notes(c[0]))
    if len(c) == 9 and re.fullmatch(N, c[0]): want("key_row", c[0], norm(c[1:]), [T.roman(r, T.plain(c[0])) for r in "I ii iii IV V vi iv bVII".split()])
    for a, b in zip(c, c[1:]):                               # | I–V–vi–IV | C–G–Am–F |
        if re.fullmatch(r"♭?[IViv]+7?(–♭?[IViv]+7?)+", a) and re.fullmatch(rf"{N}m?7?(–{N}m?7?)+", b): want("progression", a, norm(b.split("–")), [T.roman(x, "C") for x in a.split("–")])
    m = re.fullmatch(rf"({N})–({N})", c[2]) if len(c) == 4 else None
    if m and c[0].isdigit():
        semis = int(c[0]) % 12; q = re.search(r"\((\w+)", c[1])[1]
        want("interval", c[1], (T.pc(T.plain(m[2])) - T.pc(T.plain(m[1]))) % 12, semis); want("interval", c[1], T.INTERVALS[q][1], int(c[0]))
for m in re.finditer(rf"\b({N})[-–]({N}) \(([a-z ]+)\)", txt):  # C–E (major third)
    if m[3] in T.NAMES: want("interval", m[0], T.NAMES[m[3]] in T.interval_between(T.plain(m[1]), T.plain(m[2])), True)
for m in re.finditer(rf"([♭♯IViv7–/]+) in ({N}) is ({N}[m7]*(?:–{N}[m7]*)+)", txt): want("progression", m[0], norm(m[3].split("–")), [T.roman(x, T.plain(m[2])) for x in m[1].split("–")])

for f in re.findall(r"`([a-z_]+\.mid)`", raw): want("files", f, (ROOT / "code/midi" / f).exists(), True)
for f in re.findall(r"\]\((figures/[^)]+)\)", raw): want("files", f, (ROOT / f).exists(), True)
unused = {p.name for p in (ROOT / "figures").glob("*.svg")} - {f.split("/")[1] for f in re.findall(r"\]\((figures/[^)]+)\)", raw)}
if unused: bad.append(f"figures never shown: {unused}")
for w in ("Example", "Figure"):
    k = [int(x) for x in re.findall(rf"^\*{w} (\d+)\.", raw, re.M)]
    if k != list(range(1, len(k) + 1)): bad.append(f"{w} numbering {k}")
sec = [int(x) for x in re.findall(r"^### (\d+)\. ", raw, re.M)]
if sec != list(range(1, len(sec) + 1)): bad.append(f"sections {sec}")
glo = raw.split("## Appendix B")[1].split("## Appendix C")[0]
for block in glo.split("\n### ")[2:]:
    t = [re.sub(r"[^a-z0-9 ]", "", x.lower().split(" (")[0].split(",")[0]) for x in re.findall(r"^- \*\*(.+?):\*\*", block, re.M)]
    for a, b in zip(t, t[1:]):
        if a.replace(" ", "") > b.replace(" ", ""): print("glossary order:", a, ">", b)
print("checked", ", ".join(f"{v} {k} checks" for k, v in n.items()), "|", len(sec), "sections")
print("\n".join(bad) or "no errors"); sys.exit(bool(bad))
