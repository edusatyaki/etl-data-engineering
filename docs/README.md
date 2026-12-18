# ETL and Data Engineering

Lecture slides and worksheets for the 12-week ETL and Data Engineering course (B.Tech CS & DS): 24 lectures, each with a slide deck, a printable worksheet and a worksheet PDF. Every lecture uses the same running case, BazaarKart, an online retail store.

Open `index.html` to browse all lectures. Each lecture has a Slides tab and a Worksheet tab.

## Slide controls

- Right arrow, Space or a click: next step or slide. Left arrow: back.
- `O`: overview of all slides. `F`: full screen.
- Answers on recap, quiz and prediction slides show on the next click.

## Folder layout (source)

```
sessions/sNN.txt   content of lecture NN: slides, then the worksheet after "=== worksheet"
engine/            deck.css, deck.js, worksheet.css, hub.html, fonts
build.py           turns the session files into the site in dist/
```

## Build

```
python3 build.py          # slides and worksheets
python3 build.py --pdf    # also worksheet.pdf for every lecture (needs Google Chrome)
```

Each build clears `dist/` and builds it again, so run with `--pdf` before publishing or the PDFs will be missing.

## Publish on GitHub Pages

The site is served from the `docs/` folder of the `main` branch. After changing content:

```
python3 build.py --pdf
rsync -a --delete dist/ docs/
git add -A && git commit -m "Update lectures" && git push
```

`docs/` has a `.nojekyll` file, so GitHub serves the files as they are.

All paths are relative, so the site works from any repository name.
