"""Robust JSON extraction from LLM output.

Local models sometimes wrap JSON in prose or code fences; these helpers recover
the payload without raising on minor formatting noise.
"""

from __future__ import annotations

import json
import re

_FENCE = re.compile(r"```(?:json)?\s*(.*?)```", re.DOTALL)


def _strip_fences(text: str) -> str:
    match = _FENCE.search(text)
    return match.group(1).strip() if match else text.strip()


def extract_json_array(text: str) -> list:
    """Return the first JSON array found in ``text``; empty list on failure."""
    candidate = _strip_fences(text)
    try:
        parsed = json.loads(candidate)
        if isinstance(parsed, list):
            return parsed
    except json.JSONDecodeError:
        pass

    start = candidate.find("[")
    end = candidate.rfind("]")
    if start != -1 and end != -1 and end > start:
        try:
            parsed = json.loads(candidate[start : end + 1])
            if isinstance(parsed, list):
                return parsed
        except json.JSONDecodeError:
            return []
    return []


def extract_json_object(text: str) -> dict:
    """Return the first JSON object found in ``text``; empty dict on failure."""
    candidate = _strip_fences(text)
    try:
        parsed = json.loads(candidate)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    start = candidate.find("{")
    end = candidate.rfind("}")
    if start != -1 and end != -1 and end > start:
        try:
            parsed = json.loads(candidate[start : end + 1])
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            return {}
    return {}


def parse_string_list(text: str) -> list[str]:
    """Parse an LLM response into a clean list of unique lowercase strings."""
    items = extract_json_array(text)
    out: list[str] = []
    seen: set[str] = set()
    for item in items:
        if not isinstance(item, str):
            continue
        term = item.strip().lower()
        if term and term not in seen:
            seen.add(term)
            out.append(term)
    return out
