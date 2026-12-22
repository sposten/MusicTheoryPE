"""A small notation toolchain for this guide: text in; checked bars, engraved SVG, MEI and MIDI out.

Bars are strings. A token is a duration letter, an optional dot, then a pitch, a stack or a rest:
  qB4   quarter B4        e.A4  dotted eighth        hC4+E4+G4  half-note chord      qr  quarter rest
  w h q e s = whole, half, quarter, eighth, sixteenth;   ~ at the end = tie to the next note;   ^ = accent
  { eC5 eD5 eE5 }  triplet: three in the time of two
Lyrics are one string per staff bar: syllables separated by spaces, hyphens inside words ("nev- er"),
  _ for a note with no new syllable, and * before a syllable that should land on a strong beat.
"""
import base64, io, re
from fractions import Fraction as F
from pathlib import Path
import mido, verovio
import theory as T

ROOT = Path(__file__).resolve().parent.parent
DUR = dict(w=(1, F(1)), h=(2, F(1, 2)), q=(4, F(1, 4)), e=(8, F(1, 8)), s=(16, F(1, 16)))
TOK = re.compile(r"([whqes])(\.?)(r|[A-G][#b]?\d(?:\+[A-G][#b]?\d)*)(\^?)(~?)")
SH, FL = "FCGDAEB", "BEADGCF"
PX = 690 / 1560                      # one scale for all examples so the staves match


def num(p):
    m = re.fullmatch(r"([A-G][#b]?)(\d)", p)
    return T.NATURAL[m[1][0]] + m[1].count("#") - m[1][1:].count("b") + 12 * (int(m[2]) + 1)


def parse_bar(text):
    out, t, trip = [], F(0), False
    for tok in text.split():
        if tok in "{}": trip = tok == "{"; first = trip; continue
        m = TOK.fullmatch(tok)
        if not m: raise ValueError(f"cannot read {tok!r}")
        d, length = DUR[m[1]]
        if m[2]: length = length * 3 / 2
        if trip: length = length * 2 / 3
        out.append(dict(t=t, len=length, d=d, dot=bool(m[2]), notes=[] if m[3] == "r" else m[3].split("+"),
                        acc=bool(m[4]), tie=bool(m[5]), trip=trip))
        t += length
    return out


def at(s):
    """'G D/F#@3' -> [(1,'G'),(3,'D/F#')]"""
    r = []
    for w in s.split():
        name, _, b = w.partition("@"); r.append((float(b or 1), name))
    return r


