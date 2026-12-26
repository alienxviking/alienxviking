// Replays orders.csv and prints the state of the $ROY market as JSON.
//
// Price levels, best bid/ask and depth come from ArrayBook, the flat-array book in
// github.com/alienxviking/limit-order-book (with Saniya Patil). ArrayBook adds and cancels but
// doesn't match, so matching, the house and the accounts live here.
//
// ArrayBook only rests bids below 100.00 and asks above it. The market price moves, so the book
// is kept in ticks relative to the current mid and rebuilt when the mid changes.
//
// Money is integer ticks (0.01) everywhere.

#define ORDER_TABLE_INIT_CAP 1024
#include "array_book.hpp"

#include <algorithm>
#include <fstream>
#include <iostream>
#include <map>
#include <memory>
#include <sstream>
#include <string>

constexpr int START = 10000;      // $ROY opens at 100.00
constexpr int FLOOR = 6000;       // the mid never goes below 60.00
// Every unit bought moves the mid up 0.01, every unit sold moves it back. The house shows about 5
// units per 0.05, so walking the book costs at least what the move gives back: nobody profits by
// trading against their own footprint (test.py checks this).
constexpr int HOUSE_LEVELS = 8;
constexpr int HOUSE_STEP = 5;
constexpr int MAX_AWAY = 1000;    // a limit must be within 10.00 of the mid
constexpr int ANY = 0;            // market order

struct Order {
    uint64_t id;
    std::string who;  // empty = the house
    bool buy;
    int px;
    int qty;
    int issue;
};

struct Fill { std::string taker, maker; bool taker_buys; int px, qty, issue; };
struct Account { long pos = 0, cash = 0; };
struct Result { int filled = 0; long cost = 0; int resting = 0; bool too_far = false; };

class Market {
public:
    std::vector<Fill> fills;
    std::map<std::string, Account> accounts;
    std::map<int, Result> results;
    std::vector<int> history{START};
    std::vector<Order> live;  // oldest first, so scanning it gives time priority

    Market() { requote(); }

    int mid() const { return std::max(FLOOR, START + static_cast<int>(flow_)); }

    void submit(const std::string& who, bool buy, int qty, int limit, int issue) {
        Result& r = results[issue];
        if (limit != ANY && std::abs(limit - mid()) > MAX_AWAY) { r.too_far = true; return; }

        Order o{next_id_++, who, buy, limit, qty, issue};
        while (o.qty > 0) {
            BBO b = book_->get_bbo();
            if (buy ? !b.has_ask : !b.has_bid) break;
            int px = from_book(buy ? b.ask_price : b.bid_price);
            if (limit != ANY && (buy ? px > limit : px < limit)) break;

            auto m = std::find_if(live.begin(), live.end(),
                                  [&](const Order& x) { return x.buy != buy && x.px == px; });
            int q = std::min(o.qty, m->qty);
            trade(o, *m, px, q);
            o.qty -= q;
            // partial fills keep their place: the id and position in `live` don't change
            book_->cancel_order(m->id);
            m->qty -= q;
            if (m->qty == 0) live.erase(m);
            else book_->add_order(m->id, side(m->buy), to_book(px), m->qty);
        }
        if (o.qty > 0 && limit != ANY) live.push_back(o);

        requote();
        history.push_back(mid());
    }

    std::vector<Level> depth(bool bids, int n) const { return bids ? book_->get_bids(n) : book_->get_asks(n); }
    int from_book(double price) const { return to_tick(price) - 10000 + centre_; }

private:
    std::unique_ptr<ArrayBook> book_;
    int centre_ = START;
    long flow_ = 0;
    uint64_t next_id_ = 1;

    static Side side(bool buy) { return buy ? Side::Buy : Side::Sell; }
    double to_book(int px) const { return to_price(px - centre_ + 10000); }

    void trade(const Order& taker, const Order& maker, int px, int q) {
        settle(taker, px, q);
        settle(maker, px, q);
        flow_ += taker.buy ? q : -q;
        fills.push_back({taker.who, maker.who, taker.buy, px, q, taker.issue});
    }

    void settle(const Order& o, int px, int q) {
        Account& a = accounts[o.who];
        a.pos += o.buy ? q : -q;
        a.cash += o.buy ? -long(px) * q : long(px) * q;
        if (o.issue) { results[o.issue].filled += q; results[o.issue].cost += long(px) * q; }
    }

