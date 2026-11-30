import unittest
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
from replay import Replay, demo

class ReplayTests(unittest.TestCase):
    def engine(self):
        return Replay(demo(), timedelta(minutes=5))
    def test_no_future_in_view(self):
        e = self.engine()
        self.assertEqual(e.advance(), tuple(demo()[:1]))
        e.decide('HOLD')
        self.assertEqual(e.advance(), tuple(demo()[:2]))
    def test_pending(self):
        e = self.engine(); e.advance()
        with self.assertRaises(RuntimeError): e.advance()
    def test_duplicate_decision(self):
        e = self.engine(); e.advance(); e.decide('LONG')
        with self.assertRaises(RuntimeError): e.decide('SHORT')
    def test_gap(self):
        with self.assertRaises(ValueError): Replay(demo()[::2], timedelta(minutes=5))
    def test_duplicate_bar(self):
        b = demo(); b.insert(1, b[0])
        with self.assertRaises(ValueError): Replay(b, timedelta(minutes=5))
    def test_invalid_ohlc(self):
        b = demo(); b[0] = replace(b[0], high=Decimal('1'))
        with self.assertRaises(ValueError): Replay(b, timedelta(minutes=5))
    def test_invalid_action(self):
        e = self.engine(); e.advance()
        with self.assertRaises(ValueError): e.decide('BUY NOW')
    def test_complete(self):
        e = self.engine()
        for _ in demo(): e.advance(); e.decide('HOLD')
        with self.assertRaises(StopIteration): e.advance()
        self.assertEqual(len(e.journal), 6)
    def test_journal_copy(self):
        e = self.engine(); e.advance(); e.decide('HOLD')
        e.journal[0]['action'] = 'LONG'
        self.assertEqual(e.journal[0]['action'], 'HOLD')
    def test_naive_timestamp(self):
        b = demo(); b[0] = replace(b[0], closed_at=b[0].closed_at.replace(tzinfo=None))
        with self.assertRaises(ValueError): Replay(b, timedelta(minutes=5))
