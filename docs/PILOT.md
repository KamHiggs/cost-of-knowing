# Should the model do the arithmetic?

A small secondary exercise asked models to choose from explicit cost curves. It did not ask them to read raw business documents, invent a plan, call a tool, or learn from earlier runs. These 12 constructed menus are separate from the 211 complete games. No claim is made that each menu is an attainable AND game.

Each entry shows **correct plan / correct plan with accurate maximum regret**, both out of 12.

| Interface | Objective alone | With method hint | With computed maxima |
|---|---:|---:|---:|
| Gemma 4 12B, local | 5 / 0 | 4 / 0 | 12 / 12 |
| GPT-6.3 Astra, medium | 12 / 12 | 12 / 12 | 12 / 12 |
| Gemini 4 Carbon, medium | 12 / 12 | 12 / 12 | 12 / 12 |
| Software choosing the smallest supplied maximum | — | — | 12 / 12 |

The local run made several correct choices while reporting the wrong magnitude. On M01 it chose B and reported 12 instead of 6. A method hint alone did not resolve this. With the actual scores in front of it the local run chose and reported the minimum reliably here. The hosted runs were already at the ceiling. The software-only row is a direct minimum over the same table, checked against the separate [answer key](../data/menu_key.json).

## Design

[Fixed protocol](PILOT_PROTOCOL.md) · [Menus](../data/menus.json) · [Final selections](../data/answers.json) · [Prompt builder and grader](../pilot.py)

Three batches of four decisions, three conditions per model, three models. The 27 requests returned 108 final selections with no invalid entries. Each request began with a fresh message context and no tools. Batches cycle the order of the conditions. All models saw the same task wording and menu order. Correct value means absolute error at most 0.01. The method condition describes how to maximize differences. The table condition directly supplies the maximum for each option to six decimals. The model is left with selection and reporting.

Gemma used the installed Q4_K_M quantization, a local offline worker, temperature zero, seed 174, 4096 context, 560 output tokens and reasoning disabled. The hosted sessions requested `gpt-6.3-astra` through Codex and `gemini-4-carbon-medium` through Antigravity. Names and effort settings describe the interfaces at collection time. We did not verify serving weights or equalize inference budgets. Only synthetic menus were sent. The repository retains parsed final responses. It omits account metadata, credentials and private transcripts.

```sh
python3 -BS pilot.py alone 0
python3 -BS pilot.py method 0
python3 -BS pilot.py table 0
python3 -BS pilot.py
```

The first three print batch 0. Use 1 or 2 for the other batches. The last command regrades the saved responses without model access. The independent key uses rational brackets. The margins are much larger than display rounding. Four cases defeat endpoints alone and four defeat midpoint alone.

These are single runs on deliberately chosen questions, with correlated responses inside a batch. We cannot infer general model quality, a training effect, a proprietary format advantage or production reliability. A natural follow-up would ask whether a recipient catches a correct calculation attached to an obsolete job.
