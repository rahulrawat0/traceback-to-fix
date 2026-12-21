"""Offline error knowledge base for traceback-to-fix.

Every rule is plain data: a regex that recognises the error, a plain-English
cause, and step-by-step fix instructions. No network, no API key, ever.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Rule:
    language: str
    pattern: str
    title: str
    cause: str
    fix: tuple[str, ...]
    example: str = ""

    def compiled(self) -> re.Pattern[str]:
        return re.compile(self.pattern, re.IGNORECASE | re.MULTILINE)


RULES: tuple[Rule, ...] = (
    # ---------------- Python ----------------
    Rule(
        "python",
        r"ModuleNotFoundError: No module named ['\"]([\w\.]+)['\"]",
        "Python cannot find a module you imported",
        "The package is not installed in the Python environment that is running your code, or the module name is misspelled.",
        (
            "Check the spelling of the import against the package documentation.",
            "Install the package into the SAME Python you run: python -m pip install {group1}",
            "If you use a virtual environment, activate it first, then install again.",
            "Run `python -m pip list` and confirm the package appears.",
            "Re-run your script with the same `python` command.",
        ),
        "python -m pip install requests",
    ),
    Rule(
        "python",
        r"ImportError: cannot import name ['\"](\w+)['\"] from ['\"]([\w\.]+)['\"]",
        "The name you imported does not exist in that module",
        "The function/class was renamed, removed in a newer version, or your own file shadows the real library (a file named like the library).",
        (
            "Check the exact name in the library docs for your installed version.",
            "Make sure you do not have a local file with the same name as the library (e.g. requests.py).",
            "Check versions: python -m pip show {group2}",
            "Update or pin the package: python -m pip install --upgrade {group2}",
        ),
    ),
    Rule(
        "python",
        r"NameError: name ['\"](\w+)['\"] is not defined",
        "You used a variable that does not exist yet",
        "The variable was never assigned, was assigned inside a different scope, or the name has a typo (Python is case-sensitive).",
        (
            "Find where `{group1}` should be created and make sure that line runs BEFORE the line that uses it.",
            "Check spelling and capitalisation everywhere the name appears.",
            "If it is created inside an if/try block, give it a default value before the block.",
            "If it lives in another file, import it explicitly.",
        ),
    ),
    Rule(
        "python",
        r"TypeError: .*unsupported operand|TypeError: can only concatenate|TypeError: .*must be str, not",
        "You combined two types that do not fit together",
        "A common case is adding a string and a number, e.g. \"age: \" + 25. Python does not convert types automatically.",
        (
            "Print type(x) for each value in the failing expression.",
            "Convert explicitly: str(number) for text, int(text) or float(text) for numbers.",
            "For building messages, prefer an f-string: f\"age: {age}\"",
        ),
        "print(f\"age: {age}\")",
    ),
    Rule(
        "python",
        r"TypeError: (\w+)\(\) (?:missing|takes) .*argument",
        "A function was called with the wrong number of arguments",
        "The call does not match the function definition: an argument is missing, or an extra one was passed.",
        (
            "Open the function definition and count its parameters.",
            "Compare with the call site; add the missing argument or remove the extra one.",
            "Use keyword arguments to make the call self-documenting: func(name=value).",
            "If it is a method, check you called it on an instance, not the class.",
        ),
    ),
    Rule(
        "python",
        r"TypeError: ['\"]?(\w+)['\"]? object is not (?:subscriptable|callable|iterable)",
        "You treated a value like a list/dict/function, but it is not one",
        "For example indexing an integer with [0], or calling a variable that holds data instead of a function. Often a function returned None and you used the result.",
        (
            "Print the value and type(x) right before the failing line.",
            "If it is None, check the function that produced it actually returns something.",
            "Check you did not reuse a name: e.g. list = [1,2] shadows the built-in list().",
        ),
    ),
    Rule(
        "python",
        r"ValueError: invalid literal for int\(\)",
        "int() received text that is not a whole number",
        "The string contains letters, spaces, a decimal point, or is empty, so it cannot become an integer.",
        (
            "Print repr(value) to see hidden spaces or characters.",
            "Clean it first: value.strip() and remove commas/currency symbols.",
            "Use float(value) if the text can contain a decimal point.",
            "Wrap user input in try/except ValueError and ask again.",
        ),
    ),
    Rule(
        "python",
        r"KeyError: ['\"]?([\w\- ]+)['\"]?",
        "That key does not exist in the dictionary",
        "The key is misspelled, has different capitalisation, or the data simply does not contain it.",
        (
            "Print list(data.keys()) to see the real keys.",
            "Use data.get(\"{group1}\", default) when the key may be missing.",
            "Check nested structure: data['a']['b'] fails if 'a' holds something else.",
        ),
        "value = data.get(\"name\", \"unknown\")",
    ),
    Rule(
        "python",
        r"IndexError: list index out of range",
        "You asked for a list position that does not exist",
        "Indexes start at 0, so a list of 3 items has indexes 0, 1, 2. The list may also be empty.",
        (
            "Print len(my_list) before indexing.",
            "Guard with: if index < len(my_list): ...",
            "Use my_list[-1] for the last item instead of a fixed number.",
            "Prefer looping `for item in my_list:` over manual indexes.",
        ),
    ),
    Rule(
        "python",
        r"AttributeError: ['\"]?(\w+)['\"]? object has no attribute ['\"](\w+)['\"]",
        "That object does not have the attribute/method you called",
        "The method name is misspelled, belongs to a different type, or the value is None / a different object than you expected.",
        (
            "Print type(obj) and dir(obj) to see what it actually offers.",
            "Check spelling: e.g. .append() exists on lists, .add() on sets.",
            "If obj is None, trace back to the function that returned it.",
        ),
    ),
    Rule(
        "python",
        r"FileNotFoundError: \[Errno 2\] No such file or directory: ['\"](.+?)['\"]",
        "Python cannot find that file",
        "The path is wrong, the file was moved, or the script is running from a different working directory than you think.",
        (
            "Print os.getcwd() to see where the script actually runs from.",
            "Use an absolute path, or build it from the script location: Path(__file__).parent / \"{group1}\"",
            "Check the file name spelling and extension (data.csv vs data.csv.txt).",
        ),
        "from pathlib import Path\npath = Path(__file__).parent / \"data.csv\"",
    ),
    Rule(
        "python",
        r"PermissionError: \[Errno 13\]",
        "The operating system refused access to the file",
        "The file is open in another program, is read-only, or lives in a folder your user cannot write to.",
        (
            "Close the file in Excel/other apps and try again.",
            "Write to a folder you own, e.g. your project folder or Documents.",
            "On Linux/macOS check permissions with `ls -l` and fix with chmod if it is your file.",
        ),
    ),
    Rule(
        "python",
        r"ZeroDivisionError",
        "You divided by zero",
        "The denominator was 0, often because a count or total was empty.",
        (
            "Print the denominator before dividing.",
            "Guard it: result = total / count if count else 0",
            "Check why the count is zero: empty list, filtered-out data, wrong variable.",
        ),
    ),
    Rule(
        "python",
        r"IndentationError|TabError",
        "Python cannot tell which lines belong to which block",
        "Tabs and spaces are mixed, or a block after if/for/def is not indented consistently.",
        (
            "Select the whole file and convert indentation to 4 spaces (editor: 'Convert Indentation to Spaces').",
            "Make sure every line inside a block has the same indent level.",
            "Delete blank lines that contain stray spaces inside the block.",
        ),
    ),
    Rule(
        "python",
        r"SyntaxError: (?:invalid syntax|unexpected EOF|EOL while scanning|unterminated string)",
        "Python could not parse the code at all",
        "Usually a missing colon after if/for/def, an unclosed bracket or quote, or using = where == was meant.",
        (
            "Look at the line ABOVE the reported line; the real mistake is often there.",
            "Count brackets/quotes on the failing line; close every opener.",
            "Add the missing colon after if / elif / else / for / while / def / class.",
        ),
    ),
    Rule(
        "python",
        r"RecursionError: maximum recursion depth exceeded",
        "A function keeps calling itself forever",
        "The recursive function has no reachable base case, so it never stops.",
        (
            "Add a base case that returns without recursing, and test it with the smallest input.",
            "Check the argument actually moves toward the base case on every call.",
            "Consider rewriting with a loop if the depth can be large.",
        ),
    ),
    Rule(
        "python",
        r"ConnectionRefusedError|ConnectionError|requests\.exceptions\.ConnectionError",
        "The server refused the connection",
        "Nothing is listening at that address/port, the service is down, or a firewall/proxy is blocking it.",
        (
            "Confirm the server is running and note its exact host and port.",
            "Test outside your code: curl -v http://localhost:PORT/",
            "Check http vs https and localhost vs 127.0.0.1 mismatches.",
            "Add a timeout and retry with backoff for real network calls.",
        ),
    ),
    Rule(
        "python",
        r"UnicodeDecodeError",
        "The file is not encoded the way Python assumed",
        "The file was saved in another encoding (often Windows-1252 from Excel) but opened as UTF-8.",
        (
            "Open with an explicit encoding: open(path, encoding='utf-8-sig') for Excel CSVs.",
            "If that fails, try encoding='cp1252'.",
            "Re-save the source file as UTF-8 in your editor.",
        ),
    ),
    # ---------------- JavaScript / Node ----------------
    Rule(
        "javascript",
        r"ReferenceError: (\w+) is not defined",
        "You used a variable that was never declared",
        "The variable is misspelled, declared in another scope, or used before its let/const declaration runs.",
        (
            "Declare it before use: let {group1} = ...",
            "Check spelling and capitalisation; JavaScript is case-sensitive.",
            "If it comes from another file, import/require it explicitly.",
        ),
    ),
    Rule(
        "javascript",
        r"TypeError: Cannot read propert(?:y|ies) of (undefined|null)",
        "You read a property of undefined/null",
        "Something you expected to be an object is actually undefined or null: an API returned nothing, a selector found no element, or data has not loaded yet.",
        (
            "console.log the value right before the failing line.",
            "Use optional chaining: user?.name and a fallback: user?.name ?? 'guest'.",
            "If it is async data, make sure you awaited the fetch before using the result.",
            "Check the property path against the real API response shape.",
        ),
        "const name = user?.name ?? \"guest\";",
    ),
    Rule(
        "javascript",
        r"TypeError: (\w+(?:\.\w+)*) is not a function",
        "You called something that is not a function",
        "The name holds data instead of a function, the import is wrong (default vs named), or a method does not exist on that type.",
        (
            "console.log(typeof {group1}) to see what it really is.",
            "Check the import style: const x = require('pkg') vs const {{ x }} = require('pkg').",
            "Verify the method exists for that type (e.g. .map is for arrays, not objects).",
        ),
    ),
    Rule(
        "javascript",
        r"SyntaxError: Unexpected token",
        "JavaScript could not parse the code",
        "A bracket/comma is missing or extra, or JSON is being parsed as JavaScript (or the reverse).",
        (
            "Look at the reported line and the one above it; balance (), {{}}, [].",
            "If parsing JSON, check for trailing commas and single quotes; JSON needs double quotes.",
            "Run the file through your editor's formatter to reveal the imbalance.",
        ),
    ),
    Rule(
        "javascript",
        r"Error: Cannot find module ['\"]([^'\"]+)['\"]",
        "Node cannot find that module",
        "The package is not installed, node_modules is missing, or a relative path is wrong.",
        (
            "Run `npm install` in the project root (where package.json lives).",
            "Install the specific package: npm install {group1}",
            "For your own files, check the relative path and extension: require('./utils') vs require('../utils').",
            "Delete node_modules and package-lock.json, then npm install, if installs look corrupted.",
        ),
    ),
    Rule(
        "javascript",
        r"ENOENT: no such file or directory.*?'([^']+)'",
        "Node cannot find that file",
        "The path is relative to the folder you launched Node from, not the script's folder.",
        (
            "Build paths from the script: path.join(__dirname, '{group1}')",
            "Print process.cwd() to see the real working directory.",
            "Check spelling, extension, and letter case (Linux is case-sensitive).",
        ),
        "const p = path.join(__dirname, \"data.json\");",
    ),
    Rule(
        "javascript",
        r"EADDRINUSE.*?:(\d+)",
        "That port is already in use",
        "Another process (often an old copy of your own server) is already listening on port {group1}.",
        (
            "Stop the old server (Ctrl+C in its terminal).",
            "Find the process: lsof -i :{group1} (macOS/Linux) or netstat -ano | findstr :{group1} (Windows).",
            "Or start on a different port: PORT=3001 npm start",
        ),
    ),
    Rule(
        "javascript",
        r"npm ERR!.*(?:404|notarget|No matching version)",
        "npm cannot find that package or version",
        "The package name/version is misspelled, was unpublished, or needs a registry login (private package).",
        (
            "Check the exact name on npmjs.com, including any @scope/ prefix.",
            "List available versions: npm view <package> versions",
            "For private packages, run `npm login` with the right registry.",
        ),
    ),
    Rule(
        "javascript",
        r"UnhandledPromiseRejection|uncaught \(in promise\)",
        "A promise failed and nothing caught the error",
        "An async call rejected (network, database, file) and there is no try/catch or .catch() around it.",
        (
            "Wrap the await in try/catch and log the real error.",
            "Or add .catch(err => console.error(err)) to the promise chain.",
            "Fix the root cause shown in the rejection message itself.",
        ),
    ),
    # ---------------- Git ----------------
    Rule(
        "git",
        r"fatal: not a git repository",
        "This folder is not a Git repository",
        "You ran a Git command outside a project folder, or the repo was never initialised/cloned here.",
        (
            "cd into the project folder (the one containing the hidden .git folder).",
            "Or start a new repo here: git init",
            "Or clone the existing one: git clone <url>",
        ),
    ),
    Rule(
        "git",
        r"CONFLICT \(content\): Merge conflict in (.+)",
        "Git could not merge automatically; both sides changed the same lines",
        "Two branches edited the same part of {group1}, so Git needs you to choose the final content.",
        (
            "Open {group1} and find the <<<<<<<, =======, >>>>>>> markers.",
            "Keep the correct lines and delete all three marker lines.",
            "Stage and finish: git add {group1} && git commit",
            "Run git status to confirm no other conflicted files remain.",
        ),
    ),
    Rule(
        "git",
        r"! \[rejected\].*non-fast-forward|failed to push some refs",
        "The remote has commits you do not have locally",
        "Someone (or you, from another machine) pushed first. Git refuses to overwrite their work.",
        (
            "Pull first: git pull --rebase",
            "Resolve any conflicts, then push again: git push",
            "Never force-push a shared branch unless the whole team agrees.",
        ),
    ),
    Rule(
        "git",
        r"error: pathspec '([^']+)' did not match",
        "Git does not know that branch or file name",
        "The name is misspelled, the branch exists only on the remote, or the file is untracked.",
        (
            "List branches: git branch -a",
            "Fetch remote branches: git fetch --all",
            "Check the exact spelling, including hyphens vs underscores.",
        ),
    ),
    Rule(
        "git",
        r"fatal: Authentication failed|Permission denied \(publickey\)",
        "GitHub/Git server rejected your credentials",
        "Your password/token/SSH key is missing, expired, or not authorised for this repository.",
        (
            "For HTTPS, create a Personal Access Token (GitHub: Settings > Developer settings) and use it instead of your password.",
            "For SSH, test with: ssh -T git@github.com and add your public key to GitHub if needed.",
            "Confirm you have write access to the repository.",
        ),
    ),
    Rule(
        "git",
        r"fatal: A branch named '([^']+)' already exists",
        "That branch name is already taken",
        "A branch called {group1} already exists locally.",
        (
            "Switch to it instead: git checkout {group1}",
            "Or pick a new name: git checkout -b {group1}-v2",
            "Delete the old one only if you are sure: git branch -D {group1}",
        ),
    ),
    Rule(
        "git",
        r"You are in 'detached HEAD' state",
        "You checked out a commit, not a branch",
        "New commits here are not attached to any branch and can be lost when you switch away.",
        (
            "Create a branch to keep your work: git checkout -b my-fix",
            "If you made no changes, just switch back: git checkout main",
        ),
    ),
    Rule(
        "git",
        r"error: Your local changes to the following files would be overwritten",
        "Uncommitted changes block switching/pulling",
        "Git will not overwrite files you have edited but not committed.",
        (
            "Commit them: git add . && git commit -m \"wip\"",
            "Or stash them: git stash, switch, then git stash pop.",
            "Or discard them if they are junk: git checkout -- <file>",
        ),
    ),
)

GENERIC = Rule(
    "unknown",
    r"(?s).*",
    "Error not in the offline knowledge base yet",
    "traceback-to-fix did not recognise this exact error. The last line of the traceback is still the most useful clue.",
    (
        "Read the LAST line first: it names the error type and the exact message.",
        "Find the first line that mentions YOUR file and line number; that is where it broke.",
        "Print the values involved on that line (type and content) to see what differed from your expectation.",
        "Search the exact error message in quotes; remove your file names and paths from the query.",
        "Reduce it: comment out code until the error disappears, then add pieces back.",
    ),
)


def detect_language(text: str) -> str:
    lowered = text.lower()
    if "traceback (most recent call last)" in lowered or ".py\"" in lowered or ".py'" in lowered:
        return "python"
    if "fatal:" in lowered or "git " in lowered or "merge conflict" in lowered:
        return "git"
    if "node_modules" in lowered or ".js:" in lowered or "npm err" in lowered:
        return "javascript"
    return "unknown"
