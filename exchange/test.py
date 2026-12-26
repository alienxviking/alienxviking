"""Random orders through the real engine, checking what must always hold. Usage: python test.py ./engine"""
import json, os, random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

ENGINE = os.path.abspath(sys.argv[1])


def run(orders):
    with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
        f.write("issue,date,login,side,qty,limit_ticks\n")
        for i, (who, side, qty, px) in enumerate(orders, 1):
            f.write(f"{i},d,{who},{side},{qty},{px}\n")
    try:
        out = subprocess.run([ENGINE, f.name], capture_output=True, text=True, check=True).stdout
    finally:
        os.unlink(f.name)
    return json.loads(out)


def random_orders(rng, n, traders):
    mid, orders = 10000, []
    for _ in range(n):
        limit = "" if rng.random() < 0.5 else mid + rng.randint(-60, 60)
        orders.append((rng.choice(traders), rng.choice(["buy", "sell"]), rng.randint(1, 25), limit))
    return orders


def check(orders):
    s = run(orders)
    assert s == run(orders), "same journal, different market"
    assert sum(a["pos"] for a in s["accounts"].values()) == 0, "units appeared from nowhere"
    assert sum(a["cash"] for a in s["accounts"].values()) == 0, "money appeared from nowhere"
    assert all(p < s["mid"] and 0 <= v <= q for p, q, v in s["bids"])
    assert all(p > s["mid"] and 0 <= v <= q for p, q, v in s["asks"])
    for i, (who, side, qty, px) in enumerate(orders, 1):
        r = s["results"][str(i)]
        assert r["filled"] + r["resting"] <= qty
        if px != "" and r["filled"]:
            avg = r["cost"] / r["filled"]
            assert avg <= px if side == "buy" else avg >= px, "filled through its limit"
        if px != "" and not r["too_far"]:
            assert r["filled"] + r["resting"] == qty, "part of a limit order vanished"
        if px == "":
            assert r["filled"] == qty, "the house ran out of quotes"
    return s


rng = random.Random(7)
crowds = [random_orders(rng, rng.randint(1, 60), ["ann", "bob", "cy", "dee-2"]) for _ in range(150)]

# one trader alone with the house, only market orders, ending flat: must never come out ahead
round_trips = []
for _ in range(400):
    pos, orders = 0, []
    for _ in range(rng.randint(1, 12)):
        q = rng.randint(1, 25)
        side = rng.choice(["buy", "sell"])
        orders.append(("ann", side, q, ""))
        pos += q if side == "buy" else -q
    while pos:
        q = min(25, abs(pos))
        orders.append(("ann", "sell" if pos > 0 else "buy", q, ""))
        pos -= q if pos > 0 else -q
    round_trips.append(orders)

with ThreadPoolExecutor(6) as pool:
    list(pool.map(check, crowds))
    for orders, s in zip(round_trips, pool.map(check, round_trips)):
        pnl = s["accounts"]["ann"]["pnl"]
        assert pnl <= 0, f"free money: {pnl} from {orders}"
print("exchange: ok")
