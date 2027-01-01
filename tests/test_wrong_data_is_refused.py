#!/usr/bin/env python3
"""A3 Seven Dollars: each check refuses the mistake that it is there for.

A check that passes on the shipped data says nothing about the mistakes that it would miss. So every test here copies the
package into a folder of its own, plants one mistake in the copy, runs the script that should see it, and asks for two
things: the script fails, and it names the mistake. Test 16 is the exception: there the script passes, leaves the short
hour out, and names it. The shipped files are not touched.

Run: python3 tests/test_wrong_data_is_refused.py     (standard library only; the test on the drawn points needs matplotlib,
                                                      numpy and pillow and is skipped without them)
"""
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

PACKAGE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIGURE = "figure1/A3_figure1_divergence_map.py"
CHECKS = ("verify.py", "depeg_readings.py", "eligibility_matrix.py", "usde_staked_share.py", "psm_exits.py", "binding_categories.py",
          "joint_sensitivity.py")
CAN_DRAW = all(importlib.util.find_spec(m) for m in ("matplotlib", "numpy", "PIL"))


def minutes(*hours):
    """A minute series as the A5 package has it: (hour, price, minutes) each, one dollar a minute."""
    return "minute,volume_usd,vwap_usd,trade_count\n" + "".join(f"{h}:{m:02d},1,{p},1\n" for h, p, ms in hours for m in ms)


