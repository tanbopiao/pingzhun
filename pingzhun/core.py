"""平准 —— API比价监测算子 v1

道统出处：《史记·平准书》置平准于京师，都受天下委输，
「贵即卖之，贱则买之」，物价有准。

工程映射：体系API比价监测层。报价登记（厂商、模型、单价）、
现价查询、最低价择优、价格变动侦测（涨跌留痕）。

铭文：贵即卖之，贱则买之，物价有准。
"""

from __future__ import annotations

import copy
from typing import Any, Dict, List, Optional


class PingzhunError(Exception):
    """平准算子业务异常。"""


class PingzhunMonitor:
    """比价监测台。

    - quote：登记一条报价（厂商、模型、每千token单价）。
    - latest：查某模型某厂商现价。
    - cheapest：某模型全厂商最低价。
    - change：价格较上次涨跌，涨跌留痕。
    """

    def __init__(self) -> None:
        self.quotes: List[Dict[str, Any]] = []
        self.events: List[Dict[str, Any]] = []

    def _log(self, kind: str, detail: Dict[str, Any]) -> None:
        self.events.append({"kind": kind, "detail": detail})

    def quote(self, vendor: str, model: str, price_per_1k: float) -> Dict[str, Any]:
        """登记报价。单价须非负，厂商模型名不可空。"""
        if not vendor.strip() or not model.strip():
            raise PingzhunError("厂商与模型名不可为空")
        if price_per_1k < 0:
            raise PingzhunError("单价不得为负")
        prev = self.latest(model, vendor)
        entry = {"vendor": vendor.strip(), "model": model.strip(),
                 "price_per_1k": price_per_1k}
        if prev is not None and prev["price_per_1k"] != price_per_1k:
            direction = "涨" if price_per_1k > prev["price_per_1k"] else "跌"
            self._log("price_changed",
                      {"model": model, "vendor": vendor, "direction": direction,
                       "from": prev["price_per_1k"], "to": price_per_1k})
        self.quotes.append(entry)
        self._log("quoted", {"model": model, "vendor": vendor})
        return copy.deepcopy(entry)

    def latest(self, model: str, vendor: str) -> Optional[Dict[str, Any]]:
        """查某模型某厂商最近一条报价；无记录返回 None。"""
        for entry in reversed(self.quotes):
            if entry["model"] == model and entry["vendor"] == vendor:
                return copy.deepcopy(entry)
        return None

    def cheapest(self, model: str) -> Optional[Dict[str, Any]]:
        """某模型全厂商现价最低者。"""
        vendors: Dict[str, Dict[str, Any]] = {}
        for entry in self.quotes:
            if entry["model"] == model:
                vendors[entry["vendor"]] = entry
        if not vendors:
            return None
        best = min(vendors.values(), key=lambda e: e["price_per_1k"])
        return copy.deepcopy(best)

    def history(self, model: str, vendor: str) -> List[Dict[str, Any]]:
        """某模型某厂商全部报价历史。"""
        return [copy.deepcopy(e) for e in self.quotes
                if e["model"] == model and e["vendor"] == vendor]

    def ledger(self) -> List[Dict[str, Any]]:
        """导出事件留痕（只读深拷贝）。"""
        return copy.deepcopy(self.events)
