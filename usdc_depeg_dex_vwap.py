#!/usr/bin/env python3
"""Reproduce the data/stress_events.csv row usdc_depeg_dex_vwap (SVB, March 2023: 10.4 percent) from minute DEX trades.

The row is the trough of USDC's decentralized-exchange volume-weighted average price (VWAP) over a SLIDING 60-minute
window during the SVB weekend, stated as a depeg from $1.00. Its input is the A5 replication package's minute series,
research_content/papers/A5_svb_causal/replication/data/usdc_minute_vwap.csv (one row per traded minute: minute,
volume_usd, vwap_usd, trade_count), the program's committed copy of the DEX trade data. A window's VWAP is
sum(vwap_usd * volume_usd) / sum(volume_usd) over its minutes, and only windows holding 60 traded minutes count.

Baseline, measured 2026-11-28 on that file (5,757 traded minutes, unchanged since 2026-06-08):

  sliding 60-minute VWAP trough   $0.896473, window from 2023-03-11 07:25 UTC   10.35 percent (the row's 10.4)
  clock-hour VWAP trough          $0.902599, hour of 2023-03-11 07:00 UTC        9.74 percent
  lowest single minute            $0.8900 at 2023-03-11 08:10 UTC               11.00 percent

The window's alignment, not its length or the venue, separates the row's 10.4 from the 9.7 percent a clock-hour panel
gives (A5's hourly panel bottoms at $0.9025). How the figure was first computed was not recorded: this reproduces its
value, and neither the clock-hour nor the single-minute basis does.

Usage: python3 usdc_depeg_dex_vwap.py [path to usdc_minute_vwap.csv]
Exit 0 when the sliding-hour trough rounds to the row's value, 1 when it does not, 2 when an input is missing.
Standard library only. Written 2026-11-28 to give the row a producer.
"""
import csv
import datetime as dt
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT = HERE.parent.parent / "A5_svb_causal" / "replication" / "data" / "usdc_minute_vwap.csv"
ROW_FILE = HERE / "data" / "stress_events.csv"
WINDOW = dt.timedelta(minutes=60)


def load(path):
    rows = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            t = dt.datetime.strptime(r["minute"][:16], "%Y-%m-%d %H:%M")
            rows.append((t, float(r["vwap_usd"]), float(r["volume_usd"])))
    rows.sort()
    return rows


def vwap(sel):
    vol = sum(v for _, _, v in sel)
    return sum(p * v for _, p, v in sel) / vol if vol else None


def clock_hour_trough(rows):
    hours = {}
    for t, p, v in rows:
        hours.setdefault(t.replace(minute=0), []).append((t, p, v))
    return min((vwap(b), k) for k, b in hours.items() if vwap(b) is not None)


def sliding_hour_trough(rows):
    best, j = None, 0
    for i, (t0, _, _) in enumerate(rows):
        while j < len(rows) and rows[j][0] < t0 + WINDOW:
            j += 1
        sel = rows[i:j]
        if len(sel) < 60:
            continue
        w = vwap(sel)
        if w is not None and (best is None or w < best[0]):
            best = (w, t0)
    return best


def row_value():
    with open(ROW_FILE, newline="") as f:
        for r in csv.DictReader(f):
            if r["event"] == "SVB_2023-03" and r["metric"] == "usdc_depeg_dex_vwap":
                return float(r["value"])
    return None


def main(argv):
    path = Path(argv[1]) if len(argv) > 1 else DEFAULT
    for need in (path, ROW_FILE):
        if not need.is_file():
            print("MISSING: %s (pass the A5 package's data/usdc_minute_vwap.csv as the argument)" % need)
            return 2
    rows = load(path)
    slide, hour = sliding_hour_trough(rows), clock_hour_trough(rows)
    low = min((p, t) for t, p, _ in rows)
    print("input %s: %d traded minutes" % (path, len(rows)))
    print("sliding 60-minute VWAP trough  $%.6f, window from %s UTC: %.2f percent" % (slide[0], slide[1], (1 - slide[0]) * 100))
    print("clock-hour VWAP trough         $%.6f, hour of %s UTC: %.2f percent" % (hour[0], hour[1], (1 - hour[0]) * 100))
    print("lowest single minute           $%.4f at %s UTC: %.2f percent" % (low[0], low[1], (1 - low[0]) * 100))
    want, got = row_value(), round((1 - slide[0]) * 100, 1)
    if want is None or got != want:
        print("MISMATCH: data/stress_events.csv reads %s; the sliding-hour trough rounds to %s" % (want, got))
        return 1
    print("MATCH: data/stress_events.csv usdc_depeg_dex_vwap %s is the sliding-hour trough, rounded" % want)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
