"""'Never Changed the Lock': words, melody, chords and arrangement of the guide's running example.

Lyric convention: * marks a syllable that must land on beat 1 or 3. build() checks bars, syllable counts,
stresses, singing range and voicings, engraves the drafts and the lead sheet, and writes MIDI.
"""
from fractions import Fraction as F
import theory as T
from notation import Piece, at, num, ROOT, save_midi
from grids import G, hits

L = lambda s: [b.strip() for b in s.split("|")]
KEY = "G"
SEC = dict(   # name: (chords, numerals, melody, words)
 verse1=("G | D/F# | Em | C | G | D/F# | Em | C D@3", "I | V | vi | IV | I | V | vi | IV V@3",
   "qB4 eA4 eG4 qG4 eG4 eA4 | qA4 qG4 qF#4 eD4 eD4 | qB4 qA4 qG4 eE4 eG4 | eG4 eA4 eG4 eD4 qE4 er eD4 | qB4 qA4 qG4 eG4 eA4 | qA4 eA4 eG4 qA4 eD4 eD4 | qB4 qA4 qG4 eE4 eG4 | qG4 eG4 eE4 qD4 er eD4",
   "*new coat of *blue on the | *old front *door, and a | *bell that *works, which it | *did- n't be- _ *fore. The | *couch you *hat- ed went | *out in the *rain, and the | *dog next *door does- n't | *bark at the *train. I"),
 pre=("Am | G/B | C | D", "ii | I | IV | V",
   "qA4 eA4 eA4 qC5 eB4 eA4 | qB4 eB4 eB4 qD5 eC5 eB4 | qC5 qB4 qC5 qB4 | qD5 qC5 hA4",
   "*moved what would *move, and I | *fixed what would *break, and I | *left one *thing a- | *lone, in *case."),
 chorus=("C | D | G | Em | C | D | Cm | G", "IV | V | I | vi | IV | V | iv | I",
   "q.E5 eD5 hE5 | q.D5 eC5 hD5 | qB4 eB4 eA4 qB4 eA4 eG4 | qG4 qA4 qB4 er eB4 | qE5 eD5 eC5 qE5 eD5 eC5 | qD5 qC5 qD5 eA4 eA4 | qC5 qD5 qEb5 qD5 | qB4 qA4 hG4",
   "*Come home *late, | *come home *loud, | *come with the *win- ter still | *on your *shoes. I | *changed ev- 'ry *col- or in- | *side this *house, but I | *nev- er *changed the | *lock on *you."),
 verse2=("G | D/F# | Em | C | G | D/F# | Em | C D@3", "I | V | vi | IV | I | V | vi | IV V@3",
   "qB4 eA4 eG4 qG4 eG4 eA4 | qA4 eA4 eG4 qF#4 er eD4 | qB4 eA4 eA4 qG4 eE4 eG4 | qG4 eA4 eG4 qE4 er eD4 | qB4 eA4 eA4 qG4 eG4 eA4 | qA4 eA4 eG4 qA4 er eD4 | qB4 eA4 eA4 qG4 eE4 eG4 | qG4 eG4 eE4 qD4 er eD4",
   "*room's got a *desk and a | *sew- ing ma- *chine. The | *post- ers are *rolled where the | *win- ter coats *lean. I | *learned how to *cook for a | *ta- ble of *one. I | *still make too *much, and it's | *cold when I'm *done. I"),
 bridge=("Em | Bm | C | G | Am | Bm | C | D", "vi | iii | IV | I | ii | iii | IV | V",
   "eG4 eG4 eG4 eF#4 qE4 eE4 eF#4 | qF#4 eF#4 eE4 qD4 er eD4 | eG4 eG4 qF#4 qE4 eE4 eF#4 | qG4 eG4 eA4 qB4 er eB4 | qC5 eB4 eA4 qC5 eB4 eA4 | qB4 eB4 eA4 qD5 er eD5 | qE5 eD5 eC5 qE5 eD5 eC5 | qD5 eC5 eB4 hA4",
   "*May- be there's a *door with your | *name on the *bell, a | *ta- ble for *two, and you're | *do- ing so *well. Then | *keep my old *key at the | *back of a *drawer. It | *works when you *want it. That's | *all that it's *for."),
 tag=("Cm | G", "iv | I", "qC5 qD5 qEb5 qD5 | qB4 qA4 hG4", "*nev- er *changed the | *lock on *you."),
)
# (label, section, how thick the arrangement is 0-4, pickup words sung in the bar before)
FORM = [("Intro", None, 1), ("Verse 1", "verse1", 1), ("Pre 1", "pre", 2), ("Chorus 1", "chorus", 3), ("Verse 2", "verse2", 2), ("Pre 2", "pre", 2),
        ("Chorus 2", "chorus", 3), ("Bridge", "bridge", 1), ("Chorus 3", "chorus", 4), ("Tag", "tag", 1), ("Outro", None, 0)]
