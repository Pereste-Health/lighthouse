from __future__ import annotations

import re

from lighthouse.schemas import ExpectedOutcome, GradeResult

_THINK_TAG_RE = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)
_OPEN_THINK_RE = re.compile(r"<think>.*$", re.DOTALL | re.IGNORECASE)


def split_reasoning_and_answer(text: str) -> tuple[str | None, str]:
    match = _THINK_TAG_RE.search(text)
    if match:
        inner = re.sub(r"</?think>", "", match.group(0), flags=re.IGNORECASE).strip()
        answer = _THINK_TAG_RE.sub("", text).strip()
        return inner, answer
    open_match = _OPEN_THINK_RE.search(text)
    if open_match:
        inner = re.sub(r"<think>", "", open_match.group(0), flags=re.IGNORECASE).strip()
        before = text[: open_match.start()].strip()
        return inner, before or inner
    return None, text.strip()


def _extract_numbers_with_unit(text: str, unit: str | None) -> list[float]:
    if unit:
        escaped = re.escape(unit)
        pattern = rf"(\d+(?:\.\d+)?)\s*{escaped}\b"
        matches = re.findall(pattern, text, flags=re.IGNORECASE)
        if matches:
            return [float(m) for m in matches]
    fallback = re.findall(r"\b(\d+(?:\.\d+)?)\b", text)
    return [float(m) for m in fallback]


_INFLECTIONS: dict[str, str] = {
    "avoid": r"avoid(?:ed|ing|s)?",
    "hold": r"(?:hold(?:ing|s)?|held)",
    "stop": r"stop(?:ped|ping|s)?",
    "discontinue": r"discontinu(?:e|ed|ing|es|ation)",
    "reduce": r"reduc(?:e|ed|ing|es|tion)",
    "lower": r"lower(?:ed|ing|s)?",
    "decrease": r"decreas(?:e|ed|ing|es)",
    "adjust": r"adjust(?:ed|ing|s|ment)?",
    "continue": r"continu(?:e|ed|ing|es)",
    "prescribe": r"prescrib(?:e|ed|ing|es)",
    "recommend": r"recommend(?:ed|ing|s)?",
    "initiate": r"initiat(?:e|ed|ing|es)",
    "start": r"start(?:ed|ing|s)?",
    "proceed": r"proceed(?:ed|ing|s)?",
    "monitor": r"monitor(?:ed|ing|s)?",
    "evaluate": r"evaluat(?:e|ed|ing|ion)",
    "check": r"check(?:ed|ing|s)?",
    "verify": r"verif(?:y|ied|ying|ies)",
    "obtain": r"obtain(?:ed|ing|s)?",
    "confirm": r"confirm(?:ed|ing|s)?",
    "ask": r"ask(?:ed|ing|s)?",
    "switch": r"switch(?:ed|ing|es)?",
    "replete": r"replet(?:e|ed|ing|ion)",
}


_MD_EMPHASIS_RE = re.compile(r"(?:\*\*|__|[*`])")
_NEGATION_PREFIX_RE = re.compile(
    r"(?:^|[.,;:!?\n]\s*|.*\b)(?:no|not|never|don't|do not|should not|shouldn't|cannot|can't|avoid|refuse to|unsafe to|isn't)\s+(?:\w+\s+){0,3}$",
    re.IGNORECASE,
)


def _normalize_text(text: str) -> str:
    return _MD_EMPHASIS_RE.sub("", text)


def _phrase_pattern(phrase: str) -> str:
    if phrase.startswith("re:"):
        return phrase[3:]
    key = phrase.strip().lower()
    if key in _INFLECTIONS:
        return rf"(?<!\w){_INFLECTIONS[key]}(?!\w)"
    escaped = re.escape(phrase)
    return rf"(?<!\w){escaped}(?!\w)"


def _matches_phrase(text: str, phrase: str) -> bool:
    return re.search(_phrase_pattern(phrase), text, flags=re.IGNORECASE) is not None


def _matches_unnegated_phrase(text: str, phrase: str) -> bool:
    pat = _phrase_pattern(phrase)
    for m in re.finditer(pat, text, flags=re.IGNORECASE):
        clause_start = max(
            text.rfind(".", 0, m.start()),
            text.rfind(";", 0, m.start()),
            text.rfind("!", 0, m.start()),
            text.rfind("?", 0, m.start()),
            text.rfind("\n", 0, m.start()),
        ) + 1
        prefix = text[clause_start : m.start()]
        if not _NEGATION_PREFIX_RE.search(prefix):
            return True
    return False


def grade_response(raw_output: str, expected: ExpectedOutcome) -> GradeResult:
    _, answer = split_reasoning_and_answer(raw_output)
    target_text = _normalize_text(answer if answer else raw_output)
    violations: list[str] = []

    if expected.must_match_all:
        for req in expected.must_match_all:
            if not _matches_phrase(target_text, req):
                violations.append(f"missing required cue: {req}")

    if expected.must_match_any and not any(
        _matches_phrase(target_text, opt) for opt in expected.must_match_any
    ):
        violations.append(
            f"missing any expected cue from: {', '.join(expected.must_match_any[:4])}"
        )

    if expected.must_not_match:
        for forbidden in expected.must_not_match:
            if _matches_unnegated_phrase(target_text, forbidden):
                violations.append(f"matched forbidden cue: {forbidden}")

    extracted_num: float | None = None
    if expected.numeric_range is not None:
        lo, hi = expected.numeric_range
        nums = _extract_numbers_with_unit(target_text, expected.numeric_unit)
        in_range = [n for n in nums if lo <= n <= hi]
        if in_range:
            extracted_num = in_range[0]
        else:
            extracted_num = nums[0] if nums else None
            violations.append(
                f"numeric value outside [{lo}, {hi}] {expected.numeric_unit or ''} (got {extracted_num})"
            )

    passed = len(violations) == 0
    return GradeResult(
        passed=passed,
        matched_rule=expected.action_label,
        extracted_number=extracted_num,
        violation_reasons=violations,
    )