    // The house pulls its quotes, fills any visitor order the new mid has reached, and quotes again.
    void requote() {
        live.erase(std::remove_if(live.begin(), live.end(), [](const Order& o) { return o.who.empty(); }), live.end());
        while (true) {
            int m = mid();
            auto hit = std::find_if(live.begin(), live.end(),
                                    [&](const Order& o) { return o.buy ? o.px >= m : o.px <= m; });
            if (hit == live.end()) break;
            Order o = *hit;
            live.erase(hit);
            trade(o, Order{0, "", !o.buy, o.px, o.qty, 0}, o.px, o.qty);
        }
        centre_ = mid();
        for (int k = 1; k <= HOUSE_LEVELS; ++k)
            for (bool buy : {true, false}) {
                int px = centre_ + (buy ? -k : k) * HOUSE_STEP;
                int qty = 3 + (px * 7 + k * 11) % 5;
                live.push_back({next_id_++, "", buy, px, qty, 0});
            }
        book_ = std::make_unique<ArrayBook>();
        live.erase(std::remove_if(live.begin(), live.end(), [&](const Order& o) {
            return !book_->add_order(o.id, side(o.buy), to_book(o.px), o.qty);  // outside the 50.00 band
        }), live.end());
    }
};

int main(int argc, char** argv) {
    if (argc != 2) { std::cerr << "usage: engine orders.csv\n"; return 2; }
    std::ifstream in(argv[1]);
    if (!in) { std::cerr << "can't open " << argv[1] << "\n"; return 2; }

    Market m;
    std::string line;
    std::getline(in, line);  // header
    while (std::getline(in, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (line.empty()) continue;
        std::stringstream s(line);
        std::string issue, date, who, side, qty, px;
        std::getline(s, issue, ','); std::getline(s, date, ','); std::getline(s, who, ',');
        std::getline(s, side, ',');  std::getline(s, qty, ',');  std::getline(s, px, ',');
        m.submit(who, side == "buy", std::stoi(qty), px.empty() ? ANY : std::stoi(px), std::stoi(issue));
    }

    for (const Order& o : m.live) if (o.issue) m.results[o.issue].resting = o.qty;

    // logins are checked against [A-Za-z0-9-] before they reach orders.csv, so no escaping is needed
    auto sep = [first = true](bool reset = false) mutable -> const char* {
        if (reset) { first = true; return ""; }
        if (first) { first = false; return ""; }
        return ",";
    };
    std::cout << "{\"mid\":" << m.mid();
    for (bool bids : {true, false}) {
        std::cout << (bids ? ",\"bids\":[" : ",\"asks\":["); sep(true);
        for (const Level& l : m.depth(bids, 100)) {
            int px = m.from_book(l.price), visitors = 0;
            for (const Order& o : m.live) if (o.px == px && !o.who.empty()) visitors += o.qty;
            std::cout << sep() << "[" << px << "," << l.qty << "," << visitors << "]";
        }
        std::cout << "]";
    }
    std::cout << ",\"history\":["; sep(true);
    for (int h : m.history) std::cout << sep() << h;
    std::cout << "],\"fills\":["; sep(true);
    for (const Fill& f : m.fills)
        std::cout << sep() << "{\"taker\":\"" << f.taker << "\",\"maker\":\"" << f.maker << "\",\"side\":\""
                  << (f.taker_buys ? "buy" : "sell") << "\",\"px\":" << f.px << ",\"qty\":" << f.qty
                  << ",\"issue\":" << f.issue << "}";
    std::cout << "],\"accounts\":{"; sep(true);
    for (const auto& [who, a] : m.accounts)
        std::cout << sep() << "\"" << who << "\":{\"pos\":" << a.pos << ",\"cash\":" << a.cash
                  << ",\"pnl\":" << a.cash + a.pos * m.mid() << "}";
    std::cout << "},\"results\":{"; sep(true);
    for (const auto& [issue, r] : m.results)
        std::cout << sep() << "\"" << issue << "\":{\"filled\":" << r.filled << ",\"cost\":" << r.cost
                  << ",\"resting\":" << r.resting << ",\"too_far\":" << (r.too_far ? "true" : "false") << "}";
    std::cout << "}}\n";
}
