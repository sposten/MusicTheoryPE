"""Drum and rhythm grids: x = hit, X = accent, . = nothing. steps = how many boxes make one bar."""
from fractions import Fraction as F
from notation import ROOT, save_midi

GM = {"Kick": 36, "Snare": 38, "Hat": 42, "Open hat": 46, "Clap": 39, "Shaker": 70, "Bell": 56, "Clave": 75, "Low": 64, "High": 63, "Ride": 51, "Rim": 37, "Hits": 63}
G = dict(
    pulse=("Straight, then pushed", 88, 16, "1 e & a 2 e & a 3 e & a 4 e & a", [
        ("Straight", {"Hits": "x...x...x...x..."}), ("Off-beats", {"Hits": "..x...x...x...x."}), ("Pushed", {"Hits": "x..x..x...x..x.."})]),
    three_two=("Three against two", 60, 6, "1 2 3 4 5 6", [("Together", {"High": "x.x.x.", "Low": "x..x.."})]),
    bell=("Standard bell pattern", 100, 12, "1 . . 2 . . 3 . . 4 . .", [("", {"Bell": "x.x.xx.x.x.x", "Low": "x..x..x..x.."})]),
    clave=("Son clave, 3-2", 92, 32, "1 e & a 2 e & a 3 e & a 4 e & a 1 e & a 2 e & a 3 e & a 4 e & a", [("", {"Clave": "x.....x.....x.......x...x......."})]),
    backbeat=("Backbeat", 96, 16, "1 e & a 2 e & a 3 e & a 4 e & a", [("", {"Hat": "x.x.x.x.x.x.x.x.", "Snare": "....X.......X...", "Kick": "x.......x.x....."})]),
    four=("Four on the floor", 122, 16, "1 e & a 2 e & a 3 e & a 4 e & a", [("", {"Open hat": "..x...x...x...x.", "Clap": "....x.......x...", "Kick": "x...x...x...x..."})]),
    halftime=("Half-time", 140, 16, "1 e & a 2 e & a 3 e & a 4 e & a", [("", {"Hat": "x.x.x.x.x.x.x.x.", "Snare": "........X.......", "Kick": "x.....x......x.."})]),
    twelve=("12/8 sway", 60, 12, "1 . . 2 . . 3 . . 4 . .", [("", {"Hat": "xxxxxxxxxxxx", "Snare": "...X.....X..", "Kick": "x....xx....."})]),
    lock_a=("Song groove, draft 1", 92, 16, "1 e & a 2 e & a 3 e & a 4 e & a", [("", {"Hat": "xxxxxxxxxxxxxxxx", "Snare": "..x.X..x.x..X..x", "Kick": "x..x..x.x.x..x.."})]),
    lock_b=("Song groove, final", 92, 16, "1 e & a 2 e & a 3 e & a 4 e & a", [("", {"Shaker": "x.X.x.X.x.X.x.X.", "Rim": "....x.......x...", "Kick": "x.....x.x......."})]),
)


def hits(lines, steps, bar_len=F(1)):
    return [(F(i, steps) * bar_len, GM[n], F(1, 32), 104 if c == "X" else 80) for n, pat in lines.items() for i, c in enumerate(pat) if c != "."]


def build():
    errs = []
    for gid, (title, bpm, steps, count, parts) in G.items():
        assert len(count.split()) == steps, gid
        length = F(2) if steps == 32 else F(1, 2) if gid == "three_two" else F(1); ev, t = [], F(0)
        for _, lines in parts:
            for n, pat in lines.items():
                if len(pat) != steps: errs.append(f"{gid} {n}: {len(pat)} boxes, expected {steps}")
            for _ in range(2 if length == 2 else 4):
                ev += [(t + a, p, l, v) for a, p, l, v in hits(lines, steps, length)]; t += length
        save_midi(ROOT / "code/midi" / f"grid_{gid}.mid", title, bpm, (4, 4), [dict(name="Drums", program=0, channel=9, notes=ev)])
    return errs
