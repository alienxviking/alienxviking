"""Draws every image in assets/ except the live market. Run: python art/make.py"""
import sys
from pathlib import Path
from canvas import BG, CAP, DIM, HOT, INK, PANEL, SOFT, Canvas, fit, width

ASSETS = Path(__file__).parent.parent / "assets"
EASE = "cubic-bezier(.16,1,.3,1)"
DRAW = "@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}"
GROW = "@keyframes grow{from{transform:scaleX(0)}to{transform:none}}.grow{transform-box:fill-box;transform-origin:0 50%;animation:grow 1.1s " + EASE + " backwards}"


def striped(c, cid, x, y, s, size, rows, delay):
    """Letters built from horizontal bars that slide in from both sides, like orders filling a book."""
    c.clip_text(cid, x, y, s, size)
    top, h, w = y - size * (CAP + 0.02), size * (CAP + 0.04), width(s, size, "D")
    step = h / rows
    bars = "".join(
        f'<rect class="{"l" if i % 2 else "r"}" style="animation-delay:{delay + i * 0.05:.2f}s" x="{x - 4:.1f}" y="{top + i * step:.1f}" '
        f'width="{w + 8:.1f}" height="{step - 2.5:.1f}" fill="{INK}"/>' for i in range(rows))
    sweep = f'<rect class="sweep" style="--h:{h:.1f}px" x="{x - 4:.1f}" y="{top:.1f}" width="{w + 8:.1f}" height="{step - 2.5:.1f}" fill="{HOT}"/>'
    c.css.append(f"#{cid}s .sweep{{animation:{cid}w 7s steps({rows}) {delay + 1.6:.1f}s infinite backwards}}"
                 f"@keyframes {cid}w{{0%{{transform:none;opacity:1}}30%{{transform:translateY({h:.1f}px);opacity:1}}31%,100%{{transform:translateY({h:.1f}px);opacity:0}}}}")
    c.add(f'<g id="{cid}s" clip-path="url(#{cid})">{bars}{sweep}</g>')


def hero():
    size, size2 = fit("SNEHANGSHU", 1120), fit("ROY", 600)
    y1 = 112 + size * CAP
    y2 = y1 + 40 + size2 * CAP
    c = Canvas(1200, round(y2 + 44), "Snehangshu Roy, systems and AI engineer. Open to contract work.")
    c.css.append(f".l,.r{{animation:1.1s {EASE} backwards}}.l{{animation-name:l}}.r{{animation-name:r}}"
                 "@keyframes l{from{transform:translateX(-1200px)}}@keyframes r{from{transform:translateX(1200px)}}"
                 ".sweep{opacity:0}")
    c.text(40, 66, "Systems + AI engineer", 32, SOFT)
    c.text(1160, 66, "Open to contract work", 32, HOT, anchor="end")
    striped(c, "a", 40, y1, "SNEHANGSHU", size, 9, 0)
    striped(c, "b", 40, y2, "ROY", size2, 15, 0.35)
    c.para(690, y2 - 132, "Third-year CS student in Bengaluru. I build trading systems in Rust and C++, AI tools, and games you can join from a link.", 32, 470)
    return c


def button(label, fill, ink, outline=False):
    c = Canvas(392, 100, label, bg=fill)
    if outline:
        c.add(f'<rect x="2" y="2" width="388" height="96" rx="9" fill="none" stroke="{SOFT}" stroke-width="3"/>')
    c.text(196, 64, label, 38, ink, "D", "middle")
    return c


