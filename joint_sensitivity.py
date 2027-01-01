#!/usr/bin/env python3
"""A3 Seven Dollars: what holds when every weight and every class value moves at once.

WHY. eligibility_matrix.py tests twelve other readings, one cell at a time, and eight equal weights. The weights and the
class values are the author's conventions, so this program moves all of them together and asks which results are left.

WHAT MOVES.
  - Each of the eight weights by up to 0.05. The eight still sum to 1.
  - Each of the 23 class values by up to 0.05, inside 0 and 1. The classes of a metric stay in their order (two may meet),
    and all products of a class keep one value.
WHAT STAYS. The depeg scores (the price rule) and the path counts. The midpoint of 0.50 that stands in for OUSG's depeg stays
in the file, and check 8 moves it as well.
Every product is scored by the same rule. The size of 0.05 is one step between two weights, and the limit for ranking.

HOW. A gap such as USDT minus USDG is a sum over the metrics: weight times difference of the two class values. No weight can
go below 0.05, so the worst class values of a metric do not depend on the weights. They are found exactly over the values at
which a class can stand (a bound of its own or of a class that it meets). The worst weights then put 0.05 more on the four
metrics with the smallest differences and take 0.05 from the four with the largest. So every lowest and highest value below
is exact, and the program builds the rule that reaches it and scores the products with it again.

AT LEAST TWO OF THREE. Three pairs stand against the order of the operators on the CLII: USDT above USDG, USDT above OUSG
and DAI above OUSG. The larger of two numbers is never below a weighted mean of them. With weights of 5/11 and 6/11 the mean
of the first gap and the last is at least 0.0546 under every rule, so one of these two always stays 0.05 or more apart,
beside USDT above OUSG.

Checked:
  1. data/joint_sensitivity.csv has the lowest and the highest values that the rules give (regenerate with --write)
  2. each of them is reached by a rule inside the bounds
  3. all three pairs keep their direction, USDT above OUSG stays 0.05 or more apart, and so does one of the other two
  4. two is the most that can be promised: one rule leaves USDT and USDG, the only one of the three pairs in which both
     products have a peg, 0.023 apart
  5. the promise of two rests on the midpoint of OUSG. With a depeg score of 1 for it one rule leaves only one pair
  6. USDC and PYUSD stay in Tier A under every rule, and USDT does not
  7. USDC keeps the highest composite and OUSG the lowest under every rule
  8. all this holds as well when OUSG's midpoint moves by up to 0.05 with the rest (a gap over OUSG is least at 0.55)
  9. 2,000 rules drawn at random inside the bounds break none of this

Run: python3 joint_sensitivity.py          (standard library only)
     python3 joint_sensitivity.py --write  (regenerate the computed CSV file)
Exit code 0 and "joint sensitivity check PASSED" on success.
"""
import csv
import os
import random
import sys

from eligibility_matrix import ORDER, RANK_LIMIT, SCORES, WEIGHTS, tier_of

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "joint_sensitivity.csv")
MOVE = 0.05
STAY = ("maximum_observed_depeg", "liquidation_path_count")
AGAINST = (("USDT", "USDG"), ("USDT", "OUSG"), ("DAI", "OUSG"))        # Check 11 of eligibility_matrix.py
SHARE = 5 / 11
STATED = {"at least two of the three": 2, "USDT above USDG, lowest": 0.023, "USDC": (0.863, 0.956), "PYUSD": (0.773, 0.916),
          "USDT": (0.693, 0.892), "classes": 23}


def cells(ousg_depeg=0.50):
    """{metric: {product: score}}"""
    x = {m: {p: SCORES[p][m][0] for p in ORDER} for m in WEIGHTS}
    x["maximum_observed_depeg"]["OUSG"] = ousg_depeg
    return x


def worst_classes(parts, x):
    """The class values of one metric that make the sum of parts[product] times value least: (that sum, {old value: new value})"""
    classes = sorted(set(x.values()))
    low, high = [max(0.0, v - MOVE) for v in classes], [min(1.0, v + MOVE) for v in classes]
    spots = sorted(set(low + high))
    best = {s: (0.0, ()) for s in spots}                # the least sum of the classes so far, when the last stands at s or below
    for v, lo, hi in zip(classes, low, high):
        part = sum(parts.get(p, 0.0) for p in x if x[p] == v)
        here, least = {}, None
        for s in spots:
            if lo <= s <= hi and best[s] is not None:
                here[s] = (best[s][0] + part * s, best[s][1] + (s,))
            if s in here and (least is None or here[s][0] < least[0]):
                least = here[s]
            here[s] = least
        best = here
    value, stand = best[spots[-1]]
    return value, dict(zip(classes, stand))


