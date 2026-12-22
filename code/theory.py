"""Just enough music theory in code to check this guide's claims. No dependencies.

Notes are spelled, not just numbered: E# and F are the same piano key but different answers.
Examples:  spell("C", "m3") -> "Eb"    chord_notes("Bbmaj7") -> ['Bb','D','F','A']
           scale("D dorian") -> ['D','E','F','G','A','B','C']   roman("V7/ii", "C") -> "A7"
"""
import re

LETTERS = "CDEFGAB"
NATURAL = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
# interval name -> (letter steps, half steps)
INTERVALS = dict(P1=(0, 0), m2=(1, 1), M2=(1, 2), m3=(2, 3), M3=(2, 4), P4=(3, 5), A4=(3, 6), d5=(4, 6), P5=(4, 7),
                 A5=(4, 8), m6=(5, 8), M6=(5, 9), d7=(6, 9), m7=(6, 10), M7=(6, 11), P8=(7, 12), m9=(8, 13), M9=(8, 14),
                 A9=(8, 15), P11=(10, 17), A11=(10, 18), m13=(12, 20), M13=(12, 21))
NAMES = {"unison": "P1", "minor second": "m2", "major second": "M2", "minor third": "m3", "major third": "M3",
         "perfect fourth": "P4", "tritone": "A4", "augmented fourth": "A4", "diminished fifth": "d5", "perfect fifth": "P5",
         "minor sixth": "m6", "major sixth": "M6", "minor seventh": "m7", "major seventh": "M7", "octave": "P8"}
CHORDS = {"": "P1 M3 P5", "m": "P1 m3 P5", "dim": "P1 m3 d5", "aug": "P1 M3 A5", "sus4": "P1 P4 P5", "sus2": "P1 M2 P5",
          "5": "P1 P5", "6": "P1 M3 P5 M6", "m6": "P1 m3 P5 M6", "7": "P1 M3 P5 m7", "maj7": "P1 M3 P5 M7", "m7": "P1 m3 P5 m7",
          "m7b5": "P1 m3 d5 m7", "dim7": "P1 m3 d5 d7", "mmaj7": "P1 m3 P5 M7", "7sus4": "P1 P4 P5 m7", "add9": "P1 M3 P5 M9",
          "madd9": "P1 m3 P5 M9", "9": "P1 M3 P5 m7 M9", "maj9": "P1 M3 P5 M7 M9", "m9": "P1 m3 P5 m7 M9",
          "7b9": "P1 M3 P5 m7 m9", "7#9": "P1 M3 P5 m7 A9", "13": "P1 M3 P5 m7 M9 M13", "m11": "P1 m3 P5 m7 M9 P11",
          "maj7#11": "P1 M3 P5 M7 A11", "6/9": "P1 M3 P5 M6 M9"}
SCALES = {"major": "P1 M2 M3 P4 P5 M6 M7", "ionian": "P1 M2 M3 P4 P5 M6 M7", "dorian": "P1 M2 m3 P4 P5 M6 m7",
          "phrygian": "P1 m2 m3 P4 P5 m6 m7", "lydian": "P1 M2 M3 A4 P5 M6 M7", "mixolydian": "P1 M2 M3 P4 P5 M6 m7",
          "aeolian": "P1 M2 m3 P4 P5 m6 m7", "locrian": "P1 m2 m3 P4 d5 m6 m7", "natural minor": "P1 M2 m3 P4 P5 m6 m7",
          "harmonic minor": "P1 M2 m3 P4 P5 m6 M7", "melodic minor": "P1 M2 m3 P4 P5 M6 M7",
          "major pentatonic": "P1 M2 M3 P5 M6", "minor pentatonic": "P1 m3 P4 P5 m7", "minor blues": "P1 m3 P4 d5 P5 m7",
          "major blues": "P1 M2 m3 M3 P5 M6"}


def plain(s):
    return s.replace("♯", "#").replace("♭", "b").replace("𝄫", "bb").replace("°7", "dim7").replace("°", "dim")


def pc(note):
    return (NATURAL[note[0]] + note.count("#") - note[1:].count("b")) % 12


def spell(root, interval):
    steps, semis = INTERVALS[interval]
    letter = LETTERS[(LETTERS.index(root[0]) + steps) % 7]
    diff = (pc(root) + semis - NATURAL[letter] + 6) % 12 - 6
    return letter + ("#" * diff if diff >= 0 else "b" * -diff)


def interval_between(low, high):
    """names of the interval(s) from low up to high, within one octave"""
    st = (LETTERS.index(high[0]) - LETTERS.index(low[0])) % 7
    ht = (pc(high) - pc(low)) % 12
    return [k for k, (s, h) in INTERVALS.items() if h <= 12 and s % 7 == st and h % 12 == ht]


def split_symbol(sym):
    sym = plain(sym)
    m = re.fullmatch(r"([A-G](?:#|b)?)(.*)", sym)
    if not m: raise ValueError(sym)
    root, rest, bass = m[1], m[2], None
    b = re.search(r"/([A-G](?:#|b)?)$", rest)
    if b: bass, rest = b[1], rest[:b.start()]
    if rest not in CHORDS: raise ValueError(f"unknown chord {sym}")
    return root, rest, bass


def chord_notes(sym):
    root, kind, _ = split_symbol(sym)
    return [spell(root, i) for i in CHORDS[kind].split()]


def scale(name):
    root, kind = plain(name).split(" ", 1)
    kind = kind.lower()
    return [spell(root, i) for i in SCALES["natural minor" if kind == "minor" else kind].split()]


ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII"]
SUFFIX = {"": "", "7": "7", "maj7": "maj7", "dim": "dim", "dim7": "dim7", "ø7": "m7b5", "+": "aug", "sus4": "sus4", "sus2": "sus2",
          "7sus4": "7sus4", "add9": "add9", "9": "9", "maj9": "maj9", "7b9": "7b9", "6": "6", "13": "13"}


def roman(num, key):
    """chord symbol for a Roman numeral; key is 'G' or 'E minor'. In minor, III VI VII sit on the natural minor scale."""
    num = plain(num)
    tonic, minor = (key.split()[0], "minor" in key)
    if "/" in num:
        num, of = num.split("/")
        target = split_symbol(roman(of, key))[0]
        return roman(num, target)
    m = re.fullmatch(r"(b|#)?([IVivV]+)(.*)", num)
    if not m or m[2].upper() not in ROMAN: raise ValueError(num)
    deg = ROMAN.index(m[2].upper())
    root = scale(f"{tonic} {'natural minor' if minor else 'major'}")[deg]
    if minor and deg == 6 and m[2].islower() and "dim" in m[3]: root = spell(tonic, "M7")   # leading-tone chord
    if m[1]: root = root[:-1] if (m[1] == "b" and root.endswith("#")) or (m[1] == "#" and root.endswith("b")) else root + m[1]
    kind = SUFFIX[m[3]]
    if m[2].islower() and not kind.startswith(("dim", "m7b5")): kind = "m" + kind
    return root + kind


def same_chord(a, b):
    ra, ka, _ = split_symbol(a); rb, kb, _ = split_symbol(b)
    return ra == rb and ka == kb


if __name__ == "__main__":
    print(chord_notes("Bbmaj7"), scale("D dorian"), roman("V7/ii", "C"), roman("iv", "G"), interval_between("C", "Eb"))