def quant():
    c = Canvas(1200, 470, "quant: 14 days of live paper trading matched the backtest to the satoshi.")
    c.text(40, 74, "quant", 40, INK, "D")
    c.text(1160, 72, "Rust", 32, SOFT, anchor="end")
    c.text(40, 226, "0 SATOSHI", fit("0 SATOSHI", 1120), INK, "D")
    c.para(40, 288, "The gap between 14 days of live paper trading and a backtest of the same 14 days. One strategy binary runs both.", 32, 1120)
    # one path drawn twice: the second line lands exactly on the first
    import random
    rng, x, y, d = random.Random(11), 40, 420, "M40 420"
    while x < 1140:
        x = min(1160, x + rng.randint(18, 46))
        y = max(362, min(438, y + rng.choice([-22, -14, -8, 8, 14, 20])))
        d += f"H{x}V{y}"
    d += "H1160"
    c.css.append(DRAW + f".p{{stroke-dasharray:1;animation:draw 3s ease-out backwards}}"
                 "@keyframes run{to{stroke-dashoffset:-44}}.q{animation:run 1.6s linear infinite}")
    c.add(f'<path class="p" pathLength="1" d="{d}" fill="none" stroke="{INK}" stroke-width="7"/>')
    c.add(f'<path class="q" d="{d}" fill="none" stroke="{HOT}" stroke-width="7" stroke-dasharray="22 22"/>')
    return c


MERGED = [("python/typeshed", 17), ("WordPress/gutenberg", 7), ("microsoft/PyRIT", 3), ("dmlc/xgboost", 1), ("ML4SCI/DeepLense", 1)]


def oss():
    total = sum(n for _, n in MERGED)
    c = Canvas(1200, 470, f"{total} pull requests merged upstream: " + ", ".join(f"{r} {n}" for r, n in MERGED))
    c.text(40, 74, "Open source", 40, INK, "D")
    size = fit(str(total), 500)
    c.text(36, 90 + 40 + size * CAP, str(total), size, INK, "D")
    c.text(40, 440, "merged pull requests", 34, SOFT)
    c.css.append("@keyframes pop{from{opacity:0}}.pop{animation:pop .01s backwards}")
    k = 0
    for i, (repo, n) in enumerate(MERGED):
        y = 66 + i * 84
        c.text(640, y, repo, 30, SOFT, "M")
        for j in range(n):
            c.rect(640 + j * 30.6, y + 16, 24, 24, HOT, f'class="pop" style="animation-delay:{0.3 + k * 0.06:.2f}s"')
            k += 1
    return c


def azaro():
    c = Canvas(1200, 470, "AZARO: a voice assistant that runs my Windows laptop, with the AI on the laptop itself.")
    c.text(1160, 72, "Rust", 32, SOFT, anchor="end")
    size = fit("AZARO", 620)
    y = 60 + size * CAP
    c.text(36, y, "AZARO", size, INK, "D")
    c.para(40, y + 70, "I talk to my laptop and it does the work. The speech and language models run on its own GPU.", 32, 560)
    # a spoken request, then the steps it becomes (real action names)
    c.css.append("@keyframes say{from{opacity:0;transform:translateY(14px)}}.say{animation:say .5s " + EASE + " backwards}")
    c.rect(720, 120, 440, 118, HOT, 'rx="8" class="say" style="animation-delay:.3s"')
    c.text(746, 170, "Find my newest PDF", 32, BG, extra='class="say" style="animation-delay:.4s"')
    c.text(746, 212, "and open it", 32, BG, extra='class="say" style="animation-delay:.4s"')
    for i, step in enumerate(["file.find", "file.open"]):
        top, wait = 262 + i * 84, f'class="say" style="animation-delay:{1.2 + i * .7:.1f}s"'
        c.rect(720, top, 440, 68, PANEL, 'rx="8" ' + wait)
        c.text(746, top + 45, step, 30, INK, "M", extra=wait)
        c.add(f'<path d="M1094 {top + 35}l12 12 24-26" fill="none" stroke="{HOT}" stroke-width="6" {wait}/>')
    return c


def card(name, tech, label):
    c = Canvas(590, 460, label)
    c.text(32, 66, name, 36, INK, "D")
    c.text(558, 64, tech, 28, SOFT, anchor="end")
    return c


