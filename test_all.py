"""Safe offline validation; never launches apps or performs automation."""
import unittest
from brain.intents import parse
from brain.brain import clean_json
from brain.normalizer import normalize_text
from config.settings import OPENROUTER_URL
from memory.store import remember_fact

class JarvisTests(unittest.TestCase):
    def test_normalization(self): self.assertEqual(parse("Jarvis chrome open pannu")["actions"][0]["target"], "chrome")
    def test_local_app(self): self.assertEqual(parse("Hey Jarvis, open Chrome")["actions"][0]["target"], "chrome")
    def test_multiple_actions(self): self.assertEqual(len(parse("Open Chrome and search Google for Python")["actions"]), 2)
    def test_no_ai_null_parser(self): self.assertIsNone(clean_json(None))
    def test_fenced_json(self): self.assertEqual(clean_json("```json\n{\"actions\": []}\n```"), {"actions": []})
    def test_config(self): self.assertTrue(OPENROUTER_URL.startswith("https://"))
    def test_secrets_rejected(self): self.assertFalse(remember_fact("api key", "not-a-secret"))
if __name__ == "__main__": unittest.main(verbosity=2)
