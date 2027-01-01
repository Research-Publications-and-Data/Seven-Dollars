#!/usr/bin/env python3
"""A3 Seven Dollars: what the Peg Stability Module paid out, which is the way a holder of DAI leaves.

WHY. The redemption score of DAI and USDS (0.50) rests on MakerDAO's module that swaps DAI and USDC at par. A lender who
sells DAI needs the module to pay USDC out. In the days of the bank run in March 2023 the net flow went the other way, so
the inflow says nothing about the exit. This program reads the payments out on their own.

DATA. data/psm_events_2023.csv has every swap of the module (PSM-USDC-A, contract 0x89B78CfA322F6C5dE0aBcEecab66Aee45393cC5A
on Ethereum) from February 1 to April 29, 2023: "out" is its event BuyGem, USDC paid for DAI, and "in" is SellGem. fee_dai is
the fee that the event names. data/psm_stock_2023.csv has the USDC that the module held at the last swap of each day (the
balance of its contract 0x0A59649758aa4d66E25f08Dd01271e891fe52199) and its fee on payments out. The first line of that file
is the stock before the first swap. Both files were read from archive nodes on December 30, 2026.

Checked:
  1. every swap stands once, in the order of the chain, inside the 88 days, with a finite amount that is not negative (one
     swap out and one swap in moved nothing)
  2. the stock before the first swap plus the swaps is the stock that the chain shows, on each of the 88 days
  3. no payment out carried a fee
  4. the sums, and the largest day, clock hour, 60 minutes from any start, and single payment, as Section 7.3 states them
  5. March 10 to 12, 2023: what went out and what came in
  6. the lowest stock after any swap
  7. the stock before SVB's announcement (March 8, 2023, 21:00 UTC) and the highest one, against data/stress_events.csv

Not in it: later modules, and swaps of other stablecoins. USDS did not exist in 2023. It converts one to one into DAI.

Run: python3 psm_exits.py                    (standard library only)
     python3 psm_exits.py --rpc URL [day]    (reads the stock and the fee of a recorded day again, default 2023-03-13)
Exit code 0 and "exit through the module check PASSED" on success.
"""
import bisect
import csv
import datetime as dt
import json
import math
import os
import sys
import urllib.request
from collections import defaultdict

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
MODULE = "0x89B78CfA322F6C5dE0aBcEecab66Aee45393cC5A"
HOLDS = "0x0A59649758aa4d66E25f08Dd01271e891fe52199"
USDC = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"
FIRST, LAST, STAMP = "2023-02-01", "2023-04-29", "%Y-%m-%d %H:%M:%S"
SVB_DAYS = ("2023-03-10", "2023-03-11", "2023-03-12")
# What Section 7.3 states, in millions of USDC.
STATED = {"paid out": 4621.1, "taken in": 4432.8, "largest day": ("2023-03-13", 338.9), "largest clock hour": ("2023-02-18 03", 244.0),
          "largest 60 minutes": ("2023-02-18 02:44", 285.8), "largest payment": ("2023-03-15 15:13", 123.0),
          "SVB days out": 240.3, "SVB days in": 2464.1, "SVB days, largest clock hour": ("2023-03-11 02", 61.8),
          "lowest stock": ("2023-02-18 03:33", 1770.4), "highest stock": ("2023-03-13 01:19", 4210.1),
          "stock before SVB's announcement": 1981.7}
ANNOUNCED = "2023-03-08 21:00:00"


def number(text):
    """A finite number. Python reads "nan" as a number that passes every comparison, so it is refused here."""
    x = float(text)
    if not math.isfinite(x):
        raise SystemExit(f"exit through the module check FAILED: {text!r} stands where a number belongs")
    return x


def load(name):
    with open(os.path.join(DATA, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_again(url, day, row):
    pad = HOLDS[2:].lower().rjust(64, "0")
    got = []
    for to, data in ((USDC, "0x70a08231" + pad), (MODULE, "0xfae036d5")):      # balanceOf(the module's contract), tout()
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "eth_call", "params": [{"to": to, "data": data}, hex(int(row["block"]))]}).encode()
        req = urllib.request.Request(url, body, {"Content-Type": "application/json", "User-Agent": "psm-exits/1.0"})
        got.append(int(json.load(urllib.request.urlopen(req, timeout=60))["result"], 16))
    ok = abs(got[0] / 1e6 - float(row["usdc_held"])) < 0.01 and got[1] / 1e18 == float(row["fee_out"])
    print(f"{day} block {row['block']}: {got[0] / 1e6:.2f} USDC, fee on payments out {got[1] / 1e18}; file {row['usdc_held']}, {row['fee_out']}; {'same' if ok else 'DIFFERENT'}")
    sys.exit(0 if ok else 1)


