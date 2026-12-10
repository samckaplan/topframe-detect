# topframe-detect

**Explainable AI-text detection in ~11 MB. No model download, no API key, no network.**

Most detectors are a black box with a percentage attached. This one reads the
text, measures sixteen stylometric features, and shows you exactly which ones
pushed the score up — including the three sentences doing the most damage.

![topframe-detect scoring a sample: 85.7 / 100, likely AI, with the signal table](assets/ui-detect.png)

> The score is a **style hint, not an authorship verdict**. Detectors disagree
> with each other, and the research on how badly they fail is in
> [docs/DETECTION-RESEARCH.md](docs/DETECTION-RESEARCH.md). Treat the number as
> one signal among several.

## Install

No dependencies. Run it from a checkout, from any directory:

```sh
git clone https://github.com/samckaplan/topframe-detect
cd topframe-detect
./bin/topframe-detect --version
./bin/topframe-detect serve          # web UI on 127.0.0.1:8766
```

Or install the command:

```sh
python3 -m venv ~/.venvs/detect && ~/.venvs/detect/bin/pip install .
~/.venvs/detect/bin/topframe-detect detect draft.txt
```

On macOS there is a double-clickable app:

```sh
./packaging/macos/install-app.sh     # installs /Applications/Topframe Detect.app
```

## Use

```sh
topframe-detect detect draft.txt              # human-readable report
topframe-detect detect draft.txt --json       # machine-readable
cat draft.txt | topframe-detect detect -      # stdin
topframe-detect detect draft.txt --fail-over 50   # exit 1 if the score is >= 50
topframe-detect bench                         # timing + peak RSS
topframe-detect serve                         # local web UI
```

The UI has one job: paste, analyze, read the signals. Click a suspect sentence
to jump to it in the editor. Deep links: `/?demo=detect`.

## What the score means

Each feature is mapped onto a 0–1 axis between a typical human value and a
typical model value, averaged with fixed weights, and squashed through a
logistic. Nine of the fifteen weighted signals:

| Signal | Human | Model | Weight |
| --- | ---: | ---: | ---: |
| Sentence-length variance (CV) | 0.70 | 0.35 | 16% |
| Cliché phrases per 100 words | 0.08 | 1.50 | 15% |
| Contractions per 100 words | 2.40 | 0.15 | 10% |
| Transition openers per 100 words | 0.40 | 1.90 | 10% |
| Mean sentence length | 17 words | 27 words | 8% |
| Sentences within ±2 words of the mean | 0.18 | 0.38 | 5% |
| Em dashes per 1k chars | 0.30 | 2.20 | 5% |
| Commas per sentence | 1.30 | 2.60 | 5% |
| Sentence-opener variety | 0.60 | 0.30 | 5% |

The rest cover punctuation variety, mean word length, paragraph-length
variance, three-item lists, questions and uniform sentence starts.

Verdict bands: `<20` likely human, `<40` leaning human, `<60` mixed, `<78`
leaning AI, else likely AI. Samples under ~110 words are flagged as noisy.

## Performance

Measured on a 2020 MacBook Air, Python 3.9, one process per row. A bare
interpreter is 7.8 MB, so the detector adds about 3 MB.

| Input | Words | detect | Peak RSS |
| --- | ---: | ---: | ---: |
| 1.2 KB article | 155 | 1.1 ms | 10.6 MB |
| 9.3 KB essay | 1,240 | 4.3 ms | 10.8 MB |
| 69.5 KB long read | 9,300 | 26.5 ms | 13.0 MB |
| 695 KB book | 93,000 | 263 ms | 35.8 MB |

Reproduce with `python3 bench/measure.py`.

## Honest limits

- **This is not evidence of authorship.** GPTZero, Turnitin and OpenAI's
  (withdrawn) classifier all have documented error rates and disagree with each
  other; GPT detectors systematically misclassify non-native English writers as
  AI. See [docs/DETECTION-RESEARCH.md](docs/DETECTION-RESEARCH.md).
- **A low score does not prove human writing**, and a high score does not prove
  machine writing. It measures a set of surface patterns.
- English only. Not for code.
- The thresholds are calibrated on the fixtures in `tests/fixtures`; tune
  `RAMPS` in `topframe_detect/detect.py` if your domain differs.

## Project layout

```
topframe_detect/
  text.py       segmentation and tokenising
  features.py   the 16 statistics
  detect.py     anchors, weights, logistic, per-sentence explanations
  lexicons.py   cliché and transition lists, in plain data
  server.py     stdlib http.server, loopback only
  ui/           index.html, app.css, app.js — no framework, no build step
  cli.py        argparse front end, JSON mode, exit codes
tests/          24 unit, server and CLI tests
docs/           the detection/humanization literature review
bench/          measure.py reproduces the memory table
```

Roughly 1,700 lines including tests, UI and docs.

## Development

```sh
make test    # python3 -m unittest discover -s tests -v
make bench
make serve
make app     # build the macOS app
```

## Related

- [ai-humanizer](https://github.com/samckaplan/ai-humanizer) — the rule-based humanizer,
  now a separate project. Detection and rewriting are deliberately not coupled.

## Contributors

- [@samckaplan](https://github.com/samckaplan)
- [@ollama123](https://github.com/ollama123)

## License

MIT.