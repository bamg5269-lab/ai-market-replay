# AI Market Replay

An early-stage, dependency-free Python research utility for stepping through closed OHLC bars and recording one research decision per step. It is intended for reproducible experiments, not live trading.

## Quick start

Python 3.10+; no API key, external data or packages required.

```sh
python replay.py
python -m unittest discover -s tests -v
```

The default demo uses six invented five-minute candles, with HOLD labels only. For your own lawfully obtained data:

```sh
python replay.py --csv my_data.csv --minutes 5
```

CSV header: `closed_at,open,high,low,close`. Timestamps must represent candle **closing** times in UTC, e.g. `2025-01-01T00:05:00Z`. Bars must be contiguous, ordered, positive and internally consistent. Session breaks are not yet supported.

## Scope and limitations

- Exposes progressively larger immutable closed-bar views; refuses advancing with an unrecorded decision.
- Research labels are not orders or fills. No costs, execution simulation, persistent journal, AI integration, or performance claims.
- A Python object is not a security boundary: an untrusted agent with process access can inspect hidden attributes or files. Separate data and agent processes are needed for rigorous blind tests.
- The demo is synthetic, and adoption or community impact has not been established.
- No private trading code or market data is included.

Contributions that improve timestamp validation, process isolation and reproducibility are welcome. Please include tests and avoid submitting secrets or restricted datasets.

## License

MIT. See LICENSE.