def least(parts, x):
    """The least value of the sum of parts[product] times composite under every rule, and the rule that reaches it"""
    diff, moved = {}, {}
    for m in WEIGHTS:
        if m in STAY:
            diff[m], moved[m] = sum(a * x[m][p] for p, a in parts.items()), {v: v for v in x[m].values()}
        else:
            diff[m], moved[m] = worst_classes(parts, x[m])
    by_size = sorted(WEIGHTS, key=diff.get)
    weight = {m: WEIGHTS[m] + (MOVE if i < 4 else -MOVE) for i, m in enumerate(by_size)}
    return sum(weight[m] * diff[m] for m in WEIGHTS), (weight, moved)


def score(rule, x):
    weight, moved = rule
    return {p: sum(weight[m] * moved[m][x[m][p]] for m in WEIGHTS) for p in ORDER}


def inside(rule, x):
    weight, moved = rule
    ok = abs(sum(weight.values()) - 1) < 1e-9 and all(abs(weight[m] - w) < MOVE + 1e-9 for m, w in WEIGHTS.items())
    for m in WEIGHTS:
        new = [moved[m][v] for v in sorted(moved[m])]
        ok = ok and new == sorted(new) and all(0 <= b <= 1 and abs(a - b) < (0 if m in STAY else MOVE) + 1e-9 for a, b in moved[m].items())
    return ok


def at_random(rng, x):
    """A rule inside the bounds: weights by exchanges between two metrics, class values drawn and put in order"""
    weight = dict(WEIGHTS)
    for _ in range(24):
        a, b = rng.sample(list(WEIGHTS), 2)
        room = min(WEIGHTS[a] + MOVE - weight[a], weight[b] - WEIGHTS[b] + MOVE)
        step = room if rng.random() < 0.5 else rng.uniform(0, room)
        weight[a], weight[b] = weight[a] + step, weight[b] - step
    moved = {}
    for m in WEIGHTS:
        old, last = sorted(set(x[m].values())), 0.0
        moved[m] = {}
        for v in old:
            lo, hi = (v, v) if m in STAY else (max(0.0, v - MOVE, last), min(1.0, v + MOVE))
            last = moved[m][v] = rng.choice((lo, hi, rng.uniform(lo, hi)))
    return weight, moved


def two_gaps(x, share=SHARE):
    """The least mean of the two smaller gaps, share on the first. The larger of the two never goes below it."""
    (a, b), (c, d) = AGAINST[0], AGAINST[2]
    return least({a: share, b: -share, c: 1 - share, d: share - 1}, x)


def apart(s):
    """How many of the three pairs stand 0.05 or more apart"""
    return sum(s[a] - s[b] >= RANK_LIMIT for a, b in AGAINST)


def larger_gap(s):
    (a, b), (c, d) = AGAINST[0], AGAINST[2]
    return max(s[a] - s[b], s[c] - s[d])


def rows(x):
    printed = {p: sum(WEIGHTS[m] * x[m][p] for m in WEIGHTS) for p in ORDER}
    out = [{"what": "composite", "name": p, "printed": f"{printed[p]:.6f}", "lowest": f"{least({p: 1}, x)[0]:.6f}",
            "highest": f"{-least({p: -1}, x)[0]:.6f}"} for p in ORDER]
    for hi, lo in AGAINST + (("PYUSD", "USDG"),):
        out.append({"what": "gap", "name": f"{hi} above {lo}", "printed": f"{printed[hi] - printed[lo]:.6f}",
                    "lowest": f"{least({hi: 1, lo: -1}, x)[0]:.6f}", "highest": f"{-least({hi: -1, lo: 1}, x)[0]:.6f}"})
    out.append({"what": "larger of two gaps, never below", "name": "USDT above USDG, DAI above OUSG", "printed": "", "lowest": f"{two_gaps(x)[0]:.6f}", "highest": ""})
    return out


