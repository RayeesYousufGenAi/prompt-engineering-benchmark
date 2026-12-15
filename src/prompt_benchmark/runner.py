"""Prompt A/B regression testing and template evaluation engine."""

from __future__ import annotations

from dataclasses import dataclass
import json
from typing import Callable


@dataclass(frozen=True)
class PromptTestCase:
    case_id: str
    variables: dict[str, str]
    expected_json_keys: list[str]
    must_contain: list[str]
    max_words: int = 80


def render_template(template: str, variables: dict[str, str]) -> str:
    rendered = template
    for key, val in variables.items():
        rendered = rendered.replace(f"{{{{{key}}}}}", str(val))
    return rendered


def evaluate_output(output: str, case: PromptTestCase) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if not output.strip():
        return False, ["Empty output"]
    words = len(output.split())
    if words > case.max_words:
        errors.append(f"Exceeded max_words={case.max_words} (got {words})")
    if case.expected_json_keys:
        try:
            parsed = json.loads(output)
            for k in case.expected_json_keys:
                if k not in parsed:
                    errors.append(f"Missing JSON key: {k}")
        except json.JSONDecodeError:
            errors.append("Invalid JSON output")
    for term in case.must_contain:
        if term.lower() not in output.lower():
            errors.append(f"Missing expected term: {term}")
    return len(errors) == 0, errors


def compare_prompt_versions(
    template_v1: str,
    template_v2: str,
    cases: list[PromptTestCase],
    runner: Callable[[str], str],
) -> dict:
    if not cases:
        raise ValueError("At least one test case is required")
    results = {}
    for label, tpl in (("v1", template_v1), ("v2", template_v2)):
        passed = 0
        failures = []
        for case in cases:
            prompt = render_template(tpl, case.variables)
            output = runner(prompt)
            ok, errs = evaluate_output(output, case)
            if ok:
                passed += 1
            else:
                failures.append({"case_id": case.case_id, "errors": errs})
        results[label] = {
            "passed": passed,
            "total": len(cases),
            "pass_rate": round(passed / len(cases), 4),
            "failures": failures,
        }
    delta = round(results["v2"]["pass_rate"] - results["v1"]["pass_rate"], 4)
    return {"v1": results["v1"], "v2": results["v2"], "pass_rate_delta": delta}
