#!/usr/bin/env python3
"""A3 Seven Dollars: checks the readings of data/depeg_readings.csv against the exchanges' own records.

THE RULE (Section 7.3 of the paper; its reasons and its history are in NOTES.md). For the seven products with a peg,
from the first of 30 days in a row with a market value of 100 million dollars or more (CoinGecko) to March 31, 2026:

  M  the lowest hourly price of CoinGecko's index, which averages over exchanges by volume. This reading scores.
     Each point is a look at the turn of the hour, not an average over the hour.
     An hour is a fault of the index, and the next lowest hour is taken, if a listed pair against US dollars traded in
     that hour or in one of the two beside it and none averaged at most one cent above the index price. An hour in
     which no listed dollar pair traded stands and is marked. data/index_faults.csv lists the hours left out.
  P  the lowest volume-weighted average of all listed pairs of the product together in one clock hour in which they
     traded 1 million dollars or more.
  H  the lowest volume-weighted average of one clock hour on one pair of one exchange.
  T  the lowest single trade on one pair of one exchange. No print is left out.
     H and T count only days on which the pair traded 1 million dollars or more. A price in USDT or USDC becomes
     dollars at the index price of that token, unless the token's own dollar pairs contradict that price.

Pairs: the 33 spot pairs of the seven products against USD, USDT or USDC that Binance, Bitfinex, Bitstamp, Coinbase and
Kraken listed on December 24, 2026 (NOTES.md names them). Their daily (Kraken: weekly) candles since listing were read,
and every day that could hold a lower price was then read minute by minute or trade by trade. Pairs that were delisted
before, other exchanges and decentralized exchanges were not read, so a deeper fall there would be missed.

data/exchange_minutes/ holds one-minute bars (UTC) of the days behind H and T and of the hours that confirm M, built from
public market data read on December 24, 2026: https://api.kraken.com/0/public/Trades, https://data-api.binance.vision/api/v3/klines
and https://www.bitstamp.net/api/v2/ohlc/. "average" is the volume-weighted price of the minute. Bitstamp gives candles
only, and there it is (high + low + close) / 3 and the number of trades is empty.

Checked here:
  1. every H and T row: lowest trade, lowest clock hour, time, and the volume of the day (USDC's T comes from one hour of
     Binance, which alone passed 1 million dollars)
  2. every M row with a file: a dollar pair averaged at most one cent above the index price in that hour or beside it.
     USDS and USDe have no file, because none of their listed pairs traded in those hours
  3. every fall is 100 x (1 - price)
  4. every P row from data/pooled_hours.csv (one line per pair and hour), and those lines against the extracts where the
     package has the minutes of the same pair
  5. data/index_faults.csv: no hour that scores is on it, and in the one that matters most (USDT, May 13, 2021) Kraken's
     dollar pair averaged above 0.9999 dollars
  6. what speaks against USDe's M: the 48 swaps of two dollar pools on Ethereum between 15:00 and 19:00 UTC on January
     20, 2025 (data/usde_dollar_pools_2025-01-20.csv; USDC and USDT at par). They averaged 0.997 in the hour that scores

Not checked here: the index prices themselves. They are CoinGecko's (hourly prices, coins/<id>/market_chart/range), and
this package names single values but does not redistribute the series.

Run: python3 depeg_readings.py   (standard library only). Exit code 0 and "depeg readings check PASSED" on success.
"""
import csv
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
PEGGED = ("USDC", "PYUSD", "USDT", "USDe", "USDS", "USDG", "DAI")
UNCONFIRMED = ("USDe", "USDS")
CENT, MIN_DAY = 0.01, 1e6


