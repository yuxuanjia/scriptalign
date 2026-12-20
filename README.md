# ScriptAlign

Match written cues to timestamped dialogue, including repeated lines, missed cues and unscripted interruptions. Runs locally in Python 3.9+ using the standard library.

[Script](examples/scene.txt) · [Timed speech](examples/heard.csv) · [Alignment](examples/result.json)

```sh
python3 scriptalign.py examples/scene.txt examples/heard.csv > alignment.json
python3 -m unittest -v
```

## A rehearsal with a missing line

| Written cue | Time (s) | Finding |
|---|---|---|
| Wait for the light. | 2.1–3.8 | Two segments, one plural ending, similarity 0.968 |
| 别走。 | 4–4.8 | First occurrence |
| — | 5–6 | Unscripted request to change a prop |
| 灯在哪里？ | — | No matching segment |
| 别走。 | 6.3–7 | Second occurrence |

## How it works

Supply one spoken line per nonempty line and a UTF-8 CSV with start, end and text columns. Use seconds and non-overlapping intervals. Remove speaker labels and stage directions that are not spoken.

Unicode normalization, case folding and punctuation removal precede a global dynamic program. Each cell can consume one line and one segment, merge two adjacent items on either side, or leave an item unmatched. The score uses SequenceMatcher character similarity. Pairs below 0.52 are excluded. A gap costs 0.44 and merging adds 0.24. These are heuristic defaults.

The grid takes O(lines × segments) memory and performs character comparisons per cell. Split long plays by scene. Repeated identical lines can be ambiguous, and the model cannot reorder cues. Grouped lines share a time interval. Similarity is not a calibrated confidence score. The tool accepts transcripts only and does not transcribe audio.
