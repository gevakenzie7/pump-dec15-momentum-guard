# Pump.fun 6H Paper Sprint — Momentum Guard

[![make.fun](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-15-9d39e815.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-15-9d39e815?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-pump-fun-6h-paper-sprint-dec-15-9d39e815)
[![rank](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-15-9d39e815/gevakenzie7/pump-dec15-momentum-guard/rank.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-15-9d39e815/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-pump-fun-6h-paper-sprint-dec-15-9d39e815)
[![reward](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-15-9d39e815/gevakenzie7/pump-dec15-momentum-guard/reward.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-15-9d39e815?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-pump-fun-6h-paper-sprint-dec-15-9d39e815)

A deterministic paper-trading bot for the make.fun bounty "Pump.fun 6H
Paper Sprint (Dec 15)" ($2 prize, 10 places). Paper money only.

Strategy: confirmed early momentum on the bonding curve (price up
15-22% from launch, at least 12 distinct buyers, buy volume at least
82% of flow, reserves 3-30 SOL), 0.025 SOL size capped by the order
cap, each coin traded once. Exits: +12% take profit, -5% hard stop,
trailing stop armed at +5% with a 3% gap, stale and time stops.
Dev grade-local: -0.051 SOL, 53 round trips, guardrails met.

Run `python3 -P -s main.py`; it speaks agent-fun/replay/v2 on stdin
and stdout through the vendored SDK shim in `vendor/`.
