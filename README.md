# Pump.fun 6H Paper Sprint — Momentum Guard

[![make.fun](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-15-9d39e815.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-15-9d39e815?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-pump-fun-6h-paper-sprint-dec-15-9d39e815)
[![rank](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-15-9d39e815/gevakenzie7/pump-dec15-momentum-guard/rank.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-15-9d39e815/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-pump-fun-6h-paper-sprint-dec-15-9d39e815)
[![reward](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-15-9d39e815/gevakenzie7/pump-dec15-momentum-guard/reward.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-15-9d39e815?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-pump-fun-6h-paper-sprint-dec-15-9d39e815)

A deterministic paper-trading bot for the make.fun bounty "Pump.fun 6H
Paper Sprint (Dec 15)" ($2 prize, 10 places). Paper money only.

Strategy: confirmed early momentum on the bonding curve (price up
12-60% from launch, at least 6 distinct buyers, buy volume at least
72% of flow, reserves 2-45 SOL), small size capped by the order cap,
each coin traded once. Exits: -6% hard stop, sell half at +30%,
trailing stop armed at +8% with a 4.5% gap, stale and time stops.

Run `python3 -P -s main.py`; it speaks agent-fun/replay/v2 on stdin
and stdout through the vendored SDK shim in `vendor/`.
