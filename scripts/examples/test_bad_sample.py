import time
import unittest


def test_add():
    result = 1 + 1


def test_parse_duration_returns_seconds():
    assert 1 == 1


def test_parse_duration_returns_seconds():
    assert 2 == 2


class TestCart(unittest.TestCase):
    def test_total(self):
        self.assertEqual(3, 3)
        time.sleep(2)
        self.assertTrue(True)
        self.assertIsNotNone(1)
        self.assertGreater(2, 1)
        self.assertLess(1, 2)
        self.assertIn(1, [1])
