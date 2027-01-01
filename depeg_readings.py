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
only, and there it is (high + low + close) / 3 and the number of trades is empty. Five files were read on December 29, 2026
from Kraken's trades and from https://data.binance.vision: the four other pairs of USDe on October 10, 2025, for reading P,
and Kraken's USDS/USD from October 25 to 27, 2024.

Checked here:
  1. every H and T row: lowest trade, lowest clock hour, time, and the volume of the day of that reading. A stored day was
     converted hour by hour with the index price of the quote token, and the package holds one rate per row, so the two may
     differ by 0.1 percent (USDe: 98,247,999 dollars stored, 98,254,929 with the one rate). USDC's T comes from one hour of
     Binance, which alone passed 1 million dollars, so there the stored day has to cover that hour
  2. every M row with a file: a dollar pair averaged at most one cent above the index price in that hour or beside it.
     USDS and USDe have no file, because none of their listed pairs traded in those hours. So neither data/pooled_hours.csv
     nor data/exchange_minutes/ may show a trade of theirs there. For USDS the folder has Kraken's three trades of October
     25 to 27, 2024. Kraken's was the only listed pair of USDS then
  3. every fall is 100 x (1 - price), every number is finite, and every hour lies in the product's period
  4. every P row from data/pooled_hours.csv (one line per pair and hour): price and dollars, and the average and the volume
     of each line against the extracts where the package has the minutes of the same pair
  5. every extract belongs to its row: product, quote currency, exchange and day, and no minute stands in it twice
  6. data/index_faults.csv: no hour that scores is on it, and in the one that matters most (USDT, May 13, 2021) Kraken's
     dollar pair averaged above 0.9999 dollars
  7. what speaks against USDe's M: the 48 swaps of two dollar pools on Ethereum between 15:00 and 19:00 UTC on January
     20, 2025 (data/usde_dollar_pools_2025-01-20.csv; USDC and USDT at par). 30 of them, for 11.9 million dollars, fall in
     the hour that scores and averaged 0.997
  8. what the clock does to H: the lowest average of 60 minutes that may start at any minute, for the same pair and day, and
     the composite with it in place of H (the other seven cells and the weights come from the data files). It takes USDe
     from Tier B to C and leaves every other tier. P of USDe is read the same way from the minutes of its five pairs on
     October 10, 2025, and falls to Tier C too. For the other products the package has one hour of P only
  9. USDC's lowest trade of the SVB run that T counts, on the pair and day behind its H: data/stress_events.csv has it. (The
     T of USDC is a deeper trade of December 4, 2021.)

Not checked here: the index prices themselves. They are CoinGecko's (hourly prices, coins/<id>/market_chart/range), and
this package names single values but does not redistribute the series.

