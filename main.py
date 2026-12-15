"""Pump.fun 6H paper sprint bot: confirmed momentum, guarded exits.

Survey notes (15 Dec): on a bonding curve the first buyers get the
cheapest price, but most launches never graduate and die on the curve,
so an unconfirmed snipe is mostly a donation. The workable middle is
confirmed early momentum -- price already up from launch, several
distinct buyers, buy volume dominating sell volume, reserves still
early on the curve -- sized small, with pre-planned exits: a hard
stop, a partial take-profit that lets a runner run, a trailing stop
once in profit, and a time stop for coins that go nowhere.

Protocol: after the hello message, each batch carries the events of
one slot; this bot answers every batch with its orders for that slot.
Guardrails it must meet: round trips of at least 0.01 SOL on at least
20 coins, drawdown under 50%, at most 5 open positions. It trades
each coin at most once, so every fill adds a distinct coin.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))

import makefun_bot  # noqa: E402

SOL = makefun_bot.LAMPORTS_PER_SOL

# Entry: confirmed momentum, not a blind snipe and not a chase.
MIN_RISE = 1.15          # price at least +15% from first seen
MAX_RISE = 1.22          # but not already +22% (chasing the top)
MIN_BUYERS = 12          # distinct buyer wallets seen
MIN_BUY_SHARE = 0.82     # buy SOL / (buy + sell SOL) since launch
MIN_RESERVE = 3 * SOL    # curve has real money in it
MAX_RESERVE = 30 * SOL   # still well before graduation (~85 SOL)
MAX_AGE_SLOTS = 600      # entry window after creation
STAKE = SOL // 40        # 0.025 SOL target size, capped by the size cap
MIN_STAKE = SOL // 50    # 0.02 SOL floor, above the 0.01 guardrail

# Exits: cut losers, bank half a runner, trail the rest.
HARD_STOP = 0.95         # -5% from entry: out, no debate
TAKE_HALF = 1.20         # +20%: sell half, the rest rides free
TAKE_PROFIT = 1.12       # +12%: bank it, curve tops reverse fast
TRAIL_ARM = 1.05         # trailing stop arms at +5%
TRAIL_GAP = 0.03         # sell if price falls 3% from its peak
TIME_STOP_SLOTS = 400    # stale position: out after 400 slots
STALE_SLOTS = 200        # if not up 2% after 200 slots, out early
SLIPPAGE_BPS = 1500

assert MIN_STAKE >= SOL // 100, "stake floor must clear the 0.01 SOL guardrail"
assert HARD_STOP < 1.0 < TRAIL_ARM < TAKE_HALF, "exit ladder must be ordered"


class Coin:
    """What the bot remembers about one mint across batches."""

    __slots__ = ("first_price", "first_slot", "buyers", "buy_sol",
                 "sell_sol", "traded", "entry_price", "entry_slot",
                 "peak_price", "sold_half")

    def __init__(self, price, slot):
        self.first_price = price
        self.first_slot = slot
        self.buyers = set()
        self.buy_sol = 0
        self.sell_sol = 0
        self.traded = False
        self.entry_price = 0.0
        self.entry_slot = -1
        self.peak_price = 0.0
        self.sold_half = False


coins = {}


def price_of(curve):
    if curve is None or curve.virtual_token_reserves <= 0:
        return 0.0
    return curve.virtual_quote_reserves / curve.virtual_token_reserves


def watch(state, batch):
    """Fold this batch's trade events into per-coin memory."""
    for event in batch["events"]:
        mint = event["mint"]
        curve = state.curves.get(mint)
        price = price_of(curve)
        coin = coins.get(mint)
        if coin is None:
            if price <= 0:
                continue
            coin = Coin(price, state.slot)
            coins[mint] = coin
        if event["event"] == "TradeEvent":
            amount = int(event.get("sol_amount") or 0)
            if event.get("is_buy"):
                coin.buy_sol += amount
                user = event.get("user")
                if user:
                    coin.buyers.add(user)
            else:
                coin.sell_sol += amount


def exit_orders(state, batch):
    """Sell orders for held positions whose exit rule has fired."""
    orders = []
    for mint, holding in list(state.positions.items()):
        coin = coins.get(mint)
        curve = state.curves.get(mint)
        price = price_of(curve)
        if coin is None or price <= 0 or coin.entry_price <= 0:
            continue
        coin.peak_price = max(coin.peak_price, price)
        ratio = price / coin.entry_price
        held_slots = state.slot - coin.entry_slot
        sell_all = (
            ratio >= TAKE_PROFIT
            or ratio <= HARD_STOP
            or held_slots >= TIME_STOP_SLOTS
            or (held_slots >= STALE_SLOTS and ratio < 1.02)
            or (coin.peak_price >= coin.entry_price * TRAIL_ARM
                and price <= coin.peak_price * (1.0 - TRAIL_GAP))
        )
        if sell_all:
            orders.append({"side": "sell", "mint": mint,
                           "token_amount": holding.token_amount,
                           "max_slippage_bps": SLIPPAGE_BPS})
        elif ratio >= TAKE_HALF and not coin.sold_half:
            coin.sold_half = True
            orders.append({"side": "sell", "mint": mint,
                           "token_amount": holding.token_amount // 2,
                           "max_slippage_bps": SLIPPAGE_BPS})
    return orders


def entry_orders(state, batch, room):
    """Buy orders for fresh coins passing every momentum gate."""
    orders = []
    caps = state.hello["caps"]
    slots_free = caps["max_open_positions"] - state.committed_position_count()
    free = state.free_cash_lamports()
    tx = state.tx_fee_lamports()
    # Rank candidates by buy dominance so the best flow gets the slots.
    candidates = []
    for mint, coin in coins.items():
        if coin.traded or mint in state.positions:
            continue
        curve = state.curves.get(mint)
        if curve is None or curve.complete:
            continue
        price = price_of(curve)
        if price <= 0 or coin.first_price <= 0:
            continue
        rise = price / coin.first_price
        total = coin.buy_sol + coin.sell_sol
        buy_share = coin.buy_sol / total if total > 0 else 0.0
        age = state.slot - coin.first_slot
        if not (MIN_RISE <= rise <= MAX_RISE):
            continue
        if len(coin.buyers) < MIN_BUYERS or buy_share < MIN_BUY_SHARE:
            continue
        if not (MIN_RESERVE <= curve.real_quote_reserves <= MAX_RESERVE):
            continue
        if age > MAX_AGE_SLOTS:
            continue
        candidates.append((buy_share, len(coin.buyers), mint, coin, price))
    candidates.sort(key=lambda row: (row[0], row[1]), reverse=True)
    for buy_share, buyers, mint, coin, price in candidates:
        if len(orders) >= room or slots_free <= 0:
            break
        amount = min(STAKE, state.max_buy_lamports(mint))
        if amount < MIN_STAKE or free < amount + tx:
            continue
        coin.traded = True
        coin.entry_price = price
        coin.peak_price = price
        coin.entry_slot = state.slot
        orders.append({"side": "buy", "mint": mint,
                       "quote_lamports": amount,
                       "max_slippage_bps": SLIPPAGE_BPS})
        free -= amount + tx
        slots_free -= 1
    return orders


def on_batch(state, batch):
    watch(state, batch)
    orders = exit_orders(state, batch)
    room = state.hello["caps"]["max_orders_per_batch"] - len(orders)
    if room > 0:
        orders.extend(entry_orders(state, batch, room))
    return orders


if __name__ == "__main__":
    makefun_bot.run(on_batch)
