# Where this work fits

Kamden Higgs, Higgs AI · Research note 0.1.0

**Question.** How should we decide whether to ask another question when the act of checking can permanently remove a way to recover? We study the cost of acquiring information when a backup can disappear. The answer depends on which actions are allowed, what risk is unknown and who can see a decision before that risk is set.

## Prior work a reader should compare

* Costly testing under a deadline has a substantial research history. Agnetis, Hermans, Leus and Rostami study time limits and capacity in testing and search. Our planner has one sequence of actions and a backup exposed only after a confirmed failure. [Time-critical testing and search problems](https://arxiv.org/abs/2101.05473).
* Researchers have optimized inspection jointly with the decision to abandon a mission under partial observation. We use a much smaller observation model, with exact tests and hidden loss of a single recovery option. [Optimal joint inspection and mission abort policy for a partially observable system](https://www.sciencedirect.com/science/article/pii/S0951832022004872).
* Rigter, Lacerda and Hawes study minimax regret in uncertain decision processes, including how uncertainty couples different steps. Our model shares one scalar throughout the job. Resetting it after each question would change the game. [Minimax Regret Optimisation for Robust Planning in Uncertain Markov Decision Processes](https://arxiv.org/abs/2012.04626).
* Mastin, Jaillet and Chin study randomized minimax regret in combinatorial optimization. A private draw changing the value of a game is an established idea. [Randomized Minmax Regret for Combinatorial Optimization Under Uncertainty](https://arxiv.org/abs/1401.7043).
* Our solver uses the matrix search of Aggarwal, Klawe, Moran, Shor and Wilber. The [algorithm note](METHOD.md) shows why the ordered submatrices in this game meet the required condition. [Geometric applications of a matrix-searching algorithm](https://research.ibm.com/publications/geometric-applications-of-a-matrix-searching-algorithm).
* The executable checks here verify particular inequalities and data. Formal verification of decision processes goes well beyond these checks. Chatterjee and colleagues give a useful comparison. [Fixed Point Certificates for Reachability and Expected Rewards in MDPs](https://arxiv.org/abs/2501.11467).
* Gulati and colleagues study when an agent should clarify an instruction over a long workflow. Here we know the price of every test, the facts are binary and the agent cannot write its own questions. The step from this game to an agent in a business is a research question. [Ask Early, Ask Late, Ask Right](https://arxiv.org/abs/2605.07937).

This is a starting bibliography. It cannot establish priority. We invite pointers to earlier equivalent results, especially under different terminology.

## What to examine here

A simple table already exhibits the intuition. Take two states and three rows of costs, (0, 10), (6, 6) and (10, 0). The middle row minimizes the worst loss among fixed choices and never wins in either state. A private coin between the outer rows costs 5 in either state.

The interesting question is which properties survive when **every row has to be a legal plan for the same job**, the state varies continuously and we include all the alternatives. Here are three specific arguments to review.

1. The [207-plan example](../audit/MIXTURE.md) realizes the phenomenon on an entire interval. Its best fixed plan loses to a fair mixture everywhere, so it cannot minimize expected cost under any prior over risks. We prove the optimal mixing weights for this example. The optimizer for arbitrary files solves only the deterministic problem. The [private-draw extension](MIXES.md) checks all 211 original games and describes a separate positive tie.
2. The [sharp bound](NOTE.md) and [classification](CLASSIFICATION.md) locate when testing just the two extremes is enough. Whether a probe and **all** the facts fit in the time budget changes the threshold. The sharpness constructions can require extreme prices. These are worst-case limits on normalized regret.
3. The [search method](METHOD.md) permits a cheap certificate first, then exact comparisons if needed. It avoids enumerating every ordering and comparing every pair. The number of distinct subsets can still be exponential.

## How the work was challenged

Kamden Higgs supplied the irreversibility thesis, set the research direction and commissioned a private, time-bounded challenge through Higgs AI's Crucible process. Codex coordinated the implementation, proofs, evaluation and writing. Additional Codex sessions derived bounds, built a separate hidden-world calculation, checked edge cases and reviewed the presentation. They share a model family.

Claude Code, Gemini and Solara (a ChatGPT session) challenged the framing and candidate methods. Those exchanges helped isolate when the backup becomes vulnerable, expose the danger of pruning a plan that never wins at a fixed risk, and separate a hidden draw from one the risk setter can observe. Review suggestions were checked against the specified game. The final text and implementation have no independent human peer review or endorsement by model providers.

The [case protocol](PROTOCOL.md) preceded scoring. A single midpoint miss in the broad cases led us to inspect the compromise after scoring. The mixture analysis and early-exit count are follow-ups. The [model pilot](PILOT.md) has its own protocol and data. Its supplied-score condition is intentionally easy. It does not measure a CogniMap advantage.

## What could change our minds?

* A legal counterexample to the proposed thresholds or a gap in the limiting constructions.
* A stronger algorithm or an earlier equivalent proof that changes the interpretation of the result.
* A realistic distribution where cheap rules reliably tie. Even here, two endpoints matched the continuous choice on every broad case.
* A practical setting where questions can reopen options, the expiry hazard changes, or records are correlated. Such evidence would require a different model and a fresh comparison.

Use synthetic inputs for reproductions. Please keep real job records, proprietary details and credentials out of examples.
