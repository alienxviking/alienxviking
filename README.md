<img src="./assets/hero.svg" width="100%" alt="Snehangshu Roy, systems and AI engineer. Third-year CS student in Bengaluru. Open to contract work."/>

**[Portfolio](https://snehangshu-roy-portfolio.vercel.app/)** · **[LinkedIn](https://www.linkedin.com/in/snehangshu-roy/)** · **[X](https://x.com/SnehangshuRoy15)** · **[snehangshu.roy.mail@gmail.com](mailto:snehangshu.roy.mail@gmail.com)**

## This README is a stock exchange

You can trade me. Press a button, submit the issue it opens, and a C++ matching engine fills your order, moves the price and redraws the book.

<img src="./exchange/book.svg" width="100%" alt="Live order book for $ROY: last price, recent trades and the five best prices on each side"/>

<p align="center">
  <a href="https://github.com/alienxviking/alienxviking/issues/new?title=buy%2010&body=Submit%20this%20issue%20to%20send%20your%20order."><img src="./assets/buy.svg" width="32%" alt="Buy 10"/></a>
  <a href="https://github.com/alienxviking/alienxviking/issues/new?title=sell%2010&body=Submit%20this%20issue%20to%20send%20your%20order."><img src="./assets/sell.svg" width="32%" alt="Sell 10"/></a>
  <a href="https://github.com/alienxviking/alienxviking/issues/new?title=buy%205%20at%2099.80&body=Change%20the%20title%20to%20the%20order%20you%20want%2C%20like%20%22sell%203%20at%20100.40%22%2C%20then%20submit."><img src="./assets/limit.svg" width="32%" alt="Set your own price"/></a>
</p>

<details>
<summary>How it works</summary>
<br>

- The price levels run on the flat-array book from [limit-order-book](https://github.com/alienxviking/limit-order-book), which I built with Saniya Patil. [`engine.cpp`](exchange/engine.cpp) adds matching, accounts and a house that always quotes both sides.
- Every order is a line in [`orders.csv`](exchange/orders.csv). The market is rebuilt by replaying that file, so anyone can check the price.
- A price you set waits in the book until another visitor trades with you.
- Buying pushes the price up and selling pushes it down, but a [test](exchange/test.py) checks that you can't profit by trading against yourself.
- It's play money. Orders are 1 to 25 units, 10 a day each.

</details>

## Work

<a href="https://github.com/alienxviking/quant"><img src="./assets/quant.svg" width="100%" alt="quant, in Rust: zero satoshi between 14 days of live paper trading and a backtest of the same 14 days"/></a>

[**quant**](https://github.com/alienxviking/quant) is a trading platform where backtest, paper and live run the same code, and only the data source and the venue change. It's about 80,800 lines of Rust with 917 tests, and it captured 97.9 million market-data frames in that run with none missing. Next is live trading with a very small amount of money.

<img src="./assets/azaro.svg" width="100%" alt="AZARO, in Rust: a voice assistant that runs my Windows laptop, with the speech and language models on its own GPU"/>

**AZARO** is a voice assistant that runs my Windows laptop: apps, files, windows, settings and my phone. Speech recognition and the language model run on the laptop, and risky actions wait for my approval. It's about 100,000 lines of Rust with 918 tests. The code is private for now, but I'm happy to demo it.

<a href="https://github.com/search?q=author%3Aalienxviking+is%3Apr+is%3Amerged+-user%3Aalienxviking+-user%3Alakshay776&type=pullrequests"><img src="./assets/oss.svg" width="100%" alt="29 pull requests merged upstream: typeshed 17, Gutenberg 7, PyRIT 3, XGBoost 1, DeepLense 1"/></a>

Merged into Python's type stubs, the WordPress editor, Microsoft's AI red-teaming toolkit, XGBoost and ML4SCI. In review: [ruff](https://github.com/astral-sh/ruff/pull/31539), [Plane](https://github.com/makeplane/plane/pull/10531) and [GitNexus](https://github.com/abhigyanpatwari/GitNexus/pull/4827).

<p align="center">
  <a href="https://ruckus-game.vercel.app"><img src="./assets/ruckus.svg" width="49%" alt="Ruckus: 42 party games in the browser. Send a link, no sign-up."/></a>
  <a href="https://github.com/alienxviking/redpen"><img src="./assets/redpen.svg" width="49%" alt="RedPen: AI marking that has to box the mistake and quote it"/></a>
</p>
<p align="center">
  <a href="https://github.com/alienxviking/limit-order-book"><img src="./assets/orderbook.svg" width="49%" alt="Order book in C++: cancels an order in 38.3 ns, against 201.6 ns for std::map and 471.2 ns for a heap"/></a>
  <a href="https://github.com/alienxviking/due"><img src="./assets/due.svg" width="49%" alt="Due: my batch's deadlines on one board, with push reminders 24 hours and 2 hours before"/></a>
</p>

| Also built | |
|---|---|
| [**TripBoard**](https://github.com/alienxviking/tripboard) | A small app taken all the way to production: Terraform, EKS, Helm, Argo CD, and CI that blocks on security scans |
| [**sift**](https://github.com/alienxviking/sift) | Document search that merges keyword and semantic results. [Live](https://sift-docprocess.vercel.app/) |
| [**web-automation-agent**](https://github.com/alienxviking/web-automation-agent) | A browser agent that decides where to click from screenshots |
| [**nexo**](https://github.com/alienxviking/nexo) | Real-time chat that scales out over Redis pub/sub. [Live](https://nexo-chatapp.vercel.app) |
| [**search-typeahead**](https://github.com/alienxviking/search-typeahead) | Autocomplete over Wikipedia titles, with a trie and three Redis nodes |

**I mostly use** Rust, C++, Python, TypeScript and Java, with Postgres, Redis, Next.js, FastAPI, Docker, Kubernetes, Terraform and AWS.

**Have something hard to build?** [Email me](mailto:snehangshu.roy.mail@gmail.com). I'm open to contract work.
