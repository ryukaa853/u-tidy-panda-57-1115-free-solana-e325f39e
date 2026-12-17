# Candidate measurements (local simulator, kit dev window)

Simulator: decisions on bar k fill at bar k+1 open, 15 bps cost per side
(10 fee + 5 slippage), final flatten at last close, capital 10,000 USDC.
Dev window is a broad downtrend (all 7 assets -3% to -15%), so absolute PnL
is negative for every long-only candidate; the comparison that matters is
versus buy-and-hold. Rolling = 72h windows starting every 6 bars (11 windows).

| candidate | full dev PnL | trades | max DD | 72h median | 72h mean | beat BH |
|---|---|---|---|---|---|---|
| buy-and-hold | -858.5 | 7 | 10.9% | -349.0 | — | — |
| fast momentum, hourly rebalance | -980.7 | 286 | 10.7% | -488.4 | -491.9 | 1/11 |
| mean-reversion, 12h rebalance | -193.0 | 36 | 3.2% | -93.6 | -95.3 | 8/11 |
| trend+discount, 12h | -260.6 | 26 | 3.2% | -105.3 | -94.8 | 9/11 |
| **slow momentum 12/24/48, 12h, 8% churn gate (chosen)** | **-215.0** | **16** | **2.3%** | **-111.2** | **-99.0** | **9/11** |

Sensitivity of the chosen family: churn threshold 5% -> full -373.7 (more
small trades, same rolling median); 10% -> -215.0, median -104.4 but fewer
trades; top-4/top-6 and lookbacks (6,12,24)/(3,6,12) all within ~10% of the
chosen numbers, so the parameters are not a knife-edge fit to the dev window.

Block bootstrap (joint hourly returns resampled in 6h blocks, 120 paths of
72h, drift shifted): the chosen momentum family beat buy-and-hold on 92% of
paths at -0.1%/h drift, 68% at 0, 28% at +0.1%/h and 12% at +0.2%/h, with
median PnL -193 / -156 / +101 / +725 vs buy-and-hold -1120 / -457 / +255 /
+1021. Mean-reversion variants won slightly more in flat/down paths but
captured far less upside (+357 median at +0.2%/h), which is why momentum was
chosen: a prize requires beating buy-and-hold, and in a strong uptrend only
a fully-invested trend follower gets close.

Kit grade-local (process driver, exact harness costs/impact): net PnL
-277.90 USDC, 19 trades, max drawdown 2.91%, guardrails compliant, action log
byte-identical across two runs. Buy-and-hold on the same dev window grades at
about -873 USDC (7 trades, fails the min-trades guardrail), so the entry
beats the baseline by roughly 595 USDC on dev.

Caveats: one dev window, one regime; bootstrap paths reuse dev return
shapes. These numbers rank candidates, they do not forecast the final window.
