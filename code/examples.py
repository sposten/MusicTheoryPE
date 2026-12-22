"""Every engraved example in the guide except the song (see song.py). Original unless a line says otherwise."""
from fractions import Fraction as F
from notation import Piece


def tr(bars, **k): return dict(name="Melody", clef="treble", bars=[b.strip() for b in bars.split("|")], melody=True, program=k.pop("program", 0), **k)
def rh(bars, **k): return dict(name="Chords", clef="treble", bars=[b.strip() for b in bars.split("|")], vel=62, **k)
def bs(bars, **k): return dict(name="Bass", clef="bass", bars=[b.strip() for b in bars.split("|")], vel=70, **k)
def L(s): return [b.strip() for b in s.split("|")]


P = [
 Piece("intervals", "Twelve intervals above C", [tr("hC4+Db4 hC4+D4 | hC4+Eb4 hC4+E4 | hC4+F4 hC4+F#4 | hC4+G4 hC4+Ab4 | hC4+A4 hC4+Bb4 | hC4+B4 hC4+C5")],
       marks=L("m2 M2@3 | m3 M3@3 | P4 tritone@3 | P5 m6@3 | M6 m7@3 | M7 octave@3"), bpm=80, breaks=(4,)),
 # Public domain: tune Antioch, arranged by Lowell Mason (1830s); words by Isaac Watts (1719)
 Piece("joy", "Joy to the World, opening", [tr("qD5 e.C#5 sB4 | q.A4 eG4 | qF#4 qE4 | hD4", words=L("*Joy to the | *world! the | *Lord is | *come;"))],
       meter=(2, 4), key=2, bpm=88, marks=L("8 7@2 6@2.75 | 5 4@2.5 | 3 2@2 | 1"), shrink=False),
 # Public domain: traditional shanty
 Piece("sailor", "Drunken Sailor, opening", [tr("eA4 sA4 sA4 eA4 sA4 sA4 | eA4 eD4 eF4 eA4 | eG4 sG4 sG4 eG4 sG4 sG4 | eG4 eC4 eE4 eG4 | eA4 sA4 sA4 eA4 sA4 sA4 | eA4 eB4 eC5 eD5 | eC5 eA4 eG4 eE4 | qD4 qD4")],
       meter=(2, 4), bpm=96, chords=L("Dm | Dm | C | C | Dm | Dm | C | Dm"), roman=L("i | i | bVII | bVII | i | i | bVII | i"), home="D", breaks=(5,)),
 Piece("minors", "Three A minor scales", [tr("eA4 eB4 eC5 eD5 eE5 eF5 eG5 eA5 | eA4 eB4 eC5 eD5 eE5 eF5 eG#5 eA5 | eA4 eB4 eC5 eD5 eE5 eF#5 eG#5 eA5")],
       marks=L("natural | harmonic | melodic"), bpm=88),
 Piece("modes", "One tune, four modes", [
    tr("qC5 eE5 eF5 qG5 qA5 | eB5 eA5 eG5 eE5 hC5 | qC5 eE5 eF5 qG5 qA5 | eBb5 eA5 eG5 eE5 hC5 | qC5 eEb5 eF5 qG5 qA5 | eBb5 eA5 eG5 eEb5 hC5 | qC5 eEb5 eF5 qG5 qAb5 | eBb5 eAb5 eG5 eEb5 hC5"),
    bs(" | ".join(["wC3+G3"] * 8))], marks=L("1._Ionian_(major) | | 2._Mixolydian | | 3._Dorian | | 4._Aeolian_(natural_minor) | "), breaks=(5,), dbl=(2, 4, 6), bpm=92),
 # Public domain: Scottish tune, printed with Burns's words in 1799
 Piece("auld", "Auld Lang Syne, opening", [tr("qC4 | q.F4 eF4 qF4 qA4 | q.G4 eF4 qG4 qA4 | q.F4 eF4 qA4 qC5 | h.D5 qr",
       words=L("Should | *auld ac- *quaint- ance | *be for- *got, and | *nev- er *brought to | *mind?"))], key=-1, bpm=92, pickup=F(1, 4),
       chords=L("F | F Dm@3 | Gm C7@3 | F F7@3 | Bb"), roman=L("I | I vi@3 | ii V7@3 | I V7/IV@3 | IV"), home="F"),
 Piece("blues", "Kitchen Light Blues", [
    tr("qr eC5 eEb5 eF5 eEb5 qC5 | hr qr eBb4 eC5 | eEb5 eC5 qBb4 hC5 | wr | qr eC5 eEb5 eF5 eEb5 qC5 | hr qr eBb4 eC5 | eEb5 eC5 qBb4 hC5 | wr | eG5 eF5 qEb5 eF5 eEb5 qC5 | eF5 eEb5 qC5 eEb5 eC5 qBb4 | eC5 eBb4 qG4 hC5 | wr", program=26),
    bs("hC2+E3+Bb3 hC2+E3+Bb3 | hF2+Eb3+A3 hF2+Eb3+A3 | hC2+E3+Bb3 hC2+E3+Bb3 | hC2+E3+Bb3 hC2+E3+Bb3 | hF2+Eb3+A3 hF2+Eb3+A3 | hF2+Eb3+A3 hF2+Eb3+A3 | hC2+E3+Bb3 hC2+E3+Bb3 | hC2+E3+Bb3 hC2+E3+Bb3 | hG2+F3+B3 hG2+F3+B3 | hF2+Eb3+A3 hF2+Eb3+A3 | hC2+E3+Bb3 hC2+E3+Bb3 | hG2+F3+B3 hG2+F3+B3")],
       chords=L("C7 | F7 | C7 | C7 | F7 | F7 | C7 | C7 | G7 | F7 | C7 | G7"), roman=L("I7 | IV7 | I7 | I7 | IV7 | IV7 | I7 | I7 | V7 | IV7 | I7 | V7"), home="C",
       breaks=(5, 9), swing=True, strict=True, bpm=104),
 Piece("sevenths", "Seven sevenths in C", [rh("hC4+E4+G4+B4 hD4+F4+A4+C5 | hE4+G4+B4+D5 hF4+A4+C5+E5 | hG4+B4+D5+F5 hA4+C5+E5+G5 | wB4+D5+F5+A5")],
       chords=L("Cmaj7 Dm7@3 | Em7 Fmaj7@3 | G7 Am7@3 | Bm7b5"), roman=L("Imaj7 ii7@3 | iii7 IVmaj7@3 | V7 vi7@3 | viiø7"), home="C", strict=True, bpm=76),
 Piece("colors", "One chord, seven outfits", [rh("hE4+G4+C5 hD4+G4+C5 | hF4+G4+C5 hE4+G4+D5 | hE4+G4+B4 hE4+B4+D5 | wE4+A4+D5"), bs("hC3+G3 hC3+G3 | hC3+G3 hC3+G3 | hC3+G3 hC3+G3 | wC3+G3")],
       chords=L("C Csus2@3 | Csus4 Cadd9@3 | Cmaj7 Cmaj9@3 | C6/9"), strict=True, bpm=72),
 Piece("voices", "Moving furniture vs voice leading", [
    rh("hC4+E4+G4 hA4+C5+E5 | hF4+A4+C5 hG4+B4+D5 | hE4+G4+C5 hE4+A4+C5 | hF4+A4+C5 hD4+G4+B4"), bs("hC3 hA3 | hF3 hG3 | hC3 hA2 | hF2 hG2")],
       chords=L("C Am@3 | F G@3 | C Am@3 | F G@3"), roman=L("I vi@3 | IV V@3 | I vi@3 | IV V@3"), home="C", strict=True, dbl=(2,), bpm=84),
 Piece("cadences", "Four cadences", [
    rh("hF4+A4+C5 hF4+G4+B4 | wE4+G4+C5 | hE4+G4+C5 hF4+A4+C5 | wE4+G4+C5 | hE4+G4+C5 hF4+A4+C5 | wD4+G4+B4 | hF4+A4+C5 hF4+G4+B4 | wE4+A4+C5"),
    bs("hF3 hG3 | wC3 | hC3 hF3 | wC3 | hC3 hF3 | wG3 | hF3 hG3 | wA3")],
       chords=L("F G7@3 | C | C F@3 | C | C F@3 | G | F G7@3 | Am"), roman=L("IV V7@3 | I | I IV@3 | I | I IV@3 | V | IV V7@3 | vi"), home="C",
       strict=True, breaks=(5,), dbl=(2, 4, 6), bpm=80),
 Piece("borrowed", "Borrowed from the minor side", [
    rh("wE4+G4+C5 | wF4+A4+C5 | wF4+Ab4+C5 | wE4+G4+C5 | wE4+G4+C5 | wEb4+Ab4+C5 | wF4+Bb4+D5 | wE4+G4+C5"), bs("wC3 | wF3 | wF3 | wC3 | wC3 | wAb2 | wBb2 | wC3")],
       chords=L("C | F | Fm | C | C | Ab | Bb | C"), roman=L("I | IV | iv | I | I | bVI | bVII | I"), home="C", strict=True, breaks=(5,), dbl=(4,), bpm=88),
 Piece("secondary", "Secondary dominants", [
    rh("wE4+G4+C5 | wE4+G4+C#5 | wF4+A4+D5 | wF4+G4+B4 | wE4+G4+C5 | wD4+G#4+B4 | wE4+A4+C5 | wF#4+A4+C5"), bs("wC3 | wA2 | wD3 | wG2 | wC3 | wE3 | wA2 | wD3")],
       chords=L("C | A7 | Dm | G7 | C | E7 | Am | D7"), roman=L("I | V7/ii | ii | V7 | I | V7/vi | vi | V7/V"), home="C", strict=True, breaks=(5,), bpm=92),
 Piece("pivot", "From C to G by a shared chord", [rh("wE4+G4+C5 | wE4+A4+C5 | wF#4+A4+C5 | wG4+B4+D5"), bs("wC3 | wA2 | wD3 | wG2")],
       chords=L("C | Am | D7 | G"), roman=L("IV | ii | V7 | I"), home="G", strict=True, bpm=88),
 Piece("twofive", "ii-V-I with color", [rh("hF4+A4+C5+E5 hF4+A4+B4+E5 | wE4+G4+B4+D5"), bs("hD3 hG2 | wC3")],
       chords=L("Dm9 G13@3 | Cmaj9"), home="C", strict=True, shrink=False, bpm=84),
 Piece("motif", "A motif and what you can do to it", [tr("eG4 eA4 qC5 hr | eG4 eA4 qC5 hr | eA4 eB4 qD5 hr | eC5 eA4 qG4 hr | qG4 qA4 hC5 | eG4 eA4 eC5 eD5 hE5")],
       marks=L("motif | repeat | sequence | backward | stretched | extended"), bpm=96, breaks=(4,)),
 Piece("tension", "Four kinds of outside note", [
    tr("qE5 qD5 hC5 | qG4 eA4 eG4 qE4 qC5~ | qC5 qB4 hG4 | qF5 qE5 hC5"), rh("wE4+G4+C5 | wC4+E4+G4 | wD4+G4+B4 | wE4+G4+C5"), bs("wC3 | wC3 | wG2 | wC3")],
       chords=L("C | C | G | C"), strict=True, marks=L("passing@2 | neighbor@2.5 | suspension | leaning_note"), bpm=76),
 Piece("bass", "Five bass lines, one progression", [
    bs("wC3 | wA2 | wF2 | wG2 | qC3 qG2 qC3 qG2 | qA2 qE3 qA2 qE3 | qF2 qC3 qF2 qC3 | qG2 qD3 qG2 qD3 | qC3 qE3 qG2 qG#2 | qA2 qC3 qE3 qE2 | qF2 qA2 qC3 qF#2 | qG2 qA2 qB2 qD3 | "
       "q.C3 eC3 er eC3 eD3 eE3 | q.A2 eA2 er eA2 eG2 eE2 | q.F2 eF2 er eF2 eG2 eA2 | q.G2 eG2 er eG2 eA2 eB2 | eC3 eC3 eC3 eC3 eC3 eC3 eC3 eC3 | eC3 eC3 eC3 eC3 eC3 eC3 eC3 eC3 | eC3 eC3 eC3 eC3 eC3 eC3 eC3 eC3 | eB2 eB2 eB2 eB2 eB2 eB2 eB2 eB2", program=33)],
       chords=L(" | ".join(["C | Am | F | G"] * 4 + ["C | Am/C | F/C | G/B"])), breaks=(5, 9, 13, 17), dbl=(4, 8, 12, 16),
       marks=L("A._roots | | | | B._root_and_fifth | | | | C._walking | | | | D._syncopated | | | | E._pedal | | | "), bpm=100),
 Piece("prosody", "Same words, two settings", [tr("qG4 qB4 qA4 qC5 | qA4 qG4 qG4 qE4 | wG4 | qr er eG4 qB4 qA4 | q.C5 eA4 qG4 eG4 eE4 | wG4",
       words=L("I left the win- | dow o- pen for | you | I *left the | *win- dow *o- pen for | *you"))], bpm=92, dbl=(3,), breaks=(4,)),
]
