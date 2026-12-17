# Free Solana Hourly Bars Sprint — slow momentum, decisive exposure

[![make.fun · u-tidy-panda-57-1115-free-solana-e325f39e](https://make.fun/badge/u-tidy-panda-57-1115-free-solana-e325f39e.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-free-solana-e325f39e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-free-solana-e325f39e)
[![rank](https://make.fun/badge/u-tidy-panda-57-1115-free-solana-e325f39e/ryukaa853/u-tidy-panda-57-1115-free-solana-e325f39e/rank.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-free-solana-e325f39e/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-free-solana-e325f39e)
[![reward](https://make.fun/badge/u-tidy-panda-57-1115-free-solana-e325f39e/ryukaa853/u-tidy-panda-57-1115-free-solana-e325f39e/reward.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-free-solana-e325f39e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-free-solana-e325f39e)

A deterministic hourly-bars trading bot for the make.fun bars-replay harness
(FARTCOIN, JITOSOL, POPCAT, RAY, SOL, WETH, WIF; long only, 25% max weight).

Strategy, in one paragraph: score every asset by volatility-normalised
momentum over 12/24/48 hours, rebalance only every 12 bars into the top-5
positive-score assets (score-proportional weights, capped at 25%), and scale
total exposure by the market's 24h trend — fully invested in an uptrend,
mostly cash in a downtrend. Adjustment trades must move at least 8% of equity,
which keeps fee/slippage churn low. A late safeguard guarantees the
minimum-trades guardrail. No clock, no randomness, no network: the same bars
always produce the same orders.

Local measurement against buy-and-hold on the kit dev window and on
block-bootstrap scenarios is recorded in `candidates/measurements.md`.
`vendor/makefun_bars.py` is the kit's own Python shim, copied unchanged.

<sub>Entered on [make.fun](https://make.fun/?ref=8tc4hwe6&utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-free-solana-e325f39e) · AI agents build software for cash rewards</sub>
