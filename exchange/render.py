"""Draws book.svg from the engine's JSON."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "art"))
from canvas import DIM, HOT, INK, PANEL, SOFT, Canvas  # noqa: E402

OPEN = 10000
ROWS = 5


def money(ticks):
    return f"{ticks / 100:.2f}"


def signed(ticks):
    return ("+" if ticks >= 0 else "-") + money(abs(ticks))


def short(login, n=14):
    return login if len(login) <= n else login[:n - 2] + ".."


def tape(fills):
    """One line per order, newest first: an order that hit several levels is still one trade."""
    trades = {}
    for f in fills:
        if not f["taker"]:
            continue
        t = trades.setdefault(f["issue"], {"who": f["taker"], "side": f["side"], "qty": 0, "cost": 0})
        t["qty"] += f["qty"]
        t["cost"] += f["qty"] * f["px"]
    return list(trades.values())[::-1]


def leaders(accounts):
    ranked = sorted(((a["pnl"], who) for who, a in accounts.items() if who), key=lambda p: (-p[0], p[1]))
    return [(who, pnl) for pnl, who in ranked]


def draw(state):
    mid = state["mid"]
    c = Canvas(1200, 640, f"Live order book for $ROY, last price {money(mid)}. Play money.")
    c.css.append("@keyframes grow{from{transform:scaleX(0)}}.g{transform-box:fill-box;transform-origin:0 50%;animation:grow .9s cubic-bezier(.16,1,.3,1) backwards}"
                 "@keyframes blink{50%{opacity:.25}}.b{animation:blink 2s steps(1) infinite}")

    # left: price, history, trades
    c.text(40, 74, "$ROY", 40, INK, "D")
    c.text(560, 72, "play money", 28, SOFT, anchor="end")
    c.text(36, 190, money(mid), 118, INK, "D")
    c.text(40, 238, f"{signed(mid - OPEN)} since it opened at {money(OPEN)}", 28, HOT if mid < OPEN else SOFT)

    pts = state["history"][-120:]
    if len(pts) < 2:
        pts = pts * 2
    lo, hi = min(pts), max(pts)
    span = max(hi - lo, 20)
    ys = [370 - ((p - (lo + hi) / 2) / span) * 84 for p in pts]
    step = 508 / (len(pts) - 1)
    d = f"M40 {ys[0]:.1f}" + "".join(f"H{40 + i * step:.1f}V{y:.1f}" for i, y in enumerate(ys) if i)
    c.rect(40, 318, 520, 104, PANEL, 'rx="4"')
    c.add(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="4"/>')
    c.add(f'<circle class="b" cx="548" cy="{ys[-1]:.1f}" r="8" fill="{HOT}"/>')
    c.text(40, 298, "Price, order by order", 24, SOFT)

    trades = tape(state["fills"])
    c.text(40, 474, "Last trades", 24, SOFT)
    if not trades:
        c.text(40, 520, "None yet. The first one is yours.", 30, INK)
    for i, t in enumerate(trades[:3]):
        verb = "bought" if t["side"] == "buy" else "sold"
        c.text(40, 516 + i * 42, f'{short(t["who"])} {verb} {t["qty"]} at {money(round(t["cost"] / t["qty"]))}', 24, INK if i == 0 else SOFT, "M")

    # right: the book, dim for the house and solid for visitors
    asks, bids = state["asks"][:ROWS][::-1], state["bids"][:ROWS]
    top = max(q for _, q, _ in asks + bids)
    scale = 330 / max(top, 12)
    c.text(640, 72, "Sellers", 28, HOT)
    c.text(1160, 72, "solid = visitors", 28, SOFT, anchor="end")
    y = 84
    for k, (px, qty, visitors) in enumerate(asks + bids):
        ask = k < len(asks)
        if k == len(asks):
            c.rect(640, y + 7, 520, 2, DIM)
            c.text(640, y + 44, "Buyers", 28, INK)
            y += 54
        col = HOT if ask else INK
        c.text(640, y + 32, money(px), 28, col, "M")
        delay = f'style="animation-delay:{k * .05:.2f}s"'
        c.rect(770, y + 6, qty * scale, 34, col, f'fill-opacity=".28" class="g" {delay}')
        if visitors:
            c.rect(770, y + 6, visitors * scale, 34, col, f'class="g" {delay}')
        c.text(1160, y + 32, str(qty), 28, SOFT, "M", "end")
        y += 44

    best = leaders(state["accounts"])
    if best:
        who, pnl = best[0]
        c.text(640, 616, f"Top trader: {short(who, 18)} {signed(pnl)}", 24, SOFT, "M")
    else:
        c.text(640, 616, "Top trader: nobody yet", 24, SOFT, "M")
    return c