def redpen():
    c = card("RedPen", "TypeScript", "RedPen: AI marking where every mark points at a quote.")
    c.rect(32, 100, 526, 210, INK, 'rx="4"')
    for y, ws in [(132, (150, 90, 170)), (172, (70, 200, 120)), (212, (120, 60, 90, 130)), (252, (180, 110))]:
        x = 56
        for w in ws:
            c.rect(x, y, w, 12, "#B9BBBE")
            x += w + 14
    c.css.append(DRAW + ".box{stroke-dasharray:1;animation:draw .9s ease-in-out .8s backwards}@keyframes in{from{opacity:0}}.in{animation:in .3s 1.7s backwards}")
    c.add(f'<path class="box" pathLength="1" d="M131 158H350V198H131Z" fill="none" stroke="{HOT}" stroke-width="6"/>')
    c.text(530, 290, "-1", 64, HOT, "D", "end", extra='class="in"')
    c.para(32, 362, "AI marking that has to box the mistake and quote it. No quote, and the mark gets flagged.", 30, 526)
    return c


def orderbook():
    c = card("Order book", "C++", "Limit order book: median cancel in 38.3 nanoseconds.")
    c.css.append(GROW)
    for i, (name, ns, col) in enumerate([("heap", 471.2, DIM), ("std::map", 201.6, DIM), ("ours", 38.3, HOT)]):
        y = 104 + i * 72
        c.text(32, y + 22, name, 28, INK if col == HOT else SOFT, "M")
        c.text(558, y + 22, f"{ns} ns", 28, INK if col == HOT else SOFT, "M", "end")
        c.rect(32, y + 34, 526 * ns / 471.2, 20, col, f'class="grow" style="animation-delay:{i * .15:.2f}s"')
    c.para(32, 362, "Time to cancel an order. A flat price array, a bitmap and our own hash table.", 30, 526)
    return c


def ruckus():
    c = card("Ruckus", "TypeScript", "Ruckus: 42 party games in the browser.")
    c.text(28, 306, "42", fit("42", 290), INK, "D")
    c.css.append("@keyframes drop{0%{transform:translateY(-330px)}5%,88%{transform:none;opacity:1}94%,100%{transform:none;opacity:0}}.drop{animation:drop 7s cubic-bezier(.5,0,.9,.6) infinite backwards}")
    x = 372
    for i, (dx, col) in enumerate([(0, INK), (14, SOFT), (-10, HOT), (8, INK), (-4, SOFT)]):
        c.rect(x + dx, 270 - i * 40, 160, 36, col, f'class="drop" style="animation-delay:{i * .55:.2f}s"')
    c.para(32, 362, "Party games for friends on different phones. Send a link, no sign-up.", 30, 526)
    return c


def due():
    c = card("Due", "TypeScript", "Due: a deadline board with push reminders 24 hours and 2 hours before.")
    c.css.append("@keyframes ping{0%{transform:translateX(560px)}8%,100%{transform:none}}.ping{animation:ping 1.4s " + EASE + " backwards}")
    for i, (big, small, col, ink) in enumerate([("24h", "Assignment due tomorrow", PANEL, INK), ("2h", "Assignment due tonight", HOT, BG)]):
        y = 104 + i * 104
        c.add(f'<g class="ping" style="animation-delay:{.4 + i * .7:.1f}s">')
        c.rect(32, y, 526, 90, col, 'rx="8"')
        c.text(54, y + 60, big, 42, ink, "D")
        c.text(196, y + 56, small, 28, ink)
        c.add("</g>")
    c.para(32, 362, "My batch's deadlines on one board, with a push before each one is due.", 30, 526)
    return c


IMAGES = {
    "hero": hero, "quant": quant, "azaro": azaro, "oss": oss, "redpen": redpen, "orderbook": orderbook, "ruckus": ruckus, "due": due,
    "buy": lambda: button("BUY 10", INK, BG), "sell": lambda: button("SELL 10", HOT, BG),
    "limit": lambda: button("SET A PRICE", BG, INK, outline=True),
}

if __name__ == "__main__":
    bad = 0
    for name, make in IMAGES.items():
        c = make()
        (ASSETS / f"{name}.svg").write_text(c.svg(), encoding="utf-8", newline="\n")
        for p in c.problems():
            bad += 1
            print(f"{name}: {p}")
    sys.exit(1 if bad else 0)
