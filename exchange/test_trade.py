"""Checks order parsing and that the drawing never collides. Usage: python test_trade.py ./engine"""
import random, sys
from pathlib import Path

import render, trade

mk = lambda n, title, who="ann", day="2026-12-26": {"number": n, "title": title, "author": {"login": who}, "createdAt": day + "T00:00:00Z"}

j = []
refused = trade.accept([
    mk(1, "buy 10"), mk(2, "SELL 3 at 100.5"), mk(3, "buy 0"), mk(4, "buy 26"), mk(5, "Your README is broken"),
    mk(6, "buy 5; rm -rf /"), mk(7, "buy 5 at 99.80\nx"), mk(8, "buy 5", who="app/bot"), mk(9, "buy 1 at 99"), mk(10, "buyer beware"),
], j)
assert j == [["1", "2026-12-26", "ann", "buy", "10", ""], ["2", "2026-12-26", "ann", "sell", "3", "10050"], ["9", "2026-12-26", "ann", "buy", "1", "9900"]], j
assert set(refused) == {3, 4, 6, 7}
assert trade.accept([mk(1, "buy 10")], j) == {} and len(j) == 3, "an order was taken twice"
j = []
refused = trade.accept([mk(i, "buy 1") for i in range(1, 13)] + [mk(20, "buy 1", day="2026-12-27")], j)
assert set(refused) == {11, 12} and len(j) == 11

rng, names = random.Random(3), ["a", "ann", "W" * 39, "some-long-login-name"]
for n in (0, 1, 2, 5, 40, 200):
    rows = [[str(i), "d", rng.choice(names), rng.choice(["buy", "buy", "sell"]), str(rng.randint(1, 25)), rng.choice(["", "", "10010", "9990"])] for i in range(1, n + 1)]
    path = Path(__file__).with_name("pending.json")
    path.write_text("issue,date,login,side,qty,limit_ticks\n" + "".join(",".join(r) + "\n" for r in rows))
    trade.JOURNAL = path
    state = trade.replay(str(Path(sys.argv[1]).resolve()))
    assert not (p := render.draw(state).problems()), (n, p)
    for r in rows:
        trade.reply(r, state)
    path.unlink()
print("orders and drawing: ok")
