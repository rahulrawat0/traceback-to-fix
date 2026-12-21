import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from traceback_to_fix import explain
from traceback_to_fix.cli import main

CASES = [
    ("ModuleNotFoundError: No module named 'requests'", "python", "requests"),
    ("NameError: name 'total' is not defined", "python", "total"),
    ("TypeError: can only concatenate str (not \"int\") to str", "python", None),
    ("KeyError: 'username'", "python", "username"),
    ("IndexError: list index out of range", "python", None),
    ("FileNotFoundError: [Errno 2] No such file or directory: 'data.csv'", "python", "data.csv"),
    ("ZeroDivisionError: division by zero", "python", None),
    ("IndentationError: unexpected indent", "python", None),
    ("ReferenceError: userName is not defined", "javascript", "userName"),
    ("TypeError: Cannot read properties of undefined (reading 'name')", "javascript", None),
    ("Error: Cannot find module 'express'", "javascript", "express"),
    ("Error: listen EADDRINUSE: address already in use :::3000", "javascript", "3000"),
    ("fatal: not a git repository (or any of the parent directories): .git", "git", None),
    ("CONFLICT (content): Merge conflict in app.py", "git", "app.py"),
    ("! [rejected]        main -> main (non-fast-forward)", "git", None),
    ("error: pathspec 'feature-x' did not match any file(s) known to git", "git", None),
]


def test_known_errors_match():
    for text, language, needle in CASES:
        result = explain(text)
        assert result.matched, text
        assert result.language == language, (text, result.language)
        assert result.fix_steps, text
        if needle:
            blob = result.cause + " ".join(result.fix_steps) + result.example
            assert needle in blob, (text, blob)


def test_full_traceback():
    tb = (
        "Traceback (most recent call last):\n"
        "  File \"app.py\", line 3, in <module>\n"
        "    import pandas\n"
        "ModuleNotFoundError: No module named 'pandas'\n"
    )
    result = explain(tb)
    assert result.matched and result.language == "python"
    assert "pandas" in " ".join(result.fix_steps)


def test_unknown_error_gets_generic_steps():
    result = explain("WeirdCustomError: something exploded")
    assert not result.matched
    assert len(result.fix_steps) >= 3


def test_empty_input():
    result = explain("   ")
    assert not result.matched
    assert result.fix_steps


def test_no_unfilled_placeholders():
    for text, _, _ in CASES:
        result = explain(text)
        blob = result.title + result.cause + " ".join(result.fix_steps) + result.example
        assert "{group" not in blob, text
        assert "{{" not in blob and "}}" not in blob, text


def test_cli_json(capsys):
    code = main(["--json", "NameError: name 'x' is not defined"])
    assert code == 0
    data = json.loads(capsys.readouterr().out)
    assert data["language"] == "python"
    assert data["matched"] is True


def test_cli_unknown_exit_code(capsys):
    code = main(["TotallyUnknownError: ???"])
    assert code == 1
    assert "Fix:" in capsys.readouterr().out
