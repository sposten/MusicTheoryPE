"""Check, engrave and export every musical example.
uv run --no-project --with verovio --with mido python code/build.py"""
import sys, verovio
from fractions import Fraction as F
import grids, song
from examples import P
from notation import ROOT, onsets


def main():
    verovio.enableLog(verovio.LOG_WARNING); bad = bars = notes = 0
    extra, errs, trk, table = song.build(); errs += grids.build()
    for p in [*P, *extra]:
        e = p.check(); more, vrv = p.engrave(); e += more
        mine = sorted((round(float(t * 4), 2), n) for _, t, n, _, _ in p.notes())
        if mine != onsets(vrv): e.append(f"engraved MIDI differs: {sorted(set(mine) ^ set(onsets(vrv)))[:6]}")
        p.write_midi(); disk = onsets((ROOT / "code/midi" / f"{p.pid}.mid").read_bytes())
        if [n for _, n in disk] != [n for _, n in mine] and not p.swing or len(disk) != len(mine): e.append("saved MIDI differs from source")
        print("FAIL" if e else "ok  ", f"{p.pid:14}{p.n:3} bars {len(mine):4} notes"); bad += len(e); bars += p.n; notes += len(mine)
        for x in e: print("     ", x)
    for x in errs: print("ERROR", x)
    bad += len(errs)
    print(f"{len(P) + len(extra)} engraved examples, {len(grids.G)} grids, {bars} bars, {notes} notes, {bad} errors")
    total = sum(n for _, n, _, _ in table); s = float(total * 4 * 60 / song.BPM)
    print(f"song: {total} bars at {song.BPM} bpm = {int(s // 60)}:{s % 60:04.1f};", ", ".join(f"{a} {b}" for a, b, _, _ in table))
    print("tracks:", ", ".join(f"{k} {len(v)}" for k, v in trk.items()))
    return bad


if __name__ == "__main__": sys.exit(1 if main() else 0)