INTRO, OUTRO = L("G | D/F# | Em | C"), L("Cm | G")
BPM = 92
VOICE = ("D4", "E5")          # lowest and highest note the singer is allowed


def melody(bars, words, **k): return dict(name="Voice", clef="treble", bars=bars, words=words, melody=True, program=73, vel=88, **k)


def joined(parts, first=("eD4 eD4", "There's a")):
    """string sections together; every lead sheet starts with the pickup bar 'There's a'"""
    bars, words, ch, rn, marks, n = [first[0]], [first[1]], [""], [""], {}, 1
    for label, s in parts:
        c, r, m, w = map(L, SEC[s]); marks[n + 1] = label; n += len(m)
        bars += m; words += w; ch += c; rn += r
    return bars, words, ch, rn, marks


def voicing(sym, prev, lo=53, hi=72):
    """closest three-note voicing of a chord to the previous one (piano right hand)"""
    tones = [T.pc(n) for n in T.chord_notes(sym)]; opts = []
    for a in range(lo, hi):
        if a % 12 not in tones: continue
        v = [a]
        for m in range(a + 1, a + 13):
            if m % 12 in tones and m % 12 not in [x % 12 for x in v]: v.append(m)
        if len(v) == len(tones) and v[-1] <= hi: opts.append(v)
    return min(opts, key=lambda v: (sum(abs(a - b) for a, b in zip(v, prev)), v[0]))


def low(note, lo=40):
    p = T.pc(note); return next(m for m in range(lo - 4, lo + 12) if m % 12 == p)


def arrange():
    """full MIDI arrangement + a table of what is playing where"""
    trk = {k: [] for k in ("Voice", "Piano", "Guitar", "Bass", "Pad", "Drums")}; t, prev, table = F(0), [55, 59, 62], []
    q, e = F(1, 4), F(1, 8)
    for label, s, lvl in FORM:
        chords = INTRO if label == "Intro" else OUTRO if label == "Outro" else L(SEC[s][0]); start = t
        last = label == "Chorus 3"
        for i, c in enumerate(chords):
            c = at(c); breakdown = last and i < 4        # last chorus starts almost empty, then everything returns
            lv = 1 if breakdown else lvl
            for k, (b, sym) in enumerate(c):
                a = t + (F(b) - 1) * q; end = t + ((F(c[k + 1][0]) - 1) * q if k + 1 < len(c) else 1); ln = end - a
                v = voicing(sym, prev); prev = v; bass = low((T.split_symbol(sym)[2] or T.split_symbol(sym)[0]))
                if lv <= 1: trk["Piano"] += [(a, n, ln, 56) for n in v] + [(a, bass + 12 if bass < 43 else bass, ln, 58)]
                else:
                    st = q if lv >= 3 else 2 * q
                    for j in range(int(ln / st)): trk["Piano"] += [(a + j * st, n, st, 64 if j % 2 == 0 else 56) for n in v]
                if lv >= 2:
                    trk["Bass"] += [(a, bass, F(3, 8), 84), (a + F(3, 8), bass, e, 74), (a + F(1, 2), bass, F(3, 8), 80), (a + F(7, 8), bass, e, 66)] if ln == 1 else [(a, bass, ln, 82)]
                if lv >= 2 or label in ("Verse 1", "Intro"):
                    arp = [v[0], v[2], v[1], v[2]]
                    trk["Guitar"] += [(a + j * e, arp[j % 4] + (12 if v[0] < 55 else 0), e, 54) for j in range(int(ln / e))]
                if lv >= 3: trk["Pad"] += [(a, n + 12, ln, 44) for n in v]
            if lv >= 2:
                pat = dict(G["lock_b"][4][0][1])
                if lv == 2: pat.pop("Rim")
                if lv >= 3: pat["Snare"] = pat.pop("Rim").replace("x", "X")
                if lv >= 4: pat["Open hat"] = "..x...x...x...x."
                trk["Drums"] += [(t + a, p, l, v) for a, p, l, v in hits(pat, 16)]
            t += 1
        table.append((label, len(chords), lvl, start))
    # voice, with pickups taken from the end of the previous bar
    t = F(4); first = True
    for label, s, _ in FORM[1:-1]:
        p = Piece("x", "", [melody(L(SEC[s][2]), None)])
        trk["Voice"] += [(t + a, n, l, 90) for _, a, n, l, _ in p.notes()]; t += p.n
    trk["Voice"] += [(F(4) - F(1, 4), 62, e, 84), (F(4) - e, 62, e, 84)]                       # There's a
    v2 = next(x[3] for x in table if x[0] == "Verse 2"); trk["Voice"].append((v2 - e, 62, e, 84))   # Your
    br = next(x[3] for x in table if x[0] == "Tag"); trk["Voice"] += [(br - q, 69, e, 80), (br - e, 69, e, 80)]  # but I
    return trk, table


