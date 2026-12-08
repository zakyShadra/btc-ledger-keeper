import json
import sys

STEP_MS = 900_000
FAST = 24
SLOW = 96
WARMUP = 48
THRESHOLD = 0.002
BUY_PCT = 33
TRAIL = 0.04
STOP = 0.025
COOLDOWN = 8
LAST_ENTRY_STEP = 264
FALLBACK_STEP = 256
HOLD = {"action": "hold"}


class Asset:
    __slots__ = ("count", "fast", "slow", "held", "pending", "entry", "peak", "cool_until")

    def __init__(self):
        self.count = 0
        self.fast = None
        self.slow = None
        self.held = False
        self.pending = None
        self.entry = 0.0
        self.peak = 0.0
        self.cool_until = -1


assets = {}
first_t = None
traded = False


def decide(line):
    global first_t, traded
    try:
        candle = json.loads(line)
        name = candle["asset"]
        t = candle["t"]
        close = int(candle["close"])
        open_price = int(candle["open"])
        if not isinstance(name, str) or type(t) is not int or close <= 0 or open_price <= 0:
            return HOLD
    except Exception:
        return HOLD

    if first_t is None:
        first_t = t
    step = (t - first_t) // STEP_MS
    state = assets.setdefault(name, Asset())

    if state.pending is not None:
        side, decided_t = state.pending
        if t == decided_t + STEP_MS:
            state.held = side == "buy"
            traded = True
            if side == "buy":
                state.entry = float(open_price)
                state.peak = float(open_price)
        state.pending = None

    price = float(close)
    if state.fast is None:
        state.fast = price
        state.slow = price
    else:
        state.fast += (2 / (FAST + 1)) * (price - state.fast)
        state.slow += (2 / (SLOW + 1)) * (price - state.slow)
    state.count += 1

    if state.held:
        state.peak = max(state.peak, price)
        faded = state.fast < state.slow
        trailed = price < state.peak * (1 - TRAIL)
        stopped = state.entry > 0 and price < state.entry * (1 - STOP)
        if faded or trailed or stopped:
            state.pending = ("sell", t)
            state.cool_until = step + COOLDOWN
            state.peak = 0.0
            return {"action": "sell", "pct": 100}
        return HOLD

    if step < state.cool_until or state.count <= WARMUP:
        return HOLD

    trending = state.fast > state.slow * (1 + THRESHOLD) and price > state.fast
    if trending and step <= LAST_ENTRY_STEP:
        state.pending = ("buy", t)
        state.entry = price
        state.peak = price
        return {"action": "buy", "pct": BUY_PCT}

    if not traded and name == "ETH" and FALLBACK_STEP <= step <= 285:
        state.pending = ("buy", t)
        state.entry = price
        state.peak = price
        return {"action": "buy", "pct": 20}

    return HOLD


def main():
    out = sys.stdout
    for raw in sys.stdin.buffer:
        line = raw.decode("utf-8", errors="replace").strip()
        out.write(json.dumps(decide(line), separators=(",", ":")) + "\n")
        out.flush()


if __name__ == "__main__":
    main()
