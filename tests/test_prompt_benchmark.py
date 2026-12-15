import json
import unittest

from prompt_benchmark.runner import PromptTestCase, compare_prompt_versions, render_template


def deterministic_mock_model(prompt: str) -> str:
    if "STRICT_JSON" in prompt:
        if "refund" in prompt.lower():
            return json.dumps({"intent": "refund", "priority": "high"})
        return json.dumps({"intent": "shipping", "priority": "normal"})
    return "The customer wants help with their order."


class TestPromptBenchmark(unittest.TestCase):
    def test_v2_structured_prompt_improves_over_v1(self):
        cases = [
            PromptTestCase("c1", {"ticket": "Requesting a refund for damaged item"}, ["intent", "priority"], ["refund"]),
            PromptTestCase("c2", {"ticket": "Where is my shipping tracking link?"}, ["intent", "priority"], ["shipping"]),
        ]
        v1 = "Classify this ticket: {{ticket}}"
        v2 = "STRICT_JSON: Classify ticket into keys intent and priority: {{ticket}}"
        report = compare_prompt_versions(v1, v2, cases, deterministic_mock_model)
        self.assertEqual(report["v1"]["passed"], 0)
        self.assertEqual(report["v2"]["passed"], 2)
        self.assertEqual(report["pass_rate_delta"], 1.0)

    def test_render_template_replaces_placeholders(self):
        self.assertEqual(render_template("Hello {{name}}", {"name": "Rayees"}), "Hello Rayees")


if __name__ == "__main__":
    unittest.main()