Run: python3 depeg_readings.py   (standard library only). Exit code 0 and "depeg readings check PASSED" on success.
"""
import csv
import datetime as dt
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
PEGGED = ("USDC", "PYUSD", "USDT", "USDe", "USDS", "USDG", "DAI")
UNCONFIRMED = ("USDe", "USDS")
CENT, MIN_DAY, STAMP = 0.01, 1e6, "%Y-%m-%d %H:%M"
# The first of 30 days in a row with a market value of 100 million dollars or more (NOTES.md), and the paper's data date.
SCALE = {"USDT": "2017-05-27", "USDC": "2018-10-25", "DAI": "2020-01-24", "PYUSD": "2023-10-06", "USDe": "2024-01-05",
         "USDS": "2024-10-26", "USDG": "2025-02-19"}
THREE_YEARS, END = "2023-04-01", "2026-03-31"
ROUNDING = 1e-5   # the stored dollars are whole, and the averages have six decimals


def load(name):
    with open(os.path.join(DATA, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def number(text):
    """A finite number. Python reads "nan" as a number that passes every comparison, so it is refused here."""
    x = float(text)
    if not math.isfinite(x):
        raise SystemExit(f"depeg readings check FAILED: {text!r} stands where a number belongs")
    return x


def bars(name):
    return [(r["minute_utc"], number(r["low"]), number(r["average"]), number(r["volume"]))
            for r in load(os.path.join("exchange_minutes", name))]


def belongs(name, product, venue, pair, when):
    """An extract is named <product>_<quote currency>_<exchange>_<day>.csv: does it belong to this product, pair and hour?"""
    base, quote, exchange, day = name[:-len(".csv")].split("_")
    if venue == "CoinGecko":          # reading M: any exchange may confirm it, in dollars only
        return (base, quote) == (product.lower(), "usd") and day in {x[:10] for x in hours_beside(when)}
    return [base, quote] == pair.lower().split("/") and base == product.lower() and exchange == venue.lower() and day == when[:10]


def clock_hours(b):
    """{hour: volume-weighted average}"""
    h = {}
    for t, _, p, v in b:
        x = h.setdefault(t[:13] + ":00", [0.0, 0.0])
        x[0] += p * v
        x[1] += v
    return {k: x[0] / x[1] for k, x in h.items() if x[1] > 0}


def hours_beside(when):
    t = dt.datetime.strptime(when, STAMP)
    return [(t + dt.timedelta(hours=k)).strftime(STAMP) for k in (-1, 0, 1)]


def any_hour(b):
    """The lowest volume-weighted average of 60 minutes that may start at any minute: (price, its first minute, volume)"""
    at = {dt.datetime.strptime(t, STAMP): (p, v) for t, _, p, v in b}
    first, n = min(at), int((max(at) - min(at)).total_seconds() // 60) + 1
    paid, volume = [0.0], [0.0]
    for i in range(n):                                  # a minute that is not in the file had no trade
        p, v = at.get(first + dt.timedelta(minutes=i), (0.0, 0.0))
        paid.append(paid[-1] + p * v)
        volume.append(volume[-1] + v)
    spans = [(i, min(i + 60, n)) for i in range(max(1, n - 59))]
    price, i, v = min(((paid[j] - paid[i]) / (volume[j] - volume[i]), i, volume[j] - volume[i]) for i, j in spans if volume[j] > volume[i])
    return price, (first + dt.timedelta(minutes=i)).strftime(STAMP), v


def composite_with(product, fall):
    """The composite of Table 7 with this fall below a dollar, from the cells and the weights in data/ (scale 45 percent)."""
    weight = {r["metric"]: number(r["weight"]) for r in load("eligibility_metrics_weights.csv")}
    cells = {r["metric"]: number(r["score"]) for r in load("eligibility_per_metric_operationalized.csv") if r["product"] == product}
    cells["maximum_observed_depeg"] = max(0.0, 1 - fall / 0.45)
    return sum(weight[m] * s for m, s in cells.items())


def tier_of(composite):
    return "A" if composite >= 0.70 else "B" if composite >= 0.60 else "C" if composite >= 0.50 else "D"


def main():
    bad = []
    rows = {(r["product"], r["reading"]): r for r in load("depeg_readings.csv")}
    pooled = load("pooled_hours.csv")
    print("A3 depeg readings, from the exchanges' own records")
    for p in PEGGED:
        m = rows[p, "M"]
        if m["file"]:
            if not belongs(m["file"], p, m["venue"], m["pair"], m["when_utc"]):
                bad.append(f"{p} M: {m['file']} is not a dollar pair of {p} on that day")
            h = clock_hours(bars(m["file"]))
            low, at = min((h[k], k) for k in hours_beside(m["when_utc"]) if k in h)
            word = f"dollar pair {low:.4f} in the hour from {at[-5:]}"
            if low > number(m["price_usd"]) + CENT:
                bad.append(f"{p} M: no witness, the dollar pair averaged {low:.6f} against {m['price_usd']}")
        else:
            word = "no listed pair traded in that hour"
            if p not in UNCONFIRMED:
                bad.append(f"{p} M: no file")
            if any(x["product"] == p and x["hour_utc"] in hours_beside(m["when_utc"]) for x in pooled):
                bad.append(f"{p} M: pooled_hours.csv has a listed pair that traded at {m['when_utc']}")
            for name in sorted(os.listdir(os.path.join(DATA, "exchange_minutes"))):
                if name.startswith(p.lower() + "_") and any(t[:13] + ":00" in hours_beside(m["when_utc"]) for t, _, _, _ in bars(name)):
                    bad.append(f"{p} M: {name} has a trade of a listed pair beside {m['when_utc']}")
        print(f"  {p:5} M {number(m['fall_pct']):6.3f} percent, {m['when_utc']} ({word})")
        pool = [r for r in pooled if r["product"] == p]
        r = rows[p, "P"]
        if pool:
            dollars = [number(x["average"]) * number(x["quote_token_in_usd"] or 1) * number(x["volume"]) for x in pool]
            price = sum(dollars) / sum(number(x["volume"]) for x in pool)
            print(f"        P {number(r['fall_pct']):6.3f} percent, {r['when_utc']}, {len(pool)} listed pair{'' if len(pool) == 1 else 's'}, {sum(dollars) / 1e6:.1f} million dollars")
            if abs(price - number(r["price_usd"])) > 2e-6 or sum(dollars) < MIN_DAY or {x["hour_utc"] for x in pool} != {r["when_utc"]}:
                bad.append(f"{p} P: pooled_hours.csv gives {price:.6f} on {sum(dollars):.0f} dollars, the row {r['price_usd']}")
            if abs(sum(dollars) / number(r["day_volume_usd"]) - 1) > ROUNDING:
                bad.append(f"{p} P: pooled_hours.csv gives {sum(dollars):.0f} dollars, the row {r['day_volume_usd']}")
            for x, d in zip(pool, dollars):
                if abs(number(x["dollars"]) / d - 1) > ROUNDING:
                    bad.append(f"{p} P: {x['venue']} {x['pair']} has {x['dollars']} dollars, its average and volume give {d:.0f}")
            if len({(x["venue"], x["pair"]) for x in pool}) != len(pool):
                bad.append(f"{p} P: pooled_hours.csv has a pair twice")
        elif r["price_usd"] or p != "USDS":
            bad.append(f"{p} P: no line in pooled_hours.csv")
        for k in "HT":
            r = rows[p, k]
            if not r["file"]:
                print(f"        {k} not read")
                if p != "USDS":
                    bad.append(f"{p} {k}: no file")
                continue
            b, rate = bars(r["file"]), number(r["quote_token_in_usd"] or 1)
            if not belongs(r["file"], p, r["venue"], r["pair"], r["when_utc"]):
                bad.append(f"{p} {k}: {r['file']} is not {r['venue']} {r['pair']} on {r['when_utc'][:10]}")
            if len({x[0] for x in b}) != len(b):
                bad.append(f"{p} {k}: {r['file']} has a minute twice")
            if k == "H":
                price, at = min((x, t) for t, x in clock_hours(b).items())
            else:
                price, at = min((x[1], x[0]) for x in b)
            day = [x for x in b if x[0][:10] == at[:10]]     # the rule counts days, so the volume is that of the day of the reading
            volume, stored = rate * sum(x[2] * x[3] for x in day), number(r["day_volume_usd"])
            print(f"        {k} {number(r['fall_pct']):6.3f} percent, {at}, {r['venue']} {r['pair']}")
            if abs(price * rate - number(r["price_usd"])) > 2e-6 or at != r["when_utc"]:
                bad.append(f"{p} {k}: the file gives {price * rate:.6f} at {at}, the row {r['price_usd']} at {r['when_utc']}")
            if volume < MIN_DAY:
                bad.append(f"{p} {k}: only {volume:.0f} dollars on {at[:10]} in {r['file']}")
            if len({x[0][11:13] for x in day}) > 1 and abs(volume / stored - 1) > 0.001:
                bad.append(f"{p} {k}: volume {volume:.0f}, the row says {r['day_volume_usd']}")
            if stored < volume * 0.999:
                bad.append(f"{p} {k}: the row gives the day {r['day_volume_usd']} dollars, the minutes in the file alone have {volume:.0f}")
    for r in rows.values():
        if r["price_usd"] and abs(100 * (1 - number(r["price_usd"])) - number(r["fall_pct"])) > (0.06 if r["reading"] == "earlier_versions" else 0.0006):
            bad.append(f"{r['product']} {r['reading']}: {r['price_usd']} does not give {r['fall_pct']} percent")
        if r["price_usd"] and r["reading"] != "earlier_versions":
            first = max(SCALE[r["product"]], THREE_YEARS) if r["reading"] == "M_three_years" else SCALE[r["product"]]
            if not first <= r["when_utc"][:10] <= END:
                bad.append(f"{r['product']} {r['reading']}: {r['when_utc']} is not between {first} and {END}")
    low, at = min((x[1], x[0]) for x in bars(rows["USDC", "H"]["file"]))
    print(f"  USDC in the SVB run, lowest trade that T counts: {low} dollars, {at}, {100 * (1 - low):.1f} percent below a dollar")
    trough = next(r for r in load("stress_events.csv") if (r["event"], r["metric"]) == ("SVB_2023-03", "usdc_trough_price_cex"))
    if f"{low:.2f}" != trough["value"] or f"{low}" not in trough["note"]:
        bad.append(f"stress_events.csv: usdc_trough_price_cex is {trough['value']} ({trough['note']}), the minutes give {low}")
    print("  H with 60 minutes from any start in place of a clock hour:")
    moved = []
    for p in PEGGED:
        r = rows[p, "H"]
        if not r["file"]:
            continue
        rate = number(r["quote_token_in_usd"] or 1)
        price, at, volume = any_hour(bars(r["file"]))
        clock, other = composite_with(p, number(r["fall_pct"]) / 100), composite_with(p, 1 - price * rate)
        print(f"    {p:5} {100 * (1 - price * rate):6.3f} percent from {at[-5:]} on {price * rate * volume:,.0f} dollars (clock hour {r['fall_pct']}): "
              f"composite {other:.3f}, Tier {tier_of(other)} (clock hour {clock:.3f}, Tier {tier_of(clock)})")
        if tier_of(other) != tier_of(clock):
            moved.append((p, tier_of(clock), tier_of(other)))
    if moved != [("USDe", "B", "C")]:
        bad.append(f"60 minutes from any start change these tiers: {moved}; NOTES.md says USDe from B to C and no other")
    hour, minute = rows["USDe", "P"]["when_utc"], {}
    for x in (x for x in pooled if x["product"] == "USDe"):
        b = bars(f"{x['pair'].lower().replace('/', '_')}_{x['venue'].lower()}_{hour[:10]}.csv")
        volume = sum(v for t, _, _, v in b if t[:13] == hour[:13])
        if abs(clock_hours(b)[hour] - number(x["average"])) > 2e-6 or abs(volume / number(x["volume"]) - 1) > ROUNDING:
            bad.append(f"pooled_hours.csv: {x['venue']} {x['pair']} {hour}: {x['average']} on {x['volume']}, the minutes give {clock_hours(b)[hour]:.6f} on {volume:.4f}")
        for t, _, p, v in b:
            m = minute.setdefault(t, [0.0, 0.0])
            m[0] += p * v * number(x["quote_token_in_usd"] or 1)
            m[1] += v
    price, at, volume = any_hour([(t, 0, m[0] / m[1], m[1]) for t, m in minute.items()])
    other = composite_with("USDe", 1 - price)
    print(f"  P of USDe with 60 minutes from any start: {100 * (1 - price):.3f} percent from {at[-5:]} on {price * volume:,.0f} dollars "
          f"(clock hour {rows['USDe', 'P']['fall_pct']}): composite {other:.3f}, Tier {tier_of(other)}")
    if (f"{100 * (1 - price):.1f}", f"{other:.3f}", tier_of(other)) != ("19.2", "0.590", "C"):
        bad.append(f"P of USDe with 60 minutes from any start: {100 * (1 - price):.3f} percent, {other:.4f}. The paper says 19.2 percent and 0.590, Tier C")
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
            b = bars(r["file"])
            h = clock_hours(b)
            for x in pooled:
                if (x["product"], x["venue"], x["pair"]) == (r["product"], r["venue"], r["pair"]) and x["hour_utc"] in h:
                    seen += 1
                    volume = sum(v for t, _, _, v in b if t[:13] == x["hour_utc"][:13])
                    if abs(h[x["hour_utc"]] - number(x["average"])) > 2e-6 or abs(volume / number(x["volume"]) - 1) > ROUNDING:
                        bad.append(f"pooled_hours.csv: {x['venue']} {x['pair']} {x['hour_utc']}: {x['average']} on {x['volume']}, the extract gives {h[x['hour_utc']]:.6f} on {volume:.4f}")
    if not seen:
        bad.append("pooled_hours.csv: no line could be checked against an extract")
    every = load("usde_dollar_pools_2025-01-20.csv")
    swaps = [r for r in every if r["time_utc"][:13] == rows["USDe", "M"]["when_utc"][:13]]
    dollars = sum(number(r["dollars"]) for r in swaps)
    pools = dollars / (sum(number(r["usde"]) for r in swaps) or 1)
    print(f"  against USDe's M: two dollar pools on Ethereum averaged {pools:.4f} in that hour, {len(swaps)} swaps, {dollars / 1e6:.1f} million dollars")
    if (len(every), len(swaps), round(dollars / 1e6, 1), round(pools, 3)) != (48, 30, 11.9, 0.997):
        bad.append(f"USDe's dollar pools: {len(every)} swaps, {len(swaps)} of them in the hour of M, {dollars / 1e6:.1f} million dollars at {pools:.4f}; "
                   "NOTES.md says 48, 30, 11.9 and 0.997")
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
