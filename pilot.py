"""Build the fixed prompts or rescore recorded final selections. No model access."""
from fractions import Fraction as F
from pathlib import Path
import json
import sys

from plans import Curve
from solver import score

ROOT = Path(__file__).resolve().parent / "data"
MENUS = json.loads((ROOT / "menus.json").read_text())
ARMS = ("alone", "method", "table")
INTRO = """Synthetic decision exercise. Use only this message. No tools or external actions.
For each independent case, commit to ONE plan before knowing the fixed survival s.
The closed interval includes every real s between its ends. Costs are expectations in arbitrary units.
For a plan at s its regret is its cost minus the cheapest plan's cost at the SAME s.
Choose the plan with the smallest maximum regret anywhere on the interval.
For each id return [chosen letter, chosen plan's maximum regret as a decimal number].
Give 3 decimal places. Return one JSON object keyed by the four exact ids, nothing else.
"""
METHOD = """Method: For each plan, subtract each rival in turn. Maximize each difference
on the closed interval using both endpoints and any interior stationary points.
Take the largest of those gaps for that plan. Select the smallest such maximum.
"""


def solve_menu(m):
    rows = [Curve((letter,), F(a), F(w), j)
            for letter, (a, w, j) in m["plans"].items()]
    scores, _ = score(rows, F(m["lo"]), F(m["hi"]))
    return {key[0]: peak.gap for key, peak in scores.items()}


def approx(value):
    return float(value.interval()[0])


def prompt(arm, batch):
    if arm not in ARMS or batch not in range(3):
        raise ValueError("Unknown condition or batch")
    lines = [INTRO]
    if arm == "method":
        lines.append(METHOD)
    if arm == "table":
        lines.append("Software supplies each plan's maximum regret below, rounded to six decimals.")
    for m in MENUS[4*batch:4*batch+4]:
        lines.append(f"{m['id']}  s in [{m['lo']}, {m['hi']}]")
        costs = solve_menu(m) if arm == "table" else {}
        for letter, (a, w, j) in m["plans"].items():
            expr = f"{a} - {w} * s^{j}" if j else a
            hint = f"   max regret {approx(costs[letter]):.6f}" if costs else ""
            lines.append(f"{letter}: cost {expr}{hint}")
    return "\n".join(lines)


def replay(answers):
    results = {}
    for model, samples in answers.items():
        results[model] = {}
        for arm in ARMS:
            total = exact = invalid = 0
            for m in MENUS:
                costs = solve_menu(m)
                winner = min(costs, key=costs.get)
                answer = samples[arm].get(m["id"])
                if (not isinstance(answer, list) or len(answer) != 2
                        or not isinstance(answer[0], str) or answer[0] not in costs
                        or type(answer[1]) not in (float, int)):
                    invalid += 1
                    continue
                correct = answer[0] == winner
                total += int(correct)
                exact += int(correct and abs(answer[1] - approx(costs[winner])) <= .01)
            results[model][arm] = dict(choices=total, joint=exact, invalid=invalid)
    return results


if __name__ == "__main__":
    if len(sys.argv) == 3:
        print(prompt(sys.argv[1], int(sys.argv[2])))
    else:
        print(json.dumps(replay(json.loads((ROOT / "answers.json").read_text())), indent=2))
