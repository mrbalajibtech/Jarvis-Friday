"""Dependency-free validation helpers for AI plans."""
from __future__ import annotations
from typing import Any
ACTION_FIELDS = {"action", "target", "query", "text", "keys", "x", "y", "destination", "amount", "minutes"}
def action(name: str, **values: Any) -> dict[str, Any]:
    item = {"action": name, "target": None, "query": None, "text": None, "keys": [], "x": None, "y": None, "destination": None, "amount": None, "minutes": None}
    item.update({key: value for key, value in values.items() if key in ACTION_FIELDS})
    item["action"] = str(item.get("action") or "none").lower(); item["keys"] = item["keys"] if isinstance(item.get("keys"), list) else []
    return item
def plan(actions: list[dict[str, Any]], reply: str = "", confidence: float = 1.0, source: str = "local") -> dict[str, Any]:
    cleaned = [action(str(item.get("action") or "none"), **item) for item in actions if isinstance(item, dict)]
    try: confidence = max(0.0, min(1.0, float(confidence)))
    except (TypeError, ValueError): confidence = 0.0
    return {"actions": cleaned or [action("none")], "reply": str(reply or ""), "confidence": confidence, "source": source}