def main():
    x = cells()
    computed = rows(x)
    if "--write" in sys.argv[1:]:
        with open(FILE, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(computed[0]))
            w.writeheader()
            w.writerows(computed)
        print("wrote", FILE)
        return
    bad = []
    with open(FILE, newline="", encoding="utf-8") as f:
        stored = list(csv.DictReader(f))
    for a, b in zip(stored, computed):
        if a != b:
            bad.append(f"{b['name']}: the file has {a['lowest']} to {a['highest']}, the rules give {b['lowest']} to {b['highest']}")
    if len(stored) != len(computed):
        bad.append(f"joint_sensitivity.csv has {len(stored)} rows, expected {len(computed)}")

    # each bound is reached by a rule inside the limits
    for parts in [{p: s} for p in ORDER for s in (1, -1)] + [{a: s, b: -s} for a, b in AGAINST for s in (1, -1)]:
        value, rule = least(parts, x)
        got = score(rule, x)
        if not inside(rule, x) or abs(sum(s * got[p] for p, s in parts.items()) - value) > 1e-9:
            bad.append(f"no rule inside the bounds reaches {value:.6f} for {parts}")

    low = {pair: least({pair[0]: 1, pair[1]: -1}, x)[0] for pair in AGAINST}
    promised = (low["USDT", "OUSG"] >= RANK_LIMIT) + (two_gaps(x)[0] >= RANK_LIMIT)
    if min(low.values()) <= 0 or promised != STATED["at least two of the three"]:
        bad.append(f"the three pairs: lowest gaps {low}, and {promised} always stay {RANK_LIMIT} or more apart")
    narrow = score(least({"USDT": 1, "USDG": -1}, x)[1], x)
    if apart(narrow) != 2 or round(narrow["USDT"] - narrow["USDG"], 3) != STATED["USDT above USDG, lowest"]:
        bad.append(f"the rule that brings USDT and USDG together leaves {narrow['USDT'] - narrow['USDG']:.4f} between them and {apart(narrow)} pairs apart")
    order = []
    for mid in (0.50, 0.50 + MOVE):
        y = cells(ousg_depeg=mid)
        first = min(least({"USDC": 1, p: -1}, y)[0] for p in ORDER if p != "USDC")
        last = min(least({p: 1, "OUSG": -1}, y)[0] for p in ORDER if p != "OUSG")
        gaps = [least({a: 1, b: -1}, y)[0] for a, b in AGAINST]
        if min(first, last, *gaps) <= 0 or gaps[1] < RANK_LIMIT or two_gaps(y)[0] < RANK_LIMIT:
            bad.append(f"with a midpoint of {mid:.2f} for OUSG: USDC first by {first:.4f}, OUSG last by {last:.4f}, gaps {gaps}, larger of two {two_gaps(y)[0]:.4f}")
        order.append(f"  with a midpoint of {mid:.2f} for OUSG: USDC stays first by {first:.4f} or more, OUSG last by {last:.4f} or more, and the larger of the two smaller gaps is at least {two_gaps(y)[0]:.4f}")
    full = cells(ousg_depeg=1.0)
    alone = min((score(two_gaps(full, i / 200)[1], full) for i in range(201)), key=larger_gap)
    if apart(alone) != 1:
        bad.append(f"with a depeg score of 1 for OUSG {apart(alone)} pairs are left apart")
    span = {p: (least({p: 1}, x)[0], -least({p: -1}, x)[0]) for p in ORDER}
    for p in ("USDC", "PYUSD", "USDT"):
        if tuple(round(v, 3) for v in span[p]) != STATED[p]:
            bad.append(f"{p} runs from {span[p][0]:.4f} to {span[p][1]:.4f}, the paper has {STATED[p]}")
    always = [p for p in ORDER if tier_of(span[p][0]) == "A"]
    if always != ["USDC", "PYUSD"]:
        bad.append(f"always in Tier A: {always}")
    classes = sum(len(set(x[m].values())) for m in WEIGHTS if m not in STAY)
    if classes != STATED["classes"]:
        bad.append(f"{classes} class values in the six metrics")
    rng = random.Random(20261230)
    fewest, outside = 3, 0
    for _ in range(2000):
        rule = at_random(rng, x)
        s = score(rule, x)
        fewest = min(fewest, apart(s))
        outside += not inside(rule, x) or any(not span[p][0] - 1e-9 <= s[p] <= span[p][1] + 1e-9 for p in ORDER) or any(s[a] <= s[b] for a, b in AGAINST)
    if outside or fewest < 2:
        bad.append(f"of 2,000 random rules {outside} go beyond the bounds, and one leaves {fewest} pairs apart")

    print(f"A3 joint sensitivity: every weight and each of the {classes} class values moves by up to {MOVE}")
    for r in computed:
        print(f"  {r['what']:32} {r['name']:32} printed {r['printed'] or '-':>8}   lowest {r['lowest']}   highest {r['highest'] or '-'}")
    print(f"  of the three pairs against the CLII all keep their direction and at least {promised} stay {RANK_LIMIT} or more apart")
    print(f"  the rule that brings USDT and USDG closest: {narrow['USDT'] - narrow['USDG']:.4f}, and DAI stands {narrow['DAI'] - narrow['OUSG']:.4f} above OUSG")
    print("\n".join(order))
    print(f"  with a depeg score of 1 for OUSG one rule leaves {apart(alone)}: USDT above USDG {alone['USDT'] - alone['USDG']:.4f}, DAI above OUSG {alone['DAI'] - alone['OUSG']:.4f}")
    print(f"  always in Tier A: {', '.join(always)}; 2,000 random rules: none beyond the bounds, at least {fewest} pairs apart")
    if bad:
        print("\njoint sensitivity check FAILED:", *bad, sep="\n  - ")
        sys.exit(1)
    print("\njoint sensitivity check PASSED")


if __name__ == "__main__":
    main()
