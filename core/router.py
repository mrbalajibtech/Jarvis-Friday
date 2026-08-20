"""One planning entry point: offline intents first, OpenRouter only when needed."""
from __future__ import annotations
from brain.intents import parse
from brain.schemas import plan
from core.logger import logger

class Router:
    def __init__(self) -> None:
        self._brain = None
    def plan(self, text: str) -> dict:
        local = parse(text)
        if local is not None:
            return local
        try:
            if self._brain is None:
                from brain.brain import Brain
                self._brain = Brain()
            result = self._brain.plan(text)
            if result and result.get("actions"): return result
        except Exception:
            logger.warning("AI planning failed; using local fallback.", exc_info=False)
        return plan([{"action":"none"}], "I couldn't map that request. Try asking in a different way.", 0.0, "fallback")
