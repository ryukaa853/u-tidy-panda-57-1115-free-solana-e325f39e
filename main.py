"""Hourly Solana bars strategy: slow momentum, decisive exposure, low churn.

Design (measured on the kit dev window, see candidates/measurements.md):
- Score each asset by volatility-normalised momentum over 12/24/48h.
  Hourly crypto momentum at short horizons is mostly noise and the
  round-trip cost (fee + slippage) punishes churn, so the signal is
  deliberately slow and rebalancing happens only every 12 bars.
- Total exposure follows the market's 24h trend: fully invested in an
  uptrend (that is what it takes to beat buy-and-hold there), mostly
  in cash in a downtrend (buy-and-hold bleeds, cash does not).
- Hold the top-5 positive-score assets, weight proportional to score,
  capped at the 25% per-position limit.
- Anti-churn: an adjustment trade must move at least 8% of equity,
  otherwise the position is left alone.
- A late safeguard guarantees the minimum-trades guardrail: if fewer
  than 8 orders have been sent by scored bar 54, one rebalance runs
  with a 2% threshold.
- Deterministic: no clock, no randomness, no network, stdlib only.
"""

import math
import os
import statistics
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

REBALANCE_EVERY = 12
TOP_K = 5
MAX_WEIGHT = 0.25
CHURN_THRESHOLD = 0.08
LATE_THRESHOLD = 0.02
LATE_BAR = 54
MIN_TRADES = 8
MAX_SLIPPAGE_BPS = 200
LOOKBACKS = (12, 24, 48)

history = {}          # symbol -> list of closes (floats, scale-free ratios only)
orders_sent = 0
scored_bars = 0
first_scored_done = False


def ret(closes, k):
    k = min(k, len(closes) - 1)
    if k <= 0:
        return 0.0
    return closes[-1] / closes[-1 - k] - 1.0


def score(closes):
    rets = [closes[j] / closes[j - 1] - 1.0
            for j in range(max(1, len(closes) - 24), len(closes))]
    vol = statistics.pstdev(rets) if len(rets) > 2 else 0.008
    vol = max(vol, 0.003)
    mom = sum(ret(closes, k) / math.sqrt(k) for k in LOOKBACKS) / len(LOOKBACKS)
    return mom / vol


def exposure(market_24h):
    if market_24h > 0.02:
        return 1.0
    if market_24h > 0.0:
        return 0.75
    if market_24h > -0.02:
        return 0.45
    if market_24h > -0.05:
        return 0.15
    return 0.05


def target_weights(symbols):
    scores = {s: score(history[s]) for s in symbols}
    market_24h = sum(ret(history[s], 24) for s in symbols) / len(symbols)
    expo = exposure(market_24h)
    ranked = sorted(symbols, key=lambda s: (-scores[s], s))
    chosen = [s for s in ranked[:TOP_K] if scores[s] > 0.15]
    if not chosen:
        # Nothing trends up: keep a small stake in the two least-bad
        # assets so upside surprises are not missed entirely.
        chosen = ranked[:2]
        expo = max(min(expo, 0.25), 0.15)
    total = sum(max(scores[s], 0.1) for s in chosen)
    return {s: min(MAX_WEIGHT, expo * max(scores[s], 0.1) / total) for s in chosen}


def build_orders(state, targets, threshold):
    equity = state.equity
    if equity <= 0:
        return []
    min_move = int(threshold * equity)
    orders = []
    # Sells first (their proceeds do not fund buys in the same reply).
    for symbol in sorted(state.positions):
        holding = state.positions[symbol]
        value = state.value(symbol, holding.qty)
        target_value = int(targets.get(symbol, 0.0) * equity)
        excess = value - target_value
        if excess > min_move and value > 0:
            sell_qty = holding.qty if target_value == 0 else holding.qty * excess // value
            if sell_qty > 0:
                orders.append({"side": "sell", "symbol": symbol, "qty": sell_qty,
                               "max_slippage_bps": MAX_SLIPPAGE_BPS})
    cash = state.cash
    for symbol in sorted(targets):
        holding = state.positions.get(symbol)
        value = state.value(symbol, holding.qty) if holding else 0
        target_value = int(targets[symbol] * equity)
        deficit = target_value - value
        if deficit > min_move:
            # weight_room already nets the current holding against the cap.
            spend = min(deficit, cash, state.weight_room(symbol))
            if spend >= 1_000_000:  # harness minimum notional (1 USDC)
                orders.append({"side": "buy", "symbol": symbol,
                               "notional_quote_units": spend,
                               "max_slippage_bps": MAX_SLIPPAGE_BPS})
                cash -= spend
    return orders[:16]


def on_batch(state, batch):
    global orders_sent, scored_bars, first_scored_done
    for bar in batch["bars"]:
        history.setdefault(bar["symbol"], []).append(float(bar["c"]))
    if state.warming_up:
        return []
    scored_bars += 1
    bars_seen = max((len(v) for v in history.values()), default=0)
    symbols = [s for s in sorted(history) if len(history[s]) >= 2]
    if not symbols:
        return []
    scheduled = bars_seen >= 13 and (bars_seen - 1) % REBALANCE_EVERY == 0
    if state.warmup_bars > 0 and not first_scored_done:
        scheduled = True
    first_scored_done = True
    late = scored_bars >= LATE_BAR and orders_sent < MIN_TRADES
    if not scheduled and not late:
        return []
    targets = target_weights(symbols)
    orders = build_orders(state, targets, LATE_THRESHOLD if late else CHURN_THRESHOLD)
    orders_sent += len(orders)
    return orders


if __name__ == "__main__":
    makefun_bars.run(on_batch)
