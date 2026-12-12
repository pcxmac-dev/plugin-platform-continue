"""The plugin conforms to the class contract (plugin API 2.2): liminal_libs.sources.conformance, read from the plugin
alone (nothing runs). A harness of the platform's AI plugins, drawn among the harnesses after OpenCode and Aider, its
icon Continue's own mark, with the harness hooks, editor actions and API facts."""
from __future__ import annotations

import ast
import re
import tomllib
from pathlib import Path

import liminal_libs
import plugin_platform_continue as module
from liminal_libs.machines.harness import Harness
from liminal_libs.sources.conformance import assert_module_conforms
from liminal_libs.ui import STATIC

HERE = Path(__file__).resolve().parent.parent


def release(version: str) -> tuple[int, ...]:
    return tuple(int(re.match(r"\d*", part).group() or 0) for part in str(version).split(".")[:3])


def test_the_plugin_conforms_to_the_class_contract():
    found = assert_module_conforms(module)
    assert [p.name for p in found] == ["continue"] and all(p.api == "2.2" and not p.is_record for p in found)
    assert {p.SYSTEM for p in found} == {"platform"} and {p.KIND for p in found} == {"machine"}
    assert all(p.apis and p.interface()["apis"] == [a.name for a in p.apis] for p in found)
    assert {(p.SECTION, p.GROUP, p.order) for p in found} == {("ai", "harness", 522)}
    assert isinstance(module.MACHINE, Harness) and module.MACHINE.title == "Continue"


def test_its_icon_is_its_makers_mark_drawn_by_the_library():
    """Continue's hexagon of three folded chevrons, in liminal-libs' icons.js from 1.62.0."""
    assert release(module.LIBS_FLOOR) == (1, 121, 1) == release(module.MACHINE.LIBS_FLOOR)
    assert release(liminal_libs.__version__) >= (1, 121, 1)
    drawn = set(re.findall(r"^\s*([a-z]+):\s*'", (STATIC / "icons.js").read_text(encoding="utf-8"), re.M))
    assert module.MACHINE.ICON == "continuedev" and "continuedev" in drawn


def test_its_hooks_include_the_harness_editor_actions_and_api_facts():
    p = module.MACHINE
    assert set(p.interface()["hooks"]) == {"present", "status", "refresh", "install", "uninstall", "use", "open",
                                          "command", "ask_models", "extension_install", "extension_remove",
                                          "editor_config", "api_facts"}
    assert "terminal" not in p.HOOKS and "check" not in p.HOOKS and p.STEPS == ()
    assert p.JOB_HOOKS == ("install", "extension_install") and p.CANCEL_HOOKS == ("install", "extension_install")
    assert {"setup", "run", "instances", "scan", "settings"}.isdisjoint(p.interface()["hooks"])


def test_what_it_declares_of_the_interface_it_shares():
    """The Internal API tab includes the separate API read, the harness's requests, its saved choice and notes."""
    p = module.MACHINE
    assert p.READ_HOOKS == ("api_facts",) and p.SERVICE_HOOKS == ()
    assert Harness.READ_HOOKS == ("command", "ask_models")  # the base's, which stay its own
    assert [row[1] for row in p.ASKS] == ["serving", "models_of"]
    assert p.KEEPS == ((p.variable("use"), p.KEEPS[0][1]),) and p.variable("use") == "LIMINAL_AI_CONTINUE_USE"
    assert p.INTERNAL_NOTES and all(isinstance(n, str) and len(n) <= 400 for n in p.INTERNAL_NOTES)
    for hook in ("status", "refresh", "extension_install", "extension_remove", "editor_config"):
        doc = (getattr(type(p), hook).__doc__ or "").strip()
        assert doc and doc[0].isupper(), hook  # its line on the Internal API tab


def test_a_copy_the_registry_hands_out_shares_what_the_plugin_keeps():
    p = module.ContinuePlugin()
    copy = p.with_(origin="test")
    assert copy is not p and copy._rt is p._rt


def test_its_version_is_pyprojects():
    project = tomllib.loads((HERE / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert module.__version__ == project["version"] == module.MACHINE.version == "0.2.0"
    assert project["dependencies"] == ["liminal-libs>=1.121.1"]
    assert "LIMINAL_LIB_REF: v1.121.1" in (HERE / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert project["entry-points"]["liminal.providers"] == {"continue": "plugin_platform_continue"}


def test_outside_addresses_live_in_its_constants_and_its_cards_alone():
    """Every outside address the plugin names is in constants.py or apis.py (the library names none)."""
    address = re.compile(r"[a-z][a-z0-9+.-]*://[A-Za-z0-9\[]")
    for path in sorted((HERE / "src" / "plugin_platform_continue").glob("*.py")):
        if path.name not in ("constants.py", "apis.py"):
            assert not address.search(path.read_text(encoding="utf-8")), path.name


def test_no_name_is_imported_and_left_unused():
    """Read from the source alone (an AST): a name a module imports is used there, named in its __all__, or imported
    on a line that says why it is not (noqa: an import for what importing it does)."""
    for path in sorted([*HERE.glob("src/**/*.py"), *HERE.glob("tests/*.py")]):
        text = path.read_text(encoding="utf-8")
        tree, lines = ast.parse(text), text.splitlines()
        used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        named = {e.value for node in ast.walk(tree) if isinstance(node, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == "__all__" for t in node.targets)
                 for e in node.value.elts if isinstance(e, ast.Constant)}
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)) and "noqa" not in lines[node.lineno - 1]:
                for alias in node.names:
                    name = (alias.asname or alias.name).split(".")[0]
                    assert name in used or name in named or name == "annotations", f"{path.name}: {name}"


def test_no_line_is_longer_than_120_characters():
    for path in sorted([*HERE.glob("src/**/*.py"), *HERE.glob("tests/*.py"), *HERE.glob("*.md"),
                        HERE / "pyproject.toml", HERE / ".github" / "workflows" / "ci.yml"]):
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            assert len(line) <= 120, f"{path.name}:{n} is {len(line)} characters"
