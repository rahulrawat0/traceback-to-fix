# traceback-to-fix

**Paste an error. Get a plain-English cause and a step-by-step fix.**

No API key. No internet. No account. One command to install, one command to use.
Works for **Python**, **JavaScript / Node.js**, and **Git** errors — the three
places beginners (and tired seniors) actually get stuck.

```text
$ traceback-to-fix "ModuleNotFoundError: No module named 'requests'"

[python] Python cannot find a module you imported

Cause: The package is not installed in the Python environment that is
running your code, or the module name is misspelled.

Fix:
  1. Check the spelling of the import against the package documentation.
  2. Install the package into the SAME Python you run: python -m pip install requests
  3. If you use a virtual environment, activate it first, then install again.
  4. Run `python -m pip list` and confirm the package appears.
  5. Re-run your script with the same `python` command.
```

## Install (one command)

```bash
pip install git+https://github.com/rahulrawat0/traceback-to-fix.git
```

Requires Python 3.9+. Zero dependencies — standard library only.

## Use it three ways

```bash
# 1. Paste the error as an argument
traceback-to-fix "TypeError: Cannot read properties of undefined (reading 'name')"

# 2. Pipe a failing program straight into it
python app.py 2>&1 | traceback-to-fix

# 3. Read from a saved log file, get JSON for scripts and agents
traceback-to-fix --file error.log --json
```

Short alias included: `ttf` works exactly like `traceback-to-fix`.

## Use it from Python

```python
from traceback_to_fix import explain

result = explain("KeyError: 'username'")
print(result.title)       # That key does not exist in the dictionary
print(result.fix_steps)   # ['Print list(data.keys()) ...', ...]
```

## Use it from an AI agent

This repo ships a [`SKILL.md`](SKILL.md). Drop the repo into your agent's
skills folder (Muse, Codex, or any SKILL.md-compatible agent) and the
agent can explain errors offline, deterministically, and for free — no model
call, no API key, same answer every time.

## What it covers

- **Python:** ModuleNotFoundError, ImportError, NameError, TypeError,
  ValueError, KeyError, IndexError, AttributeError, FileNotFoundError,
  PermissionError, ZeroDivisionError, IndentationError, SyntaxError,
  RecursionError, connection and encoding errors.
- **JavaScript / Node:** ReferenceError, "Cannot read properties of
  undefined", "is not a function", Unexpected token, Cannot find module,
  ENOENT, EADDRINUSE, npm 404, unhandled promise rejections.
- **Git:** not a git repository, merge conflicts, rejected pushes
  (non-fast-forward), pathspec errors, authentication failures, existing
  branches, detached HEAD, overwritten local changes.

Unknown errors still get a structured debugging checklist instead of a shrug.

## Why not just ask an AI?

Because this is instant, free, offline, private (your code never leaves your
machine), and deterministic. The same error always gets the same tested fix —
including the exact package name, file, key, or port pulled out of *your*
error message.

## Development

```bash
git clone https://github.com/rahulrawat0/traceback-to-fix.git
cd traceback-to-fix
pip install -e .
python -m pytest tests/ -q
```

## License

MIT — see [LICENSE](LICENSE).
