---
name: traceback-to-fix
description: Explain a Python, JavaScript/Node, or Git error offline with a plain-English cause and step-by-step fix. Use whenever the user pastes a traceback, stack trace, or error message and asks what it means or how to fix it. No API key, no network.
---

# traceback-to-fix

When the user pastes an error message or traceback:

1. Run the tool with the exact error text:

   ```bash
   traceback-to-fix "<paste the full error here>"
   ```

   If the command is not installed, install it once:

   ```bash
   pip install git+https://github.com/rahulrawat0/traceback-to-fix.git
   ```

   Or run it from a clone without installing:

   ```bash
   PYTHONPATH=src python -m traceback_to_fix "<error text>"
   ```

2. For machine-readable output (to chain into other steps), add `--json`.
   Fields: `language`, `title`, `cause`, `fix_steps`, `example`, `matched`.

3. Present the cause in one or two plain sentences, then the fix steps in
   order. Keep the exact names from the user's error (package, file, key,
   port) — the tool already extracts them.

4. If `matched` is false, say the error is not in the offline knowledge base
   yet, give the generic checklist, and then reason about the specific error
   yourself. Never invent a fix the tool did not produce without saying so.

Rules:
- Never ask the user for an API key; this tool needs none.
- Do not send the user's error text to any external service.
- Exit code 0 means a known error matched; 1 means generic guidance only.
