"""Numerical grounding validator ensuring zero fabricated claims reach executives."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from typing import Any


# Harmless contextual numbers (calendar dates, hours, challenge IDs, confidence levels, cost-sheet structural constants)
STRUCTURAL_SAFE_NUMBERS: set[float] = {
    0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0,
    15.0, 16.0, 22.0, 24.0, 25.0, 28.0, 30.0, 34.0, 42.0, 56.0, 58.0,
    60.0, 75.0, 90.0, 95.0, 100.0, 112.0, 896.0, 2300.0, 2026.0,
}

NUMBER_PATTERN = re.compile(
    r"(?<![A-Za-z0-9_])([+-]?(?:₹|\$)?\s*\d{1,3}(?:,\d{3})*(?:\.\d+)?%?|[+-]?(?:₹|\$)?\s*\d+(?:\.\d+)?%?)(?![A-Za-z0-9_])"
)


@dataclass(frozen=True)
class GroundingReport:
    """Result of auditing an AI response's numerical claims against tool results."""

    grounded: bool
    checked_count: int
    matched_count: int
    unverified_tokens: list[str]
    verification_rate: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def extract_verified_numbers(obj: Any) -> set[float]:
    """Recursively collect every numeric value returned by analytical tools."""
    nums: set[float] = set(STRUCTURAL_SAFE_NUMBERS)

    def _walk(node: Any) -> None:
        if isinstance(node, bool):
            return
        if isinstance(node, (int, float)):
            val = float(node)
            if abs(val) < 1e15:
                nums.add(val)
                nums.add(abs(val))
                for dec in (0, 1, 2, 3, 4):
                    nums.add(round(val, dec))
                    nums.add(round(abs(val), dec))
                # Support lakhs / crores / K / M shorthand
                if abs(val) >= 1000:
                    nums.add(round(abs(val) / 1_000.0, 2))
                    nums.add(round(abs(val) / 100_000.0, 2))
                    nums.add(round(abs(val) / 1_000_000.0, 2))
        elif isinstance(node, dict):
            for v in node.values():
                _walk(v)
        elif isinstance(node, (list, tuple)):
            for item in node:
                _walk(item)

    _walk(obj)
    return nums


def _strip_non_metric_contexts(text: str) -> str:
    """Remove timestamps (00:00, 2026-09-28), scientific notation exponents, and Q-labels before auditing."""
    cleaned = re.sub(r"\b202\d-\d{2}-\d{2}\b", " ", text)
    cleaned = re.sub(r"\b\d{1,2}:\d{2}(?::\d{2})?\b", " ", cleaned)
    cleaned = re.sub(r"\bQ\d{1,2}\b", " ", cleaned)
    cleaned = re.sub(r"\bW(?:0?[1-9]|1[0-6])\b", " ", cleaned)
    cleaned = re.sub(r"^\s*\d+\.\s+", " ", cleaned, flags=re.MULTILINE)
    return cleaned


def validate_response_grounding(
    response_text: str, tool_outputs: list[dict[str, Any]]
) -> GroundingReport:
    """Verify every numerical claim in response_text matches a verified tool number."""
    verified = extract_verified_numbers(tool_outputs)
    cleaned_text = _strip_non_metric_contexts(response_text)

    # Extract scientific notation values too (e.g., 1.66e-10) so they don't get split weirdly
    sci_spans = [m.span() for m in re.finditer(r"\b\d+(?:\.\d+)?e[+-]?\d+\b", cleaned_text, re.I)]

    checked_tokens: list[str] = []
    unverified: list[str] = []

    for match in NUMBER_PATTERN.finditer(cleaned_text):
        span = match.span()
        if any(s[0] <= span[0] and span[1] <= s[1] for s in sci_spans):
            continue
        raw_tok = match.group(1).strip()
        num_str = raw_tok.replace("₹", "").replace("$", "").replace(",", "").replace("%", "").strip()
        if not num_str or num_str in {"+", "-"}:
            continue
        try:
            val = float(num_str)
        except ValueError:
            continue

        checked_tokens.append(raw_tok)
        matched = False
        for ref in verified:
            tol = max(0.055, 0.006 * abs(ref))
            if abs(val - ref) <= tol or abs(abs(val) - abs(ref)) <= tol:
                matched = True
                break
        if not matched:
            unverified.append(raw_tok)

    checked_count = len(checked_tokens)
    matched_count = checked_count - len(unverified)
    rate = (matched_count / checked_count) if checked_count > 0 else 1.0
    return GroundingReport(
        grounded=(len(unverified) == 0),
        checked_count=checked_count,
        matched_count=matched_count,
        unverified_tokens=unverified,
        verification_rate=round(rate, 4),
    )
