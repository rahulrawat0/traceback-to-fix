"""Core matching engine for traceback-to-fix."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass

from .rules import GENERIC, RULES, Rule, detect_language


@dataclass
class Explanation:
    language: str
    title: str
    cause: str
    fix_steps: list[str]
    example: str
    matched: bool
    error_line: str

    def to_dict(self) -> dict:
        return asdict(self)

    def to_text(self) -> str:
        lines = [
            f"[{self.language}] {self.title}",
            "",
            f"Cause: {self.cause}",
            "",
            "Fix:",
        ]
        lines += [f"  {i}. {step}" for i, step in enumerate(self.fix_steps, 1)]
        if self.example:
            lines += ["", "Example:", f"  {self.example}"]
        return "\n".join(lines)


def _fill(template: str, match: re.Match[str] | None) -> str:
    text = template
    if match:
        for i, group in enumerate(match.groups(), 1):
            if group:
                text = text.replace("{group%d}" % i, group)
    # Any placeholder the regex did not capture becomes a readable stand-in.
    text = re.sub(r"\{group\d+\}", "<value>", text)
    return text.replace("{{", "{").replace("}}", "}")


def _error_line(text: str) -> str:
    lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip()]
    return lines[-1] if lines else ""


def explain(text: str, language: str = "auto") -> Explanation:
    """Explain one error message / traceback. Never raises on bad input."""
    if not text or not text.strip():
        return Explanation(
            language="unknown",
            title="No error text given",
            cause="traceback-to-fix received empty input.",
            fix_steps=["Paste the full error message, including the last line."],
            example="traceback-to-fix \"NameError: name 'x' is not defined\"",
            matched=False,
            error_line="",
        )

    wanted = detect_language(text) if language == "auto" else language.lower()
    ordered: list[Rule] = sorted(
        RULES, key=lambda r: 0 if r.language == wanted else 1
    )
    for rule in ordered:
        match = rule.compiled().search(text)
        if match:
            return Explanation(
                language=rule.language,
                title=_fill(rule.title, match),
                cause=_fill(rule.cause, match),
                fix_steps=[_fill(step, match) for step in rule.fix],
                example=_fill(rule.example, match),
                matched=True,
                error_line=_error_line(text),
            )

    return Explanation(
        language=wanted,
        title=GENERIC.title,
        cause=GENERIC.cause,
        fix_steps=list(GENERIC.fix),
        example="",
        matched=False,
        error_line=_error_line(text),
    )
