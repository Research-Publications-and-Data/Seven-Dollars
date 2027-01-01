#!/usr/bin/env python3
"""A3 Seven Dollars: the binding categories of Table 2, tried on products outside the table.

THE CLAIM. Table 2 and Section 4.7 name for each product type the MVEP categories that bind: those in which the evidence
depends on the type, so that an institution starts there. The author named them from the facts of Sections 2 and 4. This
program asks whether the named categories are also the ones that a product fails.

THE TEST. The mapping stands as version 1 of the paper printed it in April 2026. data/mvep_verdicts_companion.csv holds the
grades of all ten categories for fourteen products, from the companion paper's package (Zukowski 2026a,
https://github.com/CryptoZach/mvep-replication, release of December 30, 2026, grading/grades.tsv). A program computes them
there from the answers to fixed questions. A cell says "Not graded" when a document that its questions need is closed to
programs. Such a cell is no verdict and stays out of the count.
The companion paper graded USYC, USD1, SoFiUSD and RLUSD for the first time in June 2026, after the mapping. BUIDL, BENJI,
OUSG and USDY had grades for all ten categories in its version of April 10, 2026, ten days before version 1 of this paper,
and the other six had some, Categories 1 and 6 among them. Those grades were set by judgment. The column
in_print_on_april_10_2026 says which product had any.

  Inside Table 2:  USDC, USDT, USDG, DAI, OUSG
  Outside:         the payment stablecoins PYUSD, RLUSD, USD1 and SoFiUSD, read by the set of that type (1, 4, 5), and the
                   funds BUIDL, BENJI and USYC, read by the row of OUSG (2, 5, 10)
  Left out:        USDY (a secured note) and JPMD (a deposit token), because Table 2 has no row for their type

Checked: the counts that Section 4.7 states. Outside the table the named categories fail more often than the others, inside
it less often, and an exact test finds no difference in either (p above 0.05). Categories 1 and 8 fail for all fourteen
products. Both papers have the same author, so this is no test by an independent reviewer.

Run: python3 binding_categories.py   (standard library only)
Exit code 0 and "binding categories check PASSED" on success.
"""
import csv
import os
import sys
from math import comb

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "mvep_verdicts_companion.csv")
TABLE_2 = {"USDC": (1, 4, 5), "USDT": (1, 4, 5, 9), "USDG": (1, 4, 5, 10), "DAI": (2, 8, 10), "OUSG": (2, 5, 10)}
BY_TYPE = {"payment stablecoin": (1, 4, 5), "fund interest": TABLE_2["OUSG"]}
VERDICTS = {"Pass", "Partial", "Ambiguous", "Not disclosed", "Fail"}
NO_GRADE = "Not graded"
CATEGORIES = range(1, 11)
# What Section 4.7 states: (fails among the named, named), (fails among the others, others)
STATED = {"inside": ((6, 17), (15, 33)), "outside": ((9, 18), (16, 42)), "graded only since, outside": ((5, 9), (10, 24))}
BELOW_PASS_OUTSIDE = ((17, 18), (41, 42))   # NOTES.md: every verdict below Pass counted, on the seven outside
FAILS_OUTSIDE = {"PYUSD": (1, 5, 8), "RLUSD": (1, 2, 6, 7, 8), "USD1": (1, 2, 5, 8), "SoFiUSD": (1, 5, 6, 8),
                 "BUIDL": (1, 5, 6, 8, 10), "BENJI": (1, 8), "USYC": (1, 8)}
NOT_GRADED = {"PYUSD": (7,), "RLUSD": (5,), "BENJI": (3, 7), "USYC": (2, 3, 4, 5, 6, 7)}   # ten of the 70 cells outside the table
# the fails outside the table other than Categories 1 and 8: in a named category, and in one that is not named
UNCOMMON_NAMED = {("PYUSD", 5), ("USD1", 5), ("SoFiUSD", 5), ("BUIDL", 5), ("BUIDL", 10)}
UNCOMMON_OTHER = {("RLUSD", 2), ("USD1", 2), ("RLUSD", 6), ("SoFiUSD", 6), ("BUIDL", 6), ("RLUSD", 7)}


def exact_test(a, n, b, m):
    """Fisher's exact test, two-sided: a of n against b of m."""
    of = comb(n + m, a + b)
    chance = [comb(n, x) * comb(m, a + b - x) / of for x in range(max(0, a + b - m), min(n, a + b) + 1)]
    seen = comb(n, a) * comb(m, b) / of
    return sum(p for p in chance if p <= seen * (1 + 1e-9))