def load(name):
    with open(os.path.join(DATA, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def bars(name):
    return [(r["minute_utc"], float(r["low"]), float(r["average"]), float(r["volume"]))
            for r in load(os.path.join("exchange_minutes", name))]


def clock_hours(b):
    """{hour: volume-weighted average}"""
    h = {}
    for t, _, p, v in b:
        x = h.setdefault(t[:13] + ":00", [0.0, 0.0])
        x[0] += p * v
        x[1] += v
    return {k: x[0] / x[1] for k, x in h.items() if x[1] > 0}


def hours_beside(when):
    t = dt.datetime.strptime(when, "%Y-%m-%d %H:%M")
    return [(t + dt.timedelta(hours=k)).strftime("%Y-%m-%d %H:%M") for k in (-1, 0, 1)]


def main():
    bad = []
    rows = {(r["product"], r["reading"]): r for r in load("depeg_readings.csv")}
    pooled = load("pooled_hours.csv")
    print("A3 depeg readings, from the exchanges' own records")
    for p in PEGGED:
        m = rows[p, "M"]
        if m["file"]:
            h = clock_hours(bars(m["file"]))
            low, at = min((h[k], k) for k in hours_beside(m["when_utc"]) if k in h)
            word = f"dollar pair {low:.4f} in the hour from {at[-5:]}"
            if low > float(m["price_usd"]) + CENT:
                bad.append(f"{p} M: no witness, the dollar pair averaged {low:.6f} against {m['price_usd']}")
        else:
            word = "no listed pair traded in that hour"
            if p not in UNCONFIRMED:
                bad.append(f"{p} M: no file")
        print(f"  {p:5} M {float(m['fall_pct']):6.3f} percent, {m['when_utc']} ({word})")
        pool = [r for r in pooled if r["product"] == p]
        r = rows[p, "P"]
        if pool:
            dollars = [float(x["average"]) * float(x["quote_token_in_usd"] or 1) * float(x["volume"]) for x in pool]
            price = sum(dollars) / sum(float(x["volume"]) for x in pool)
            print(f"        P {float(r['fall_pct']):6.3f} percent, {r['when_utc']}, {len(pool)} listed pair{'' if len(pool) == 1 else 's'}, {sum(dollars) / 1e6:.1f} million dollars")
            if abs(price - float(r["price_usd"])) > 2e-6 or sum(dollars) < MIN_DAY or {x["hour_utc"] for x in pool} != {r["when_utc"]}:
                bad.append(f"{p} P: pooled_hours.csv gives {price:.6f} on {sum(dollars):.0f} dollars, the row {r['price_usd']}")
        elif r["price_usd"] or p != "USDS":
            bad.append(f"{p} P: no line in pooled_hours.csv")
        for k in "HT":
            r = rows[p, k]
            if not r["file"]:
                print(f"        {k} not read")
                if p != "USDS":
                    bad.append(f"{p} {k}: no file")
                continue
            b, rate = bars(r["file"]), float(r["quote_token_in_usd"] or 1)
            if k == "H":
                price, at = min((x, t) for t, x in clock_hours(b).items())
            else:
                price, at = min((x[1], x[0]) for x in b)
            volume = rate * sum(x[2] * x[3] for x in b)
            print(f"        {k} {float(r['fall_pct']):6.3f} percent, {at}, {r['venue']} {r['pair']}")
            if abs(price * rate - float(r["price_usd"])) > 2e-6 or at != r["when_utc"]:
                bad.append(f"{p} {k}: the file gives {price * rate:.6f} at {at}, the row {r['price_usd']} at {r['when_utc']}")
            if volume < MIN_DAY:
                bad.append(f"{p} {k}: only {volume:.0f} dollars in {r['file']}")
            if len({x[0][11:13] for x in b}) > 1 and abs(volume / float(r["day_volume_usd"]) - 1) > 0.001:
                bad.append(f"{p} {k}: volume {volume:.0f}, the row says {r['day_volume_usd']}")
    for r in rows.values():
        if r["price_usd"] and abs(100 * (1 - float(r["price_usd"])) - float(r["fall_pct"])) > (0.06 if r["reading"] == "earlier_versions" else 0.0006):
            bad.append(f"{r['product']} {r['reading']}: {r['price_usd']} does not give {r['fall_pct']} percent")
    faults = load("index_faults.csv")
    scored = {(r["product"], r["when_utc"]) for r in rows.values() if r["reading"] in ("M", "M_three_years")}
    for r in faults:
        if (r["product"], r["index_hour_utc"]) in scored:
            bad.append(f"index_faults.csv: {r['product']} {r['index_hour_utc']} scores and is also left out")
        if r["average_of_hour_utc"] not in hours_beside(r["index_hour_utc"]):
            bad.append(f"index_faults.csv: {r['product']} {r['index_hour_utc']}: the average is of {r['average_of_hour_utc']}")
    k = clock_hours(bars("usdt_usd_kraken_2021-05-13.csv"))
    if not (("USDT", "2021-05-13 00:00") in {(r["product"], r["index_hour_utc"]) for r in faults} and len(k) == 3 and min(k.values()) > 0.9999):
        bad.append(f"USDT, May 13, 2021: Kraken's dollar pair averaged {k}")
    seen = 0
    for r in rows.values():
        if r["reading"] in ("H", "T") and r["file"] and len(bars(r["file"])) > 60:
            h = clock_hours(bars(r["file"]))
            for x in pooled:
                if (x["product"], x["venue"], x["pair"]) == (r["product"], r["venue"], r["pair"]) and x["hour_utc"] in h:
                    seen += 1
                    if abs(h[x["hour_utc"]] - float(x["average"])) > 2e-6:
                        bad.append(f"pooled_hours.csv: {x['venue']} {x['pair']} {x['hour_utc']}: {x['average']}, the extract gives {h[x['hour_utc']]:.6f}")
    if not seen:
        bad.append("pooled_hours.csv: no line could be checked against an extract")
    swaps = [r for r in load("usde_dollar_pools_2025-01-20.csv") if r["time_utc"][11:13] == "17"]
    pools = sum(float(r["dollars"]) for r in swaps) / sum(float(r["usde"]) for r in swaps)
    print(f"  against USDe's M: two dollar pools on Ethereum averaged {pools:.4f} in that hour, {len(swaps)} swaps, {sum(float(r['dollars']) for r in swaps) / 1e6:.1f} million dollars")
    if round(pools, 3) != 0.997:
        bad.append(f"USDe's dollar pools averaged {pools:.4f}, the paper says 0.997")
    n = {p: sum(r["product"] == p and r["window"] == "since scale" for r in faults) for p in PEGGED}
    print("  hours of the index left out since scale: " + ", ".join(f"{p} {c}" for p, c in n.items() if c))
    if bad:
        print("\ndepeg readings check FAILED:")
        for x in bad:
            print("  -", x)
        sys.exit(1)
    print("\ndepeg readings check PASSED")


if __name__ == "__main__":
    main()
