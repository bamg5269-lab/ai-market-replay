"""Offline OHLC replay with explicit decision boundaries and synthetic-data demo."""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Iterable
import csv
import json
import argparse

@dataclass(frozen=True)
class Candle:
    closed_at: datetime
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal

class Replay:
    """Expose only closed bars; decisions cannot be recorded twice per step.

    This is a replay primitive, not a sandbox for untrusted strategies.
    No orders, network connections, or market data downloads are implemented.
    """
    def __init__(self, candles: Iterable[Candle], interval: timedelta):
        self._bars = tuple(candles)
        if interval <= timedelta(0) or not self._bars:
            raise ValueError('positive interval and nonempty data required')
        for i, c in enumerate(self._bars):
            if c.closed_at.tzinfo is None or c.closed_at.utcoffset() != timedelta(0):
                raise ValueError('UTC timestamps required')
            prices = (c.open, c.high, c.low, c.close)
            if not all(p.is_finite() and p > 0 for p in prices):
                raise ValueError('prices must be finite and positive')
            if not (c.low <= min(c.open, c.close) <= max(c.open, c.close) <= c.high):
                raise ValueError('invalid OHLC')
            if i and c.closed_at - self._bars[i-1].closed_at != interval:
                raise ValueError('gap, duplicate or unordered timestamp')
        self._index = 0
        self._recorded = False
        self._journal = []

    def advance(self):
        if self._index and not self._recorded:
            raise RuntimeError('record a decision before advancing')
        if self._index >= len(self._bars):
            raise StopIteration
        self._index += 1
        self._recorded = False
        return self._bars[:self._index]

    def decide(self, action: str):
        if not self._index or self._recorded:
            raise RuntimeError('no pending decision')
        if action not in {'LONG', 'SHORT', 'HOLD'}:
            raise ValueError('invalid research label')
        self._journal.append({'closed_at': self._bars[self._index-1].closed_at.isoformat(), 'action': action})
        self._recorded = True

    @property
    def journal(self):
        return tuple(dict(x) for x in self._journal)

def load_csv(path):
    with open(path, newline='', encoding='utf-8') as f:
        return [Candle(datetime.fromisoformat(r['closed_at'].replace('Z', '+00:00')),
                       *(Decimal(r[k]) for k in ('open', 'high', 'low', 'close')))
                for r in csv.DictReader(f)]

def demo():
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    return [Candle(start + timedelta(minutes=5*(i+1)), Decimal(100+i), Decimal(102+i), Decimal(99+i), Decimal(101+i)) for i in range(6)]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--csv', help='CSV with UTC close timestamps and OHLC')
    p.add_argument('--minutes', type=int, default=5)
    args = p.parse_args()
    if not args.csv and args.minutes != 5:
        p.error('synthetic demo uses five-minute bars')
    engine = Replay(load_csv(args.csv) if args.csv else demo(), timedelta(minutes=args.minutes))
    while True:
        try:
            engine.advance()
        except StopIteration:
            break
        engine.decide('HOLD')
    print(json.dumps(engine.journal, indent=2))

if __name__ == '__main__':
    main()