class Piece:
    def __init__(self, pid, title, staves, meter=(4, 4), key=0, bpm=96, chords=None, roman=None, home=None, pickup=0, marks=None,
                 breaks=(), split=(), sections=None, swing=False, strict=False, gap=9, shrink=False, dbl=(), width=1560):
        self.__dict__.update({k: v for k, v in locals().items() if k != "self"})
        self.pickup = F(pickup)
        for s in staves: s["ev"] = [parse_bar(b) for b in s["bars"]]
        self.n = len(staves[0]["bars"])

    # ---------- checks ----------
    def check(self):
        errs, full = [], F(*self.meter)
        for s in self.staves:
            if len(s["ev"]) != self.n: errs.append(f"{s['name']}: {len(s['ev'])} bars, expected {self.n}")
            flat = [(i, e) for i, b in enumerate(s["ev"]) for e in b]
            for i, b in enumerate(s["ev"]):
                want = self.pickup if self.pickup and i == 0 else full
                got = sum(e["len"] for e in b)
                if got != want: errs.append(f"{s['name']} bar {i+1}: adds up to {got}, want {want}")
            for k, (i, e) in enumerate(flat):
                ps = [num(x) for x in e["notes"]]
                if ps != sorted(set(ps)): errs.append(f"{s['name']} bar {i+1}: stack not low to high")
                if e["tie"] and (k + 1 == len(flat) or flat[k + 1][1]["notes"] != e["notes"]): errs.append(f"{s['name']} bar {i+1}: bad tie")
            if s.get("words"):
                held = False
                for i, (b, w) in enumerate(zip(s["ev"], s["words"])):
                    notes = [e for e in b if e["notes"]]; syl = w.split()
                    if len(notes) != len(syl): errs.append(f"bar {i+1}: {len(notes)} notes, {len(syl)} syllables ({w})"); continue
                    for e, y in zip(notes, syl):
                        if y.startswith("*") and e["t"] % F(1, 2): errs.append(f"bar {i+1}: stressed {y} on a weak beat")
                        if held and y != "_": errs.append(f"bar {i+1}: syllable {y} on a tied note")
                        held = e["tie"]
        if self.chords and self.roman:
            for i, (c, r) in enumerate(zip(self.chords, self.roman)):
                c, r = at(c), at(r)
                if [b for b, _ in c] != [b for b, _ in r]: errs.append(f"bar {i+1}: chords and numerals do not line up"); continue
                for (_, cs), (_, rn) in zip(c, r):
                    want = T.roman(rn, self.home)
                    if not T.same_chord(cs, want): errs.append(f"bar {i+1}: {rn} in {self.home} is {want}, page says {cs}")
        if self.strict and self.chords: errs += self.check_voicings()
        return errs

    def check_voicings(self):
        """every note under a chord symbol belongs to it, its third is there, and the bass is right"""
        errs, beat = [], F(1, self.meter[1])
        for i, c in enumerate(self.chords):
            c = at(c)
            for k, (b, sym) in enumerate(c):
                a, z = (F(b) - 1) * beat, (F(c[k + 1][0]) - 1) * beat if k + 1 < len(c) else F(*self.meter)
                ns = [(num(n), re.sub(r"\d", "", n)) for s in self.staves if not s.get("melody") for e in s["ev"][i] if a <= e["t"] < z for n in e["notes"]]
                if not ns: continue
                tones = T.chord_notes(sym); _, kind, bass = T.split_symbol(sym)
                low = min(ns)[1]
                for _, n in ns:
                    if n not in tones and n != bass: errs.append(f"bar {i+1}: {n} is not in {sym}")
                if low != (bass or tones[0]): errs.append(f"bar {i+1}: lowest note of {sym} is {low}")
                if kind not in ("5",) and tones[1] not in [n for _, n in ns]: errs.append(f"bar {i+1}: {sym} has no {tones[1]}")
        return errs

    # ---------- engraving ----------
    def beams(self, ev):
        win = F(1, 4) if any(e["d"] == 16 for e in ev) else F(1, 2) if self.meter == (4, 4) else F(3, 8) if self.meter[1] == 8 else F(1, 4)
        g, cur, res = [], [], {}
        for k, e in enumerate(ev):
            ok = e["notes"] and e["d"] >= 8
            if ok and cur and cur[-1] == k - 1 and ev[cur[-1]]["t"] // win == e["t"] // win and ev[cur[-1]]["trip"] == e["trip"]: cur.append(k)
            else:
                if len(cur) > 1: res[cur[0]] = cur[-1]
                cur = [k] if ok else []
        if len(cur) > 1: res[cur[0]] = cur[-1]
        return res

    def mei(self, lo=0, hi=None):
        hi = hi or self.n; num_, den = self.meter; key = self.key
        sig = {s: "s" for s in SH[:key]} if key >= 0 else {s: "f" for s in FL[:-key]}
        clefs = dict(treble=("G", 2, ""), bass=("F", 4, ""), tenor8=("G", 2, ' clef.dis="8" clef.dis.place="below"'))
        def sd(n, s):
            c = clefs[s["clef"]]; lab = f"<label>{s['name']}</label>" if s.get("label") else ""
            return f'<staffDef n="{n}" lines="5" clef.shape="{c[0]}" clef.line="{c[1]}"{c[2]}>{lab}</staffDef>'
        group, k = "", 1
        solo = [s for s in self.staves if s.get("melody")] if len(self.staves) > 2 else []
        rest = [s for s in self.staves if s not in solo]
        for s in solo: group += sd(k, s); k += 1
        inner = "".join(sd(k + j, s) for j, s in enumerate(rest))
        group += f'<staffGrp symbol="brace" bar.thru="true">{inner}</staffGrp>' if len(rest) > 1 else inner
        ks = "0" if not key else f"{abs(key)}{'s' if key > 0 else 'f'}"
        self._mid = False; body = []; tied = [set() for _ in self.staves]
        for i in range(lo, hi):
            st, ctl = [], []
            for n, s in enumerate(self.staves, 1):
                ev, state, x = s["ev"][i], {}, []; bm = self.beams(ev); ends = set(bm.values()); intrip = 0
                syl = iter(s["words"][i].split()) if s.get("words") else None
                for k, e in enumerate(ev):
                    if e["trip"] and not intrip: x.append('<tuplet num="3" numbase="2" bracket.visible="false">'); intrip = 1
                    if not e["trip"] and intrip: x.append("</tuplet>"); intrip = 0
                    if k in bm: x.append("<beam>")
                    dd = f'dur="{e["d"]}"' + (' dots="1"' if e["dot"] else ""); eid = f"{self.pid}-{i}-{n}-{k}"
                    if not e["notes"]: x.append(f'<rest xml:id="{eid}" {dd}/>')
                    else:
                        ver = ""
                        if syl:
                            y = next(syl, "_").lstrip("*")
                            if y != "_":
                                con = (' con="d"' if y.endswith("-") else "") + (' wordpos="m"' if y.endswith("-") and self._mid else ' wordpos="i"' if y.endswith("-") else ' wordpos="t"' if self._mid else ""); self._mid = y.endswith("-")
                                ver = f'<verse n="1"><syl{con}>{y.rstrip("-").replace("&", "&amp;")}</syl></verse>'
                        ns = []
                        for q, p in enumerate(e["notes"]):
                            L, o = p[0], p[-1]; want = {"#": "s", "b": "f"}.get(p[1:-1], "n")
                            was = state.get((L, o), sig.get(L, "n")); cont = p in tied[n - 1]
                            if want == was or cont: a = f' accid.ges="{want}"' if want != "n" else ""
                            else: a = f' accid="{want}"'
                            if not cont: state[(L, o)] = want
                            tie = ' tie="m"' if cont and e["tie"] else ' tie="i"' if e["tie"] else ' tie="t"' if cont else ""
                            ns.append(f'<note xml:id="{eid}n{q}" pname="{L.lower()}" oct="{o}"{a}{tie}' + "%s")
                        art = '<artic artic="acc"/>' if e["acc"] else ""
                        if len(ns) == 1: x.append(ns[0] % f" {dd}>{art}{ver}</note>")
                        else: x.append(f'<chord xml:id="{eid}" {dd}>' + "".join(y % "/>" for y in ns) + art + ver + "</chord>")
                        tied[n - 1] = set(e["notes"]) if e["tie"] else set()
                    if k in ends: x.append("</beam>")
                if intrip: x.append("</tuplet>")
                st.append(f'<staff n="{n}"><layer n="1">{"".join(x)}</layer></staff>')
            nice = lambda z: z.replace("#", "♯").replace("m7b5", "m7♭5").replace("dim7", "°7").replace("dim", "°")
            flat = lambda z: re.sub(r"([A-G/])b(?![a-z])", r"\1♭", re.sub(r"^b(?=[IViv])", "♭", z)).replace("7b9", "7♭9")
            low = len(self.staves)
            if self.chords:
                for b, c in at(self.chords[i]): ctl.append(f'<harm staff="1" place="above" tstamp="{b}">{flat(nice(c))}</harm>')
            if self.roman:
                for b, c in at(self.roman[i]): ctl.append(f'<dir staff="{low}" place="below" tstamp="{b}"><rend fontstyle="normal">{flat(nice(c))}</rend></dir>')
            if self.marks and self.marks[i]:
                for b, c in at(self.marks[i]): ctl.append(f'<dir staff="{low}" place="below" tstamp="{b}"><rend fontstyle="normal">{c.replace("_", " ")}</rend></dir>')
            if self.sections and i + 1 in self.sections:
                ctl.append(f'<reh staff="1" place="above" tstamp="1"><rend rend="box" fontweight="bold">{self.sections[i + 1]}</rend></reh>')
            if i == lo: ctl.append(f'<tempo staff="1" tstamp="1" midi.bpm="{self.bpm}"/>')
            right = "end" if i == self.n - 1 else "dbl" if i + 1 in self.dbl else "single"
            brk = "<sb/>" if i > lo and i + 1 in self.breaks else ""
            met = ' metcon="false"' if self.pickup and i == 0 else ""
            body.append(f'{brk}<measure n="{i if self.pickup else i+1}" right="{right}"{met}>{"".join(st)}{"".join(ctl)}</measure>')
        return ('<?xml version="1.0" encoding="UTF-8"?>\n<mei xmlns="http://www.music-encoding.org/ns/mei" meiversion="5.0"><meiHead><fileDesc>'
                f'<titleStmt><title>{self.title}</title></titleStmt><pubStmt><availability><useRestrict>CC BY-SA 4.0, ProEnough LLC (proenough.com)'
                '</useRestrict></availability></pubStmt></fileDesc></meiHead><music><body><mdiv><score>'
                f'<scoreDef keysig="{ks}" meter.count="{num_}" meter.unit="{den}"><staffGrp>{group}</staffGrp></scoreDef><section>{"".join(body)}'
                '</section></score></mdiv></body></music></mei>\n')

    def engrave(self):
        """writes mei + svg(s); returns (list of errors, verovio's own MIDI)"""
        errs = []
        (ROOT / "code/mei" / f"{self.pid}.mei").write_text(self.mei())
        cuts = [0, *self.split, None]
        for k in range(len(cuts) - 1):
            tk = self._tk(self.mei(cuts[k], cuts[k + 1]))
            if tk.getPageCount() != 1: errs.append("needs more than one page")
            svg = tk.renderToSVG(1); m = re.search(r'viewBox="0 0 (\d+) (\d+)"', svg); w, h = int(m[1]), int(m[2])
            svg = re.sub(r"<svg [^>]*?>", lambda m: re.sub(r'\s(width|height)="[^"]*"', "", m[0]), svg, count=1)
            svg = svg.replace("<svg ", f'<svg width="{w*PX*1560/self.width:.0f}" height="{h*PX*1560/self.width:.0f}" ', 1)
            svg = re.sub(r"<(title|desc)[^>]*>.*?</\1>", "", svg, flags=re.S)
            name = self.pid + (f"_{k+1}" if self.split else "")
            (ROOT / "figures" / f"mus_{name}.svg").write_text(svg)
        return errs, base64.b64decode(self._tk(self.mei()).renderToMIDI())

    def _tk(self, xml):
        tk = verovio.toolkit()
        tk.setOptions(dict(pageWidth=self.width, pageHeight=60000, adjustPageHeight=True, adjustPageWidth=self.shrink, svgViewBox=True, scale=100,
                           breaks="encoded" if self.breaks else "auto", header="none", footer="none", pageMarginLeft=20, pageMarginRight=20,
                           pageMarginTop=30, pageMarginBottom=30, spacingSystem=self.gap, minLastJustification=0.5, harmDist=1.5,
                           mnumInterval=0, xmlIdSeed=7, lyricSize=4.2, lyricWordSpace=1.6))
        tk.loadData(xml)
        return tk

    # ---------- MIDI ----------
    def notes(self):
        """(staff, start, pitch, length, accent) in whole notes, ties merged"""
        res = []
        for si, s in enumerate(self.staves):
            t0, live = F(0), {}
            for b in s["ev"]:
                for e in b:
                    for p in e["notes"]:
                        if p in live: res[live[p]][3] += e["len"]
                        else: res.append([si, t0 + e["t"], num(p), e["len"], e["acc"]]); live[p] = len(res) - 1
                    live = {p: live[p] for p in e["notes"]} if e["tie"] else {}
                t0 += sum(e["len"] for e in b)
        return res

    def write_midi(self):
        tracks = []
        for si, s in enumerate(self.staves):
            tracks.append(dict(name=s["name"], program=s.get("program", 0), channel=si, notes=[
                (swing(t) if self.swing else t, p, (swing(t + l) if self.swing else t + l) - (swing(t) if self.swing else t), s.get("vel", 76) + 14 * a)
                for k, t, p, l, a in self.notes() if k == si]))
        save_midi(ROOT / "code/midi" / f"{self.pid}.mid", self.title, self.bpm, self.meter, tracks)


