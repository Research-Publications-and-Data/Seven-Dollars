#!/usr/bin/env python3
"""A3 Seven Dollars: the share of USDe that is staked, from Ethereum state.

data/usde_staked_share.csv holds, for the last block of each sampled day (UTC): USDe's total supply, the USDe that the
sUSDe contract holds, and sUSDe's total supply. Sampled: every Sunday from February 18, 2024 (the week of the public
launch) to March 29, 2026, every quarter-end, and every day around the lowest and highest readings and in February to
April 2025. Read on December 24, 2026 from an archive node with eth_call.

  staked share            = USDe held by the sUSDe contract / USDe supply   (what the paper states)
  susde_tokens_over_usde  = sUSDe supply / USDe supply                      (what versions 1 to 7 stated as the share)

One sUSDe is worth more than one USDe (1.2256 USDe on March 31, 2026), so the second ratio understates the share.

Run: python3 usde_staked_share.py                    (standard library only; checks the stated values)
     python3 usde_staked_share.py --rpc URL [day]    (reads one day again from an archive node, default 2026-03-31)
Exit code 0 and "staked share check PASSED" on success.
"""
import csv
import json
import os
import sys
import urllib.request

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "usde_staked_share.csv")
USDE = "0x4c9EDD5852cd905f086C759E8383e09bff1E68B3"
SUSDE = "0x9D39A5DE30e57443BfF2A8307A4256c8797A3497"
QUARTERS = {"2024-03-31": 30.7, "2024-06-30": 46.5, "2024-09-30": 45.6, "2024-12-31": 73.0, "2025-03-31": 42.9,
            "2025-06-30": 59.5, "2025-09-30": 40.9, "2025-12-31": 55.1, "2026-03-31": 60.2}
LOWEST, HIGHEST = ("2024-05-01", 14.0), ("2024-12-08", 77.7)


def load():
    with open(DATA, newline="", encoding="utf-8") as f:
        return {r["day_utc"]: r for r in csv.DictReader(f)}


def read_again(url, day, row):
    pad = SUSDE[2:].lower().rjust(64, "0")
    calls = [(USDE, "0x18160ddd"), (USDE, "0x70a08231" + pad), (SUSDE, "0x18160ddd")]
    got = []
    for to, data in calls:
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "eth_call",
                           "params": [{"to": to, "data": data}, hex(int(row["block"]))]}).encode()
        req = urllib.request.Request(url, body, {"Content-Type": "application/json", "User-Agent": "usde-staked-share/1.0"})
        got.append(int(json.load(urllib.request.urlopen(req, timeout=60))["result"], 16) / 1e18)
    want = [float(row[k]) for k in ("usde_supply", "usde_in_susde_contract", "susde_supply")]
    ok = all(abs(a - b) < 1 for a, b in zip(got, want))
    print(f"{day} block {row['block']}: read {got[0]:.2f} {got[1]:.2f} {got[2]:.2f}; file {want}; {'same' if ok else 'DIFFERENT'}")
    sys.exit(0 if ok else 1)


def main(argv):
    rows = load()
    if argv[1:2] == ["--rpc"]:
        day = argv[3] if len(argv) > 3 else "2026-03-31"
        read_again(argv[2], day, rows[day])
    share = {d: 100 * float(r["usde_in_susde_contract"]) / float(r["usde_supply"]) for d, r in rows.items()}
    old = {d: 100 * float(r["susde_supply"]) / float(r["usde_supply"]) for d, r in rows.items()}
    lo, hi, bad = min(share, key=share.get), max(share, key=share.get), []
    print(f"A3 staked share of USDe: {len(rows)} days")
    for d, want in QUARTERS.items():
        print(f"  {d}  share {share[d]:.1f} percent   tokens over tokens {old[d]:.1f}   USDe supply {float(rows[d]['usde_supply']) / 1e9:.2f} billion")
        if round(share[d], 1) != want:
            bad.append(f"{d}: {share[d]:.2f}, stated {want}")
    print(f"  lowest {share[lo]:.1f} on {lo}, highest {share[hi]:.1f} on {hi}")
    if (lo, round(share[lo], 1)) != LOWEST or (hi, round(share[hi], 1)) != HIGHEST:
        bad.append(f"range {lo} {share[lo]:.2f} to {hi} {share[hi]:.2f}, stated {LOWEST} and {HIGHEST}")
    if bad:
        print("\nstaked share check FAILED:", *bad, sep="\n  - ")
        sys.exit(1)
    print("\nstaked share check PASSED")


if __name__ == "__main__":
    main(sys.argv)
