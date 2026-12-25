"""Compare the README and docs pages with the source, the locale files and the tests."""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "ovos_option_matcher_fuzzy"
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
errors = []


def check(ok, message):
    if not ok:
        errors.append(message)


def value(node, env):
    """Evaluate the small expressions that the tests and the examples use."""
    if isinstance(node, ast.Name):
        return env[node.id]
    if isinstance(node, ast.Subscript):
        return value(node.value, env)[ast.literal_eval(node.slice)]
    if isinstance(node, ast.Call) and node.func.id == "_items":
        return [f"item {i}" for i in range(1, ast.literal_eval(node.args[0]) + 1)]
    if isinstance(node, ast.ListComp):
        return eval(compile(ast.Expression(node), "page", "eval"), {"__builtins__": {"range": range}})
    return ast.literal_eval(node)


def case(call, env):
    """(utterance, options, lang) of a match_option call."""
    args = [value(a, env) for a in call.args]
    lang = {k.arg: value(k.value, env) for k in call.keywords}.get("lang", "en-US")
    return args[0], tuple(args[1]), lang.lower()


def is_match(node):
    return isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "match_option"


def tested_cases():
    """Each (case, result) that a test asserts."""
    found = set()
    for path in sorted((ROOT / "test").glob("test_*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        module = {}
        for node in tree.body:
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.List):
                module[node.targets[0].id] = ast.literal_eval(node.value)
        for func in (n for n in tree.body if isinstance(n, ast.FunctionDef)):
            calls = {n.targets[0].id: n.value for n in ast.walk(func)
                     if isinstance(n, ast.Assign) and is_match(n.value)}
            for node in ast.walk(func):
                if not (isinstance(node, ast.Assert) and isinstance(node.test, ast.Compare)):
                    continue
                left = node.test.left
                call = calls.get(left.id) if isinstance(left, ast.Name) else left
                if not is_match(call):
                    continue
                try:
                    found.add((case(call, module), value(node.test.comparators[0], module)))
                except KeyError:  # parametrized argument
                    continue
    return found


def check_examples():
    tested = tested_cases()
    count = 0
    for page in PAGES:
        env = {}
        for block in re.findall(r"^```python\n(.*?)^```", page.read_text(encoding="utf-8"), re.S | re.M):
            for line in block.splitlines():
                if line.startswith("options = "):
                    env["options"] = value(ast.parse(line).body[0].value, env)
                if not line.startswith("matcher.match_option("):
                    continue
                code, _, result = line.partition("  #")
                count += 1
                if not result:
                    check(False, f"{page.name}: example with no result: {line}")
                    continue
                key = (case(ast.parse(code.strip()).body[0].value, env), ast.literal_eval(result.strip()))
                check(key in tested, f"{page.name}: no test asserts: {line}")
    print(f"examples compared with test assertions: {count}")


def check_defaults():
    tree = ast.parse((PACKAGE / "__init__.py").read_text(encoding="utf-8"))
    default = next(n.args[1].value for n in ast.walk(tree)
                   if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "get"
                   and n.args and getattr(n.args[0], "value", None) == "min_conf")
    rows = 0
    for page in PAGES:
        for line in page.read_text(encoding="utf-8").splitlines():
            if line.startswith("| `min_conf` |"):
                rows += 1
                check(f"| `{default}` |" in line, f"{page.name}: min_conf default is {default}")
    check(rows == 2, f"expected 2 min_conf rows, found {rows}")
    how = (ROOT / "docs" / "how-it-works.md").read_text(encoding="utf-8")
    check(f"The default `min_conf` is `{default}`." in how, f"how-it-works.md: min_conf default is {default}")
    print(f"min_conf default {default} compared with {rows} table rows")


def check_entry_point():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    group = "opm.agents.option_matcher"
    name = next(iter(project["entry-points"][group]))
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    config = (ROOT / "docs" / "configuration.md").read_text(encoding="utf-8")
    integration = (ROOT / "docs" / "integration.md").read_text(encoding="utf-8")
    check(f"| `skills.ask_selection_plugin` | `mycroft.conf` | `{name}` |" in readme,
          f"README.md: default plugin is {name}")
    check(f"The entry point name is `{name}`, in the group `{group}`." in config,
          f"configuration.md: entry point is {name} in {group}")
    check(f"3. `{name}`." in config, f"configuration.md: fallback is {name}")
    check(f'[project.entry-points."{group}"]' in integration, f"integration.md: group is {group}")
    count = 0
    for page in PAGES:
        text = page.read_text(encoding="utf-8")
        for block in re.findall(r"^```json\n(.*?)^```", text, re.S | re.M):
            data = json.loads(block)
            found = data.get("skills", data)["ask_selection_plugin"]
            count += 1
            check(found == name, f"{page.name}: JSON names {found}, entry point is {name}")
        for found in re.findall(r'load_option_matcher_plugin\("([^"]+)"\)', text):
            count += 1
            check(found == name, f"{page.name}: loads {found}, entry point is {name}")
    print(f"entry point {name} compared with {count} snippets")


def entries(path):
    return [w.strip() for w in path.read_text(encoding="utf-8").splitlines() if w.strip()]


def check_locales():
    shipped = {p.parent.name: entries(p) for p in (PACKAGE / "locale").glob("*/last.voc")}
    copy = {p.parent.name: entries(p) for p in (ROOT / "locale").glob("*/last.voc")}
    check(shipped == copy, "locale/ and ovos_option_matcher_fuzzy/locale/ differ")
    page = (ROOT / "docs" / "localization.md").read_text(encoding="utf-8")
    table = {}
    for tag, cell in re.findall(r"^\| `([^`]+)` \| [^|]+\| ([^|]+) \|$", page, re.M):
        if cell.startswith("`"):
            table[tag] = re.findall(r"`([^`]+)`", cell)
        else:
            check(tag not in shipped, f"localization.md: {tag} has a file")
    check(table == shipped, "localization.md table differs from the last.voc files: "
          f"{sorted(t for t in table.keys() | shipped.keys() if table.get(t) != shipped.get(t))}")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    check(f"[{len(shipped)} languages]" in readme, f"README.md: {len(shipped)} languages ship")
    print(f"last.voc files compared: {len(shipped)}, table rows with entries: {len(table)}")


check_examples()
check_defaults()
check_entry_point()
check_locales()
for error in errors:
    print(f"FAIL {error}")
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
