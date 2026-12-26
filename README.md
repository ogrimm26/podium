# Podium

A conducting game for a phone. Eighteen famous pieces, an orchestra of recorded players, and your finger for a baton.

Land on the beat, or on a note you love, and the hall lights up. Height is loudness. A tap brings a section out. Swell gathers the whole orchestra and lets it bloom, and Pace leans the tempo.

## Play it

The finished page is in `dist/`. It has to come from a web server, because it loads its sounds and scores as it needs them. With Python 3:

```
python3 -m http.server 8000 -d dist
```

Then open http://localhost:8000. Nothing has to be installed. The lettering comes from Google Fonts, so without a connection the page falls back to plain fonts.

Two things depend on where the page is opened:

- **Vibration and waving the phone:** these need a phone, and waving also needs an `https` address.
- **Saving a recording:** this works only when the page runs as a Claude artifact. Elsewhere the button stays hidden. Hearing a performance back works everywhere.

## Change it

Edit the files in `src/`, then build. This needs only Python 3.

```
python3 build.py
```

| Folder | What it holds |
| --- | --- |
| `src/` | The game: `engine.js` (sound), `conductor.js` (the hand, the beat, Swell and Pace), `stage.js` and `paint.js` (the hall and the players), `glyphs.js` (music signs), `lesson.js`, `app.js`, `page.html` |
| `dist/` | The page itself, with `scores/` and the recordings in `snd/` |
| `tools/` | Python that makes the scores and the recordings; `pieces.py` holds the programme and its notes |
| `events/` | Notes read out of the LilyPond scores, the starting point for `dist/scores/` |
| `lily/` | How those notes were read out |
| `test/` | A pretend browser with pretend hands |

## Rebuild the scores

Each of these writes to `dist/scores/`. Finish with `resh.py`, which works out the two staves shown on screen. `clair.py`, `adagio.py`, `air.py`, `king.py`, `toccata.py`, `k488.py` and `lesson.py` write one piece each, and `score.py` writes the others by name:

```
python3 tools/score.py b7_2 b5_1 egm aase ekn m25 mfo
python3 tools/k488.py
python3 tools/resh.py
```

`be4`, `dv2`, `dv4`, `mo4` and `tc3` are read from the MCTL Symphony Dataset, which is not in this repository. Clone it into `samples/mctl-symphony-dataset`, or set `PODIUM_MCTL`.

## Rebuild the recordings

You only need this to change the instruments. It takes the original sample sets (`samples/vsco-2-ce` and `samples/salamander`, or `PODIUM_VSCO` and `PODIUM_SALAMANDER`), ffmpeg, and the Python packages numpy, scipy, soundfile and soxr. In order, run `ana.py`, `bank.py build/banks`, `timp.py`, `harp.py`, `perc.py`, `piano.py`, `hall.py` and `enc.sh`, all in `tools/`.

## Test it

```
npm install
npm test
```

This plays the real page in a pretend browser, in about a minute and a half. It needs Node 22. The other files in `test/` can be run one at a time, and the first line of most of them says what they measure. Those that render sound (`render`, `driven`, `long`, `pack`) first need `python3 tools/unpack.py`, which needs ffmpeg.

## Credits

The recordings, scores and fonts come from other people, under open licences. See [CREDITS.md](CREDITS.md).