def main(argv):
    stock = {r["day_utc"]: r for r in load("psm_stock_2023.csv")}
    if argv[1:2] == ["--rpc"]:
        day = argv[3] if len(argv) > 3 else "2023-03-13"
        if day not in stock:
            print(f"{day} is not one of the recorded days")
            sys.exit(2)
        read_again(argv[2], day, stock[day])
    bad, swaps = [], load("psm_events_2023.csv")
    place = [(int(r["block"]), int(r["log_index"])) for r in swaps]
    if any(a >= b for a, b in zip(place, place[1:])):
        bad.append("a swap stands twice, or the swaps are not in the order of the chain")
    when = [dt.datetime.strptime(r["time_utc"], STAMP) for r in swaps]
    amount = [number(r["usdc"]) for r in swaps]
    if when != sorted(when) or not (FIRST <= swaps[0]["time_utc"][:10] and swaps[-1]["time_utc"][:10] <= LAST):
        bad.append(f"the swaps run from {swaps[0]['time_utc']} to {swaps[-1]['time_utc']}, or not in the order of time")
    if min(amount) < 0 or {r["direction"] for r in swaps} != {"in", "out"}:
        bad.append("an amount is negative, or a direction is neither in nor out")
    if any(number(r["fee_dai"]) for r in swaps if r["direction"] == "out") or any(number(r["fee_out"]) for r in stock.values()):
        bad.append("a payment out carried a fee")

    # the stock: before the first swap, then with each swap
    held = level = number(stock["before"]["usdc_held"])
    end_of_day, lowest, highest, quiet = {}, (level, "before"), (level, "before"), level
    day, hour, sums = defaultdict(float), defaultdict(float), {"in": 0.0, "out": 0.0}
    svb = {"in": 0.0, "out": 0.0}
    for r, x in zip(swaps, amount):
        sign = 1 if r["direction"] == "in" else -1
        level += sign * x
        lowest, highest = min(lowest, (level, r["time_utc"][:16])), max(highest, (level, r["time_utc"][:16]))
        if r["time_utc"] < ANNOUNCED:
            quiet = level
        end_of_day[r["time_utc"][:10]] = level
        sums[r["direction"]] += x
        if r["time_utc"][:10] in SVB_DAYS:
            svb[r["direction"]] += x
        if sign < 0:
            day[r["time_utc"][:10]] += x
            hour[r["time_utc"][:13]] += x
    days = [str(dt.date.fromisoformat(FIRST) + dt.timedelta(days=i)) for i in range((dt.date.fromisoformat(LAST) - dt.date.fromisoformat(FIRST)).days + 1)]
    off = [d for d in days if d not in stock or d not in end_of_day or abs(end_of_day[d] - number(stock[d]["usdc_held"])) > 0.01]
    if off or set(stock) - {"before"} != set(days):
        bad.append(f"the stock does not follow from the swaps on {len(off)} of {len(days)} days, first {off[:1]}")

    # payments out: 60 minutes from any start, and the largest single one
    out = [(t, x, r["time_utc"][:16]) for t, x, r in zip(when, amount, swaps) if r["direction"] == "out"]
    times, running = [t for t, _, _ in out], [0.0]
    for _, x, _ in out:
        running.append(running[-1] + x)
    sliding = max((running[bisect.bisect_left(times, t + dt.timedelta(hours=1))] - running[i], label) for i, (t, _, label) in enumerate(out))
    single = max((x, label) for _, x, label in out)
    top = {"largest day": max((v, k) for k, v in day.items()), "largest clock hour": max((v, k) for k, v in hour.items()), "largest 60 minutes": sliding,
           "largest payment": single, "SVB days, largest clock hour": max((v, k) for k, v in hour.items() if k[:10] in SVB_DAYS), "lowest stock": lowest,
           "highest stock": highest}
    got = {"paid out": sums["out"], "taken in": sums["in"], "SVB days out": svb["out"], "SVB days in": svb["in"], "stock before SVB's announcement": quiet}
    table = {r["metric"]: r["value"] for r in load("stress_events.csv") if r["event"] == "SVB_2023-03"}
    for name, x in (("psm_usdc_pre_event", quiet), ("psm_usdc_in_crisis", highest[0])):
        if table[name] != f"{x / 1e9:.2f}":
            bad.append(f"stress_events.csv: {name} is {table[name]} billion, the swaps give {x / 1e9:.2f}")
    for name, stated in STATED.items():
        ours = round(got[name] / 1e6, 1) if name in got else (top[name][1], round(top[name][0] / 1e6, 1))
        if ours != stated:
            bad.append(f"{name}: the file gives {ours}, stated {stated}")

    print(f"A3 exit through the Peg Stability Module: {len(swaps)} swaps on {len(days)} days, {len(out)} of them payments out, none with a fee")
    print(f"  {FIRST} to {LAST}: paid out {sums['out'] / 1e6:.1f} million USDC, taken in {sums['in'] / 1e6:.1f}")
    print(f"  March 10 to 12, 2023: paid out {svb['out'] / 1e6:.1f}, taken in {svb['in'] / 1e6:.1f}")
    for name, (x, label) in top.items():
        print(f"  {name}: {x / 1e6:.1f} million ({label} UTC)")
    print(f"  stock before SVB's announcement (March 8, 2023, 21:00 UTC): {quiet / 1e6:.1f} million")
    print(f"  the stock before the first swap ({held / 1e6:.1f} million) plus the swaps gives the stock on the chain on {len(days) - len(off)} of {len(days)} days")
    if bad:
        print("\nexit through the module check FAILED:", *bad, sep="\n  - ")
        sys.exit(1)
    print("\nexit through the module check PASSED")


if __name__ == "__main__":
    main(sys.argv)
