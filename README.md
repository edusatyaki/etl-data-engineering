# ETL and Data Engineering

Lecture slides and worksheets for the ETL and Data Engineering course (B.Tech CS & DS): 30 lectures of 60 minutes, one class a week, each with a slide deck, a printable worksheet and a worksheet PDF. Every lecture uses the same running case, BazaarKart, an online retail store, and the same cast of (fictional) people who work there.

Open `index.html` to browse all lectures. Each lecture has a Slides tab (35 slides at most), a Worksheet tab and an Extra tab with check values, reference tables and practice.

## Slide controls

- Right arrow, Space or a click: next step or slide. Left arrow: back.
- `O`: overview of all slides. `F`: full screen.
- Answers on recap and prediction slides show on the next click.
- Five timed questions per lecture: the slide counts down 10 seconds, then moves to the answer. Pick with a click, `A` to `D` or `1` to `4`. `P` pauses, and there are buttons for +10 seconds and for showing the answer early.

## Folder layout (source)

```
sessions/sNN.txt   content of lecture NN: slides, then the worksheet after "=== worksheet"
engine/            deck.css, deck.js, worksheet.css, hub.html, fonts
engine/photos/     real-life photos and credits.json (author, licence, source)
people.py          the cast and their drawn avatars
build.py           turns the session files into the site in dist/
```

## Build

```
python3 build.py          # slides and worksheets
python3 build.py --pdf    # also worksheet.pdf for every lecture (needs Google Chrome)
```

Each build clears `dist/` and builds it again, so run with `--pdf` before publishing or the PDFs will be missing.

Slides after `== appendix` go to `extra.html`, the Extra tab. The build stops if a main deck passes `MAX_SLIDES`.

Class length, classes per week, seconds per question and the mid-sem position are constants at the top of `build.py`.

## Slide types for scenarios and questions

```
== story PHOTO | Title        scene with a photo and a dialogue between the cast
== real PHOTO | Title         photo with a real life to data engineering mapping
== mcq ...                    timed question; the answer slide is added automatically
```

Photos come from Wikimedia Commons under open licences. The credit is on each slide and on `credits.html`.

## Publish on GitHub Pages

The site is served from the `docs/` folder of the `main` branch. After changing content:

```
python3 build.py --pdf
rsync -a --delete dist/ docs/
git add -A && git commit -m "Update lectures" && git push
```

`docs/` has a `.nojekyll` file, so GitHub serves the files as they are.

All paths are relative, so the site works from any repository name.
