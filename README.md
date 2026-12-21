# The cost of knowing more

**When the next question could cost you your last backup, which question is worth asking?**

A research project by [Kamden Higgs](https://github.com/KamHiggs) · [Higgs AI](https://www.higgsaillc.com/) · Technical note and offline benchmark

![Three plans compete as the chance of losing a backup changes. The gold plan is never cheapest, but has the smallest worst-case regret among fixed plans.](assets/decision.png)

Imagine a courier checking whether a shipment needs a replacement carrier. The original booking might have worked. Checking it takes time. After a confirmed failure, every follow-up question risks losing the backup slot. Nobody knows the true risk in advance.

We built a small game where you can check every decision. In one of the 192 broad examples, **the best fixed plan is never the cheapest at any known risk**. A fair coin between two other plans beats it in expectation at every risk. That sounds contradictory until you specify who knows what, and when.

## Try it in a minute

Download this repository, unzip it and open [lab.html](lab.html) locally. No setup, network or login. GitHub shows the source of HTML files. In **Tradeoff**, move the slider and try the fair coin. In **Trap**, compare 25%, 75% and 50%. In **Bounds**, hold time fixed and add a fact. In **All jobs**, select **Extra tie** to test the limit of the idea.

To check the claims, use Python 3.9 or newer from the repository root. No packages to install.

```sh
python3 -BS certificates.py
python3 -BS solver.py data/compromise.json
python3 -BS verify.py
```

The first command checks both examples. The second solves the [207-plan game](data/compromise.json) and selects W, with worst regret **43/64**. The third replays the benchmark and tests.

Running `python3 -BS solver.py data/example.json` uses the separate **17-plan trap** (25–75% expiry) and returns `[0, "?", 1, "rescue"]` with maximum regret **6/5**. Test fact 0, book and check, then test fact 1 only on failure. Attempt the backup if still needed. At 75% expiry (1/4 survival) this plan pays 6/5 extra. Checking only the endpoints picks P, which checks the booking before both tests. Its apparent regret is zero, yet P pays 14/5 extra at 50% expiry. Stop on a false answer or verified success. The result is a contingent plan, never an instruction to book anything.

[Illustrated note (PDF)](docs/The-Cost-of-Knowing-More.pdf) · [Rules and input format](docs/GAME.md) · [All results](audit/RESULTS.md) · [Proofs](docs/NOTE.md) · [Independent replay](docs/REPLAY.md)

## What changed the answer

Regret is the **extra expected cost** above a planner who knows the risk but still cannot see the future. We choose a plan that minimizes its largest regret. The numbers below are synthetic cost units. In this job, each test after a failed booking can cost us the backup with probability **0–10%**.

All three plans test fact 1 first. **U** books without checking. **W** checks the booking and, if it failed, tests fact 0. **A** does the same but tests fact 2 before fact 0. After a failure, W and A try the backup if still needed. A false test or confirmed success ends the job.

| Allowed choice in the 207-plan game | Worst expected regret |
|---|---:|
| Best single plan, W | 43/64 ≈ 0.672 |
| Fair coin between U and A | 125/256 ≈ 0.488 |
| Best private mix, 625/1197 on U | 17875/38304 ≈ 0.467 |

The risk has to be fixed before the draw is revealed. If it can adapt to the selected plan, W wins again. A single draw can be worse. The practical lesson is about **which plans survive a search**. Throwing away every plan that never wins at a known risk discards the unique best deterministic choice here. [See the exact argument and executable certificate.](audit/MIXTURE.md)

**How far does this go?** In a follow-up on the same games, a private draw strictly improved on every fixed plan in 26 of 192 broad jobs and all 19 designed stress cases. The other 166 tied at zero. A separate program verified matching upper and lower bounds for all 211. Then we constructed an 11-plan example where the best fixed plan has positive regret and even the best mix cannot improve it. [All certificates and the extra counterexample](docs/MIXES.md).

## How often did the shortcut fail?

All methods saw the same plans. Each grid chose a plan using only its listed risk values. We then scored that choice over the entire interval. A forced miss means every tied choice is worse than the continuous optimum.

| Comparison | 192 broad synthetic games | 19 designed stress cases |
|---|---:|---:|
| Single midpoint | 1 | 2 |
| Two endpoints | 0 | 11 |
| Five evenly spaced points | 0 | 6 |
| Seventeen evenly spaced points | 0 | 2 |

The cheap endpoint rule tied on all 192 broad cases. Half allowed at most one follow-up. In 166 a single plan stayed optimal throughout. The stress cases deliberately target narrow decision changes. Each multi-point grid had two further tie-dependent misses there. The largest forced penalty for the seventeen-point grid was only **1/288**. These frequencies do not estimate real-world prevalence. [Frozen design](docs/PROTOCOL.md) · [Case generator](generate.py) · [Detailed counts](data/results.json)

## When can you stop checking?

* **Cheap certificate.** If a plan tied for first at the endpoints has a straight-line cost curve, it achieves the best possible worst regret. This check settled 191 of 192 broad cases. A curved winner triggers a continuous check when no straight-line winner ties.
* **A sharp boundary.** Under full 0–100% uncertainty, with two facts and three ticks, endpoints always suffice when the primary success probability is at most 75%. Add a third fact with the same time budget and the guarantee falls to 50%. The [classification](docs/CLASSIFICATION.md) gives the sharp worst-case limits for every fact count and horizon under the stated assumptions.
* **Exact search.** The solver merges equivalent histories and uses ordered matrix search to avoid pricing every pair. The subset count can still grow exponentially. [Algorithm and arithmetic limits](docs/METHOD.md)

## What happened with language models?

We ran a separate [12-menu pilot](docs/PILOT.md). A local model chose correctly on 5/12 alone, 4/12 with a method hint and 12/12 with computed scores. Both hosted models scored 12/12 without help. A simple program choosing the lowest computed score also got 12/12. This is a small division-of-labor experiment. The last condition supplies the calculation directly.

## What to challenge

This project studies a specified mathematical game. It makes no claim of literature priority, operational savings or general AI improvement. The proof assumes independent exact tests, a single hidden risk, no repeated questions, and no learning across jobs. Sharpness can require extreme prices.

Kamden Higgs set the question and directed the research. AI systems contributed to the mathematics, code, testing and critique. [Research process, prior work and limitations](docs/RESEARCH.md). No independent human peer review is claimed.

A particularly useful challenge would be a small legal input where the exact recommendation and an independently enumerated optimum disagree. Include the input, the two plans, and the risk at which the comparison fails. Please use synthetic inputs only.


## Citation and reuse

Higgs, Kamden. *The cost of knowing more*. Higgs AI, version 0.1.0. Research software and technical note. [Citation metadata](CITATION.cff).

This version includes no separate reuse license. For licensing or collaboration, contact [Higgs AI](https://www.higgsaillc.com/).