class WrongDataIsRefused(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.home)
        self.copy = os.path.join(self.home, "package")
        shutil.copytree(PACKAGE, self.copy, ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__"))

    def lines(self, name):
        with open(os.path.join(self.copy, name), encoding="utf-8", newline="") as f:
            return f.read().splitlines(True)

    def write(self, name, lines):
        with open(os.path.join(self.copy, name), "w", encoding="utf-8", newline="") as f:
            f.write("".join(lines))

    def change(self, name, start, old, new, every=False):
        """Replace old by new in the one line that begins with start (every: in all of them)."""
        lines = self.lines(name)
        hit = [i for i, x in enumerate(lines) if x.startswith(start) and old in x]
        self.assertTrue(hit if every else len(hit) == 1, f"{name}: {len(hit)} lines to change")
        for i in hit:
            lines[i] = lines[i].replace(old, new, 1)
        self.write(name, lines)

    def run_script(self, *args):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", MPLBACKEND="Agg")
        r = subprocess.run([sys.executable, *args], cwd=self.copy, env=env, capture_output=True, text=True, encoding="utf-8")
        return r.returncode, r.stdout + r.stderr

    def refused(self, words, *args):
        code, said = self.run_script(*args)
        self.assertNotEqual(code, 0, f"{args[0]} passed on the planted mistake:\n{said}")
        self.assertIn(words, said)

    # --- nothing planted, or nothing that matters
    def test_the_shipped_package_passes(self):
        for script in CHECKS + ((FIGURE,) if CAN_DRAW else ()):
            code, said = self.run_script(script)
            self.assertEqual(code, 0, said)
            self.assertIn("PASSED", said)

    def test_an_indented_line_in_the_figure_script_is_no_mistake(self):
        self.change(FIGURE, "    ('USDC',", "    ('USDC',", "     ('USDC',")
        self.assertEqual(self.run_script("verify.py")[0], 0)

    # --- depeg_readings.py
    def test_1_a_doubled_volume_of_a_pooled_pair(self):
        self.change("data/pooled_hours.csv", "USDT,", "2466105.3566", "4932210.7132")
        self.refused("the extract gives 0.907741 on 2466105", "depeg_readings.py")

    def test_2_a_scoring_hour_in_which_listed_pairs_traded(self):
        self.change("data/depeg_readings.csv", "USDe,M,", "2025-01-20 17:00", "2025-10-10 21:00")
        self.refused("pooled_hours.csv has a listed pair that traded at 2025-10-10 21:00", "depeg_readings.py")
        self.change("data/depeg_readings.csv", "USDS,M,", "2024-10-26 10:00", "2024-10-26 05:00")
        self.refused("usds_usd_kraken_2024-10-26.csv has a trade of a listed pair beside 2024-10-26 05:00", "depeg_readings.py")

    def test_3_the_price_file_of_another_product(self):
        self.change("data/depeg_readings.csv", "USDC,M,", "usdc_usd_bitstamp_2023-03-11.csv", "dai_usd_kraken_2023-03-11.csv")
        self.refused("is not a dollar pair of USDC", "depeg_readings.py")

    def test_4_a_price_that_is_not_a_number(self):
        self.change("data/depeg_readings.csv", "USDC,H,", "0.843442", "NaN")
        self.refused("stands where a number belongs", "depeg_readings.py")

    def test_5_a_missing_swap_of_a_million_dollars(self):
        name = "data/usde_dollar_pools_2025-01-20.csv"
        lines = self.lines(name)
        gone = [i for i, x in enumerate(lines) if ",1000000.0000," in x]
        self.assertTrue(gone)
        del lines[gone[0]]
        self.write(name, lines)
        self.refused("47 swaps, 29 of them in the hour of M", "depeg_readings.py")

    def test_6_a_day_smaller_than_the_hour_in_the_file(self):
        self.change("data/depeg_readings.csv", "USDC,T,", ",346512958,", ",1,")
        self.refused("the row gives the day 1 dollars", "depeg_readings.py")

    def test_7_two_days_under_a_million_counted_as_one(self):
        self.change("data/exchange_minutes/pyusd_usd_kraken_2025-01-23.csv", "2025-01-23 00:", "01-23 00:", "01-22 00:", every=True)
        self.refused("PYUSD H: only 849743 dollars on 2025-01-23", "depeg_readings.py")

    def test_8_a_three_year_reading_from_before_its_window(self):
        self.change("data/depeg_readings.csv", "DAI,M_three_years,", "0.994,0.990055,2026-03-15 10:00", "11.406,0.885938,2023-03-11 08:00")
        self.assertEqual(self.run_script("eligibility_matrix.py", "--write")[0], 0)
        self.refused("2023-03-11 08:00 is not between 2023-04-01 and 2026-03-31", "depeg_readings.py")
        self.refused("the 3-year reading is of 2023-03-11 08:00", "eligibility_matrix.py")

    # --- verify.py and eligibility_matrix.py
    def test_9_a_weight_that_stands_twice(self):
        name = "data/eligibility_metrics_weights.csv"
        lines = self.lines(name)
        self.write(name, lines[:2] + lines[1:])
        self.refused("9 rows for 8 metrics", "verify.py")
        self.refused("in 9 rows", "eligibility_matrix.py")

    def test_10_clii_tiers_that_do_not_fit_the_restriction_scores(self):
        self.change("data/clii_scores.csv", "Circle,", "USDC,0.92,1", "USDC,0.92,2")
        self.change("data/clii_scores.csv", "Tether,", "USDT,0.52,2", "USDT,0.52,1")
        self.assertEqual(self.run_script("eligibility_matrix.py", "--write")[0], 0)
        self.refused("USDC: collateral_eligibility.csv has", "eligibility_matrix.py")
        self.refused("USDC: the cells give", "verify.py")

    @unittest.skipUnless(CAN_DRAW, "matplotlib, numpy and pillow are needed to draw Figure 1")
    def test_11_points_drawn_with_their_axes_exchanged(self):
        self.change(FIGURE, "        marks[key] = ax.scatter(x, y, s=500, c=fill", "scatter(x, y,", "scatter(y, x,")
        self.refused("USDT is drawn at (0.806, 0.52), the data files have (0.52, 0.806)", FIGURE)

    # --- usde_staked_share.py
    def test_12_a_share_that_does_not_fit_its_balances(self):
        self.change("data/usde_staked_share.csv", "2026-03-31,", ",0.6021,", ",0.1021,")
        self.refused("2026-03-31: staked_share 0.1021, the balances give 0.6021", "usde_staked_share.py")

    def test_13_a_day_that_is_missing_from_the_file(self):
        name = "data/usde_staked_share.csv"
        self.write(name, [x for x in self.lines(name) if not x.startswith("2025-03-05,")])
        self.refused("772 rows, 1 days missing", "usde_staked_share.py")

    # --- usdc_depeg_dex_vwap.py, on series made here, whose worst hour would give the 10.4 percent of the row
    def test_14_a_minute_that_stands_twice(self):
        self.write("series.csv", minutes(("2023-03-11 07", 0.896, [*range(59), 58])))
        self.refused("a minute stands in it twice", "usdc_depeg_dex_vwap.py", "series.csv")

    def test_15_a_trough_one_year_later(self):
        self.write("series.csv", minutes(("2023-03-11 07", 0.98, range(60)), ("2024-03-11 07", 0.896, range(60))))
        self.refused("the sliding-hour trough rounds to 2.0", "usdc_depeg_dex_vwap.py", "series.csv")

    def test_16_a_clock_hour_with_one_traded_minute(self):
        self.write("series.csv", minutes(("2023-03-11 07", 0.896, range(60)), ("2023-03-11 09", 0.8, [0])))
        code, said = self.run_script("usdc_depeg_dex_vwap.py", "series.csv")
        self.assertEqual(code, 0, said)
        self.assertIn("clock-hour VWAP trough         $0.896000, hour of 2023-03-11 07:00:00", said)
        self.assertIn("left out                       hour of 2023-03-11 09:00:00 UTC with 1 traded minutes", said)

    # --- the minutes of all five pairs of USDe, and every day of the staking file
    def test_17_a_minute_file_of_a_pooled_pair_with_another_volume(self):
        self.change("data/exchange_minutes/usde_usd_kraken_2025-10-10.csv", "2025-10-10 21:29,", "98900.0000", "198900.0000")
        self.refused("pooled_hours.csv: Kraken USDe/USD 2025-10-10 21:00", "depeg_readings.py")

    # --- psm_exits.py
    def test_18_a_payment_out_that_is_missing_from_the_file(self):
        name = "data/psm_events_2023.csv"
        lines = self.lines(name)
        gone = [i for i, x in enumerate(lines) if x.startswith("2023-03-15 15:13:23,") and ",out,122994398," in x]
        self.assertEqual(len(gone), 1)
        del lines[gone[0]]
        self.write(name, lines)
        self.refused("the stock does not follow from the swaps on 46 of 88 days, first ['2023-03-15']", "psm_exits.py")

    def test_19_a_payment_out_with_a_fee(self):
        self.change("data/psm_events_2023.csv", "2023-03-15 15:13:23,", ",122994398,0", ",122994398,1229943.98")
        self.refused("a payment out carried a fee", "psm_exits.py")

    def test_27_a_stock_before_the_run_that_the_swaps_do_not_give(self):
        self.change("data/stress_events.csv", "SVB_2023-03,psm_usdc_pre_event,", ",1.98,", ",2.1,")
        self.refused("psm_usdc_pre_event is 2.1 billion, the swaps give 1.98", "psm_exits.py")

    # --- binding_categories.py
    def test_20_a_verdict_that_the_companion_paper_does_not_give(self):
        self.change("data/mvep_verdicts_companion.csv", "RLUSD,", ",Not graded,Fail,Fail,Fail,", ",Not graded,Partial,Fail,Fail,")
        self.refused("RLUSD fails (1, 2, 7, 8), the paper has (1, 2, 6, 7, 8)", "binding_categories.py")

    def test_28_a_cell_without_a_grade_entered_as_a_verdict(self):
        self.change("data/mvep_verdicts_companion.csv", "BENJI,", ",Partial,Not graded,Pass,", ",Partial,Partial,Pass,")
        self.refused("cells without a grade outside the table: {'PYUSD': (7,), 'RLUSD': (5,), 'BENJI': (7,)", "binding_categories.py")

    # --- the scorecard, the holder without the issuer, the operators, and the reserve report
    def test_21_a_product_that_admits_us_holders_marked_as_closed_to_them(self):
        self.change("data/us_holder_design_scorecard.csv", "FRAX,", ",Allow-US,", ",Block-US,")
        self.refused("scorecard: M4 admits US holders of ['PYUSD', 'RLUSD', 'USD1', 'USDC', 'USDS']", "eligibility_matrix.py")

    def test_22_a_composite_without_the_issuer_that_does_not_fit_the_cells(self):
        self.change("data/composites_by_holder_access.csv", "USDT,", ",0.698,", ",0.708,")
        self.refused("composites_by_holder_access.csv does not match the encoded rules", "eligibility_matrix.py")
        self.refused("USDT without the issuer: the cells give 0.6979, Table 7e has 0.708", "verify.py")

    def test_23_an_operator_score_that_turns_another_pair_round(self):
        self.change("data/clii_scores.csv", "Ondo,", "OUSG,0.61,", "OUSG,0.51,")
        self.refused("operators against products (agree, too close, turned round)", "verify.py")
        self.refused("pairs with the CLII, all fourteen", "eligibility_matrix.py")

    def test_24_a_reserve_report_with_less_cash_at_banks(self):
        self.change("data/stress_events.csv", "SVB_2023-03,usdc_bank_cash_2023-01-31,", ",8.700672117,", ",2.700672117,")
        self.refused("the report of January 31, 2023 allows 0.91 percent by an equal split and at most 6.38", "verify.py")

    # --- joint_sensitivity.py, and past falls
    def test_25_a_range_that_the_rules_do_not_give(self):
        self.change("data/joint_sensitivity.csv", "composite,USDT,", ",0.693049,", ",0.703049,")
        self.refused("USDT: the file has 0.703049 to 0.891931, the rules give 0.693049 to 0.891931", "joint_sensitivity.py")

    def test_26_a_past_fall_that_puts_another_product_first(self):
        self.change("data/depeg_readings.csv", "USDG,M,", "0.904,0.990962", "3.904,0.960962")
        self.assertEqual(self.run_script("eligibility_matrix.py", "--write")[0], 0)
        self.refused("past falls on M: (9, 4, 5) (pairs, CLII, score)", "eligibility_matrix.py")
        self.refused("past falls: {'CLII': 4, 'score': 5, 'pairs': 9}", "verify.py")


if __name__ == "__main__":
    unittest.main(verbosity=2)