def swing(t):
    """move the off-beat eighth from halfway through the beat to two thirds of the way"""
    beat, frac = divmod(t, F(1, 4)); h = F(1, 8)
    return beat * F(1, 4) + (frac * F(4, 3) if frac <= h else F(1, 6) + (frac - h) * F(2, 3))


def save_midi(path, title, bpm, meter, tracks):
    mf = mido.MidiFile(ticks_per_beat=480); meta = mido.MidiTrack(); mf.tracks.append(meta)
    meta += [mido.MetaMessage("track_name", name=title), mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm)),
             mido.MetaMessage("time_signature", numerator=meter[0], denominator=meter[1])]
    for tr in tracks:
        x = mido.MidiTrack(); mf.tracks.append(x); ch = tr["channel"]
        x.append(mido.MetaMessage("track_name", name=tr["name"]))
        if ch != 9: x.append(mido.Message("program_change", channel=ch, program=tr["program"]))
        ev = []
        for t, p, l, v in tr["notes"]:
            a, z = round(t * 1920), round((t + l) * 1920); z = max(a + 20, z - 15)
            ev += [(a, 1, p, min(v, 127)), (z, 0, p, 0)]
        now = 0
        for t, on, p, v in sorted(ev):
            x.append(mido.Message("note_on" if on else "note_off", channel=ch, note=p, velocity=v, time=t - now)); now = t
    mf.save(path)


def onsets(data):
    mf = mido.MidiFile(file=io.BytesIO(data)); res = []
    for tr in mf.tracks:
        t = 0
        for m in tr:
            t += m.time
            if m.type == "note_on" and m.velocity: res.append((round(t / mf.ticks_per_beat, 2), m.note))
    return sorted(res)
