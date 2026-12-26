"""Takes the open order issues, runs them through the engine and redraws the book.

    python trade.py pending.json ENGINE    pending.json is `gh issue list --json number,title,author,createdAt`
    python trade.py --draw ENGINE          only redraw

Writes orders.csv, book.svg and replies.json ([{number, body}]). Titles are untrusted: nothing
from one is used unless the whole title matches ORDER.
"""
import csv, json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
JOURNAL, BOOK, REPLIES = HERE / "orders.csv", HERE / "book.svg", HERE / "replies.json"
ORDER = re.compile(r"(buy|sell) ([0-9]{1,3})(?: at ([0-9]{1,4}(?:\.[0-9]{1,2})?))?", re.I)
LOGIN = re.compile(r"[A-Za-z0-9-]{1,39}")
MAX_QTY, PER_DAY = 25, 10
HELP = "Orders look like `buy 10`, `sell 3` or `buy 5 at 99.80`, for 1 to 25 units."


def ticks(price):
    whole, _, cents = price.partition(".")
    return int(whole) * 100 + int(cents.ljust(2, "0") or 0)


def accept(issues, journal):
    """Appends the valid orders to journal (a list of rows) and returns {issue: refusal} for the rest."""
    done = {int(r[0]) for r in journal}
    refused = {}
    for it in sorted(issues, key=lambda i: i["number"]):
        n, who, day = int(it["number"]), it["author"]["login"], it["createdAt"][:10]
        if n in done:
            continue
        m = ORDER.fullmatch(it["title"].strip())
        if not re.match(r"(buy|sell)\b", it["title"].strip(), re.I) or not LOGIN.fullmatch(who):
            continue  # an ordinary issue, or a bot: not ours to touch
        if not m or not 1 <= int(m[2]) <= MAX_QTY:
            refused[n] = f"I couldn't read that as an order. {HELP}"
        elif sum(r[1] == day and r[2] == who for r in journal) >= PER_DAY:
            refused[n] = f"That's {PER_DAY} orders today, which is the limit. The market opens for you again tomorrow (UTC)."
        else:
            journal.append([str(n), day, who, m[1].lower(), str(int(m[2])), str(ticks(m[3])) if m[3] else ""])
    return refused


def replay(engine):
    return json.loads(subprocess.run([engine, str(JOURNAL)], capture_output=True, text=True, check=True).stdout)


def reply(row, state):
    from render import money, signed
    n, _, who, side, qty, _ = row
    r, a = state["results"][n], state["accounts"].get(who, {"pos": 0, "pnl": 0})
    if r["too_far"]:
        return f"Refused: a price has to be within 10.00 of the market, which is at {money(state['mid'])}."
    verb = "Bought" if side == "buy" else "Sold"
    said = []
    if r["filled"]:
        said.append(f"{verb} {r['filled']} at an average of {money(round(r['cost'] / r['filled']))}.")
    if r["resting"]:
        said.append(f"{r['resting']} waiting in the book at your price. They fill when somebody trades with you.")
    said.append(f"$ROY is at {money(state['mid'])}. You hold {a['pos']}, and you're {signed(a['pnl'])} overall.")
    said.append("[Back to the book](https://github.com/alienxviking) (GitHub can take up to five minutes to show the new picture).")
    return "\n\n".join(said)


def main():
    from render import draw
    source, engine = sys.argv[1], str(Path(sys.argv[2]).resolve())
    with JOURNAL.open(newline="") as f:
        header, *journal = list(csv.reader(f))
    issues = [] if source == "--draw" else json.loads(Path(source).read_text(encoding="utf-8"))
    refused = accept(issues, journal)
    with JOURNAL.open("w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([header, *journal])

    state = replay(engine)
    canvas = draw(state)
    BOOK.write_text(canvas.svg(), encoding="utf-8", newline="\n")
    numbers = {str(i["number"]) for i in issues}
    replies = [{"number": n, "body": b} for n, b in refused.items()]
    # an order that's already in the journal but whose issue is still open gets its reply again
    replies += [{"number": int(r[0]), "body": reply(r, state)} for r in journal if r[0] in numbers]
    REPLIES.write_text(json.dumps(replies), encoding="utf-8")


if __name__ == "__main__":
    main()
