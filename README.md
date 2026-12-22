# MusicTheoryPE — The "Pro Enough" Guide to Music Theory & Songwriting

A friendly, practical, zero-gatekeeping guide to why songs work and how to write your own: rhythm, scales, harmony, melody, groove and lyrics, with one complete original song built from a blank page. For self-taught players, producers and songwriters.

## Files in This Repository

- **[`pro-enough-music-theory-songwriting-guide.md`](pro-enough-music-theory-songwriting-guide.md)** — Full Markdown source (with engraved music, Mermaid diagrams, tables, and exercises).
- **[`pro-enough-music-theory-songwriting-guide.html`](pro-enough-music-theory-songwriting-guide.html)** — Standalone, offline, print-ready HTML handout.
- **[`pro-enough-music-theory-songwriting-guide.pdf`](pro-enough-music-theory-songwriting-guide.pdf)** — Ready-to-share PDF version.
- **[`figures/`](figures/)** — SVG diagrams and engraved music examples, plus `make_figures.py`, the script that regenerates the diagrams.
- **[`code/`](code/)** — The music itself: every example, drum grid and the Part 5 song as plain text, the scripts that check and engrave them, `midi/` (a MIDI file of every example to listen to) and `mei/` (standard notation files).

## What's Inside

1. **Part 1: What Theory Is, and What Sound Does** — A 90-second history, whose theory this is, overtones, tuning and intervals.
2. **Part 2: Rhythm, Scales and Keys** — Meter and the grid, syncopation, swing and polyrhythm, major and minor, modes, pentatonics and the blues.
3. **Part 3: Harmony** — Chords and symbols, color, voice leading, function and cadences, progressions, borrowed chords, changing key, and harmony by genre.
4. **Part 4: Melody, Groove and Words** — Motifs and contour, melody over chords, bass lines, grooves, form and hooks, lyrics, rhyme and prosody.
5. **Part 5: Running Scenario: One Song from a Blank Page** — "Never Changed the Lock," from first idea through weaker drafts to a finished lead sheet, arrangement and MIDI file.
6. **Part 6: Out in the Real World** — Writing for real instruments, ear training, co-writing, demos, copyright, splits and royalties, AI tools, and the "My song isn't working, now what?" troubleshooting playbook.
7. **Appendix A:** The "Pro Enough" Music Theory & Songwriting Cheat Sheet.
8. **Appendix B:** A–Z Glossary.
9. **Appendix C:** Where to Learn More.
10. **Appendix D:** Answers to the Try It Yourself Problems.

All tunes are in the public domain or original to this guide. The original music has been checked by software, and not yet performed.

## Build

```bash
~/Claude/pe-guides-kit/.venv/bin/python ~/Claude/pe-guides-kit/build_guide.py pro-enough-music-theory-songwriting-guide.md
```

Check, engrave and export the music, redraw the diagrams, then check the theory named in the text:

```bash
uv run --no-project --with verovio --with mido python code/build.py
uv run --no-project --with verovio --with mido python figures/make_figures.py
python3 code/verify_guide.py
```

## Read It Online

The latest edition of every guide in the series is at **[proenough.com/guides](https://proenough.com/guides/)**.

## Suggest a Change

Corrections and improvements are welcome, and wrong notes most of all. [Open an issue](../../issues/new/choose) to flag a mistake, or send a pull request that edits `pro-enough-music-theory-songwriting-guide.md` (the HTML and PDF are rebuilt after merging). Music fixes go in `code/`. See [`CONTRIBUTING.md`](CONTRIBUTING.md) for the details.

## License

© 2026 Sam Posten, ProEnough LLC. Licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) (see [`LICENSE`](LICENSE)). You're free to read, print, share, and adapt it, including for classes and workshops, as long as you credit "Sam Posten, ProEnough LLC (proenough.com)" and share adapted versions under the same license.
