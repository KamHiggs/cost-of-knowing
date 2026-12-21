# One pass, one backup

Think of a conditional shipment. If every requirement is true, missing it costs H. A reliable resolution protects against that loss. When even one requirement is false, the shipment is unnecessary. Any money already spent is gone. The courier is an analogy. The numbers are illustrative, with no operational calibration.

## What the planner knows

* Each test reveals one fact perfectly. Fact i is true with known probability tᵢ. All facts and the primary outcome are independent. Each test costs cᵢ and takes one tick.
* Pay R for one instantaneous primary booking. It works with known probability p. It covers the loss if successful even if the planner never checks.
* Pay d and one tick to probe the booking. Only a confirmed failure makes the backup available. It starts available with certainty. Each later test independently destroys an available backup with probability e. This single risk is fixed but unknown within the supplied interval. There is no other decay.
* A backup attempt is instantaneous and terminal. Availability is hidden until that attempt. Pay B only if it survives, in which case coverage is certain. An unsuccessful attempt cannot be retried.
* Loss and charges add. The objective averages over all hidden outcomes. No waiting, rereading, randomization, learning the risk, observation of expiry in advance, or side benefit from collecting information. A separate illustration changes only the rule about randomization.

The reference gets to know **e**, never the answers, the primary result or the timing of a loss. Both planners face the same feasible actions. For each plan subtract the reference cost at the same risk, then maximize this difference over all allowed risks. Pick the plan with smallest maximum. This criterion is called minimax regret.

## Why one path is enough

On the first false observation the loss is impossible. On observed primary success it is covered. Further spending helps neither branch. Thus every useful observation has a single continuing result, true or failed. With no intermediate signal from an unobserved booking, delaying it until the probe or terminal use can save its price on early exits. A plan that probes but never attempts rescue can omit the probe and subsequent tests. A plan ending with no coverage and no prior booking can stop immediately. These replacements are weak improvements for every e and leave the optimum attainable. Tied histories may be omitted.

A canonical plan is one of the following.

| Path | Meaning |
|---|---|
| `["stop"]` | Spend nothing. Incur H if needed. |
| `[1,"book"]` | Test fact 1, then buy primary cover if still needed. |
| `[1,"?",0,"rescue"]` | Test 1, book and check, test 0 only after failure, then try the backup if still needed. |

The last two patterns allow any ordered subset of distinct tests, including none. Insert the probe anywhere in the verified pattern. Each question and probe consumes one of h ticks. Fact indices start at 0. The two-fact, three-tick game has 1 stop + 5 unverified + 11 verified plans. Four facts with four ticks give 1 + 65 + 141 = 207.

## Run your own small game

Copy [the example](../data/example.json) and run `python3 -BS solver.py your-copy.json`. The command reads one local UTF-8 JSON file, up to 16 KiB, with no extra fields or duplicate keys. Values other than h are nonnegative integers or fractions **written as strings**, at most 32 characters, without exponent notation or leading zeros.

| Field | Input |
|---|---|
| game.t, game.c | Equal-length arrays of 1–10 probabilities and test costs |
| game.p | Primary success probability |
| game.R, game.d | Booking price and probe price |
| game.B, game.H | Backup price and missed loss |
| game.h | Integer from 0 to number of facts plus one |
| lo, hi | Inclusive lower and upper bounds on **expiry** e between 0 and 1 |

The output uses **survival** s = 1 − e. The example has worst survival 1/4, i.e. 75% expiry. Another maximum occurs at 25% expiry. Only one witness and one winning plan are returned. A tie does not imply uniqueness. A value like `a + root(b, d)` means a plus the nonnegative dth root of b. The count of retained curves excludes some redundant plans. Pair calls count evaluations after endpoint checks.

The calculator accepts boundary probabilities and nonnegative costs. The sharp bounds additionally require strict probabilities, 0 < R < B < H and the stated action set. Fifteen of the 192 broad cases have R > B. They remain in the solver comparison and fall outside the stated price assumptions of the sharpness theorem. For those bounds only, run `python3 -BS bounds.py 3 3 3/5`. It gives a normalized upper limit of 1/60 on the **full** interval. This command has no individual game prices.

Use small trusted files. Inputs are assumptions. The program cannot validate an estimate against a job, authenticate a sender, certify freshness or perform an action.
