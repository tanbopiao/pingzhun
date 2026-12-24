"""平准算子行为测试。"""

import unittest
from pingzhun.core import PingzhunMonitor, PingzhunError


class TestPingzhun(unittest.TestCase):
    def setUp(self):
        self.m = PingzhunMonitor()

    def test_quote_and_latest(self):
        self.m.quote("甲厂", "大模型X", 0.01)
        self.m.quote("乙厂", "大模型X", 0.008)
        self.assertEqual(self.m.latest("大模型X", "甲厂")["price_per_1k"], 0.01)
        self.assertEqual(self.m.cheapest("大模型X")["vendor"], "乙厂")

    def test_cheapest_none_when_unknown(self):
        self.assertIsNone(self.m.cheapest("未知模型"))

    def test_change_detection(self):
        self.m.quote("甲厂", "模型Y", 0.02)
        self.m.quote("甲厂", "模型Y", 0.03)
        kinds = [e["kind"] for e in self.m.ledger()]
        self.assertIn("price_changed", kinds)
        change = [e for e in self.m.ledger() if e["kind"] == "price_changed"][0]
        self.assertEqual(change["detail"]["direction"], "涨")

    def test_history(self):
        self.m.quote("甲厂", "模型Z", 0.01)
        self.m.quote("甲厂", "模型Z", 0.02)
        self.assertEqual(len(self.m.history("模型Z", "甲厂")), 2)

    def test_negative_price_rejected(self):
        with self.assertRaises(PingzhunError):
            self.m.quote("甲厂", "模型W", -0.01)

    def test_empty_names_rejected(self):
        with self.assertRaises(PingzhunError):
            self.m.quote(" ", "模型W", 0.01)


if __name__ == "__main__":
    unittest.main()