def main():
    bad = []
    with open(DATA, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    verdict = {r["product"]: {c: r[f"c{c}"] for c in CATEGORIES} for r in rows}
    if len(rows) != 14 or len(verdict) != 14 or any(v not in VERDICTS | {NO_GRADE} for x in verdict.values() for v in x.values()):
        bad.append(f"{len(rows)} rows for {len(verdict)} products, or a verdict that the companion paper does not use")
    if {r["product"] for r in rows if r["in_table_2"] == "yes"} != set(TABLE_2):
        bad.append("the products marked as standing in Table 2 are not the five of the table")
    fails = {p: tuple(c for c in CATEGORIES if v[c] == "Fail") for p, v in verdict.items()}
    without = {p: tuple(c for c in CATEGORIES if v[c] == NO_GRADE) for p, v in verdict.items()}
    named = {"inside": dict(TABLE_2),
             "outside": {r["product"]: BY_TYPE[r["type"]] for r in rows if r["in_table_2"] == "no" and r["type"] in BY_TYPE}}
    since = {r["product"] for r in rows if r["in_print_on_april_10_2026"] == "none"}
    named["graded only since, outside"] = {p: s for p, s in named["outside"].items() if p in since}

    print("A3 binding categories of Table 2 against the companion paper's computed grades on all ten categories")
    for where, sets in named.items():
        in_named = [c in fails[p] for p, s in sets.items() for c in s if c not in without[p]]
        in_others = [c in fails[p] for p, s in sets.items() for c in CATEGORIES if c not in s and c not in without[p]]
        got = ((sum(in_named), len(in_named)), (sum(in_others), len(in_others)))
        p_value = exact_test(*got[0], *got[1])
        print(f"  {where} the table: {got[0][0]} of {got[0][1]} named verdicts are a fail ({100 * got[0][0] / got[0][1]:.0f} percent), "
              f"and {got[1][0]} of the {got[1][1]} others ({100 * got[1][0] / got[1][1]:.0f} percent), exact test p = {p_value:.2f}")
        for p, s in sets.items():
            print(f"    {p:8} named {', '.join(map(str, s)):12} fails {', '.join(map(str, fails[p]))}"
                  + (f", no grade in {', '.join(map(str, without[p]))}" if without[p] else ""))
        if got != STATED[where]:
            bad.append(f"{where} the table: {got}, the paper has {STATED[where]}")
        if p_value <= 0.05:
            bad.append(f"{where} the table: an exact test finds a difference (p = {p_value:.3f}), the paper says that so few verdicts establish none")
    for p, want in FAILS_OUTSIDE.items():
        if fails.get(p) != want:
            bad.append(f"{p} fails {fails.get(p)}, the paper has {want}")
    below = tuple((sum(verdict[p][c] != "Pass" for p, c in cells), len(cells)) for cells in (
        [(p, c) for p, s in named["outside"].items() for c in CATEGORIES if (c in s) is is_named and c not in without[p]] for is_named in (True, False)))
    print(f"  outside the table, every verdict below Pass: {below[0][0]} of {below[0][1]} named, {below[1][0]} of {below[1][1]} others")
    if below != BELOW_PASS_OUTSIDE:
        bad.append(f"verdicts below Pass outside the table: {below}, NOTES.md has {BELOW_PASS_OUTSIDE}")
    gaps = {p: c for p, c in without.items() if c and p in named["outside"]}
    if gaps != NOT_GRADED or any(without[p] for p in TABLE_2):
        bad.append(f"cells without a grade outside the table: {gaps}, the paper has {NOT_GRADED}, and none for the five of the table")
    everywhere = [c for c in CATEGORIES if all(c in f for f in fails.values())]
    print(f"  categories that fail for all {len(fails)} products: {everywhere}")
    if everywhere != [1, 8]:
        bad.append(f"categories {everywhere} fail for all products, the paper has [1, 8]")
    uncommon = {(p, c) for p in named["outside"] for c in fails[p] if c not in everywhere}
    in_named = {(p, c) for p, c in uncommon if c in named["outside"][p]}
    print(f"  the other fails outside the table: {len(uncommon)}, in named categories {', '.join(f'{p} {c}' for p, c in sorted(in_named))}, "
          f"in others {', '.join(f'{p} {c}' for p, c in sorted(uncommon - in_named))}")
    if in_named != UNCOMMON_NAMED or uncommon - in_named != UNCOMMON_OTHER:
        bad.append(f"the other fails outside the table: named {sorted(in_named)}, not named {sorted(uncommon - in_named)}, "
                   f"the paper has {sorted(UNCOMMON_NAMED)} and {sorted(UNCOMMON_OTHER)}")
    if bad:
        print("\nbinding categories check FAILED:", *bad, sep="\n  - ")
        sys.exit(1)
    print("\nbinding categories check PASSED")


if __name__ == "__main__":
    main()
