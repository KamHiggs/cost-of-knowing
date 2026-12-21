# Follow-up protocol for private draws

This question arose after the deterministic scores and two mixture examples were known. We reuse all 211 previously scored games, with the unchanged input digest in [the original study](PROTOCOL.md). This is exploratory. It cannot provide out-of-sample evidence. The following decisions were recorded before running the full mixing comparison.

1. Change one rule. The planner can choose any distribution over the legal fixed plans. The expiry probability is set after the distribution is known but before the realized plan is seen. Average the cost over that distribution and game outcomes, then take worst regret over the original continuous interval. The reference knows the risk only.
2. Use exact rational bounds. A feasible distribution over risks gives a lower bound by averaging each plan's regret. A feasible private plan distribution gives an upper bound by bounding its regret against every rival throughout the interval. Retain both witnesses and the survival cuts used to check inequalities. A grid score alone is insufficient.
3. Prefer equality. Otherwise report a bracket, with a target width of at most one millionth of a cost unit. Report unresolved rows. Require a separate checker using hidden-world prices and all canonical plans before calling a row certified.
4. Report the broad and designed cases separately. Count strict improvements only where every fixed plan has a regret witness above the certified upper bound. Record ties at zero and leave anything else unclassified unless proved. Include the support size of the returned distributions. No assertion of necessary support size, practical savings, superiority to another solver or prevalence in the wild.
5. Keep the observable-draw alternative explicit. An opponent able to see the realized plan may choose a different risk for each observation. The best value then equals the deterministic minimum by averaging each plan's own maximum.

The scope here is this finite suite. There is no promise to close every possible game's bounds in finite time.