def build():
    errs, pieces = [], []
    full = [("Verse 1", "verse1"), ("Pre-chorus", "pre"), ("Chorus", "chorus"), ("Verse 2", "verse2"), ("Bridge", "bridge"), ("Tag", "tag")]
    bars, words, ch, rn, marks = joined(full)
    # words that lead into the next section belong to the last bar of the one before it
    c_end = 1 + 8 + 4 + 8 - 1; b_end = 1 + 8 + 4 + 8 + 8 + 8 - 1
    bars[c_end], words[c_end] = "qB4 qA4 qG4 er eD4", "*lock on *you. Your"
    bars[b_end + 0], words[b_end + 0] = "qD5 eC5 eB4 hA4", "*all that it's *for."
    pieces.append(Piece("song_lead", "Never Changed the Lock", [melody(bars, words)], key=1, bpm=BPM, chords=ch, sections=marks,
                        breaks=(6, 10, 14, 18, 22, 26, 30, 34, 38), dbl=(9, 13, 21, 29, 37), split=(21,), gap=7, pickup=F(1, 4), width=2000))
    g = lambda s, a, b, k: L(SEC[s][k])[a:b]
    pieces.append(Piece("song_chorus", "Chorus with numerals", [melody(g("chorus", 0, 8, 2), g("chorus", 0, 8, 3))], key=1, bpm=BPM,
                        chords=g("chorus", 0, 8, 0), roman=g("chorus", 0, 8, 1), home=KEY, breaks=(5,)))
    pieces.append(Piece("song_draft", "Chorus melody, draft 1", [melody(L("qG4 qB4 hG4 | qA4 qF#4 hA4 | qB4 eB4 eA4 qB4 eA4 eG4 | qG4 qA4 qB4 er eB4"),
                        L("*Come home *late, | *come home *loud, | *come with the *win- ter still | *on your *shoes. I"))], key=1, bpm=BPM,
                        chords=L("G | D | Em | C"), roman=L("I | V | vi | IV"), home=KEY))
    v, c = [], None; keys, bass = [], []
    for sect in ("verse1", "pre"):
        for b in L(SEC[sect][0]):
            r, l = [], []
            evs = at(b)
            for sym_b, sym in evs:
                c = voicing(sym, c or [55, 59, 62]); names = {T.pc(n): n for n in T.chord_notes(sym)}
                nm = lambda m: f"{names[m % 12]}{m // 12 - 1}"
                d = "w" if len(evs) == 1 else "h"; r.append(d + "+".join(nm(m) for m in c))
                bn = T.split_symbol(sym)[2] or T.split_symbol(sym)[0]; m = low(bn, 43); l.append(d + f"{bn}{m // 12 - 1}")
            keys.append(" ".join(r)); bass.append(" ".join(l))
    pieces.append(Piece("song_keys", "Verse and pre-chorus, piano", [dict(name="Chords", clef="treble", bars=keys, vel=62), dict(name="Bass", clef="bass", bars=bass, vel=70)],
                        key=1, bpm=BPM, chords=L(SEC["verse1"][0]) + L(SEC["pre"][0]), roman=L(SEC["verse1"][1]) + L(SEC["pre"][1]), home=KEY, strict=True, breaks=(5, 9), dbl=(8,)))
    for name, (c_, r_, m_, w_) in SEC.items():
        p = Piece(name, name, [melody(L(m_), L(w_))], chords=L(c_), roman=L(r_), home=KEY, key=1)
        errs += [f"{name}: {x}" for x in p.check()]
        ps = [n for _, _, n, _, _ in p.notes()]
        if min(ps) < num(VOICE[0]) or max(ps) > num(VOICE[1]): errs.append(f"{name}: out of vocal range")
    trk, table = arrange()
    prog = dict(Voice=73, Piano=0, Guitar=25, Bass=33, Pad=89, Drums=0)
    save_midi(ROOT / "code/midi/song_full.mid", "Never Changed the Lock", BPM, (4, 4),
              [dict(name=k, program=prog[k], channel=9 if k == "Drums" else i, notes=v) for i, (k, v) in enumerate(trk.items())])
    return pieces, errs, trk, table
