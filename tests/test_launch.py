"""How cn is started: for each instance the inference plugins serve, the exact command, its environment and the files
written for it (golden texts in tests/data); the key in no command, no file and no line; what is dropped from its
environment; each refusal in its words; each option's effect; cn's global state and hook settings made and merged.
Nothing is started: a window's process and PATH are stand-ins."""
from __future__ import annotations

import json
import shlex
from pathlib import Path

import pytest

from conftest import DROPPED_NAMES, HTTPS, KEY, KEY_VARIABLE, MODEL, chosen, installed, make
from liminal_libs import console, mounts
from liminal_libs.machines import harness, windows as machines_windows
from liminal_libs.machines.children import PLACEHOLDER
from plugin_platform_continue import constants, files

DATA = Path(__file__).resolve().parent / "data"
ROWS = (("ollama/default", "qwen3:8b", "ollama.yaml"), ("llamacpp/gpu", MODEL, "llamacpp.yaml"),
        ("vllm/box", "Qwen/Qwen3-8B", "vllm.yaml"))


def cn_files(p):
    """config.yaml, cn's global state and its own hook settings, as the plugin writes them."""
    folder = p.home / "config" / "continue"
    glob = folder / "global"
    return folder / "config.yaml", glob / "index" / "globalContext.json", glob / "settings.json"


def every_file(p) -> str:
    return "\n".join(path.read_text(encoding="utf-8") for path in sorted((p.home / "config").rglob("*"))
                     if path.is_file())


@pytest.mark.parametrize("system", ["windows", "linux"])
@pytest.mark.parametrize("server,model,golden", ROWS)
def test_each_instance_gets_its_configuration_word_for_word(tmp_path, user, project, system, server, model, golden):
    p = make(tmp_path, user, system)
    installed(p)
    chosen(p, server, model)
    p.command(str(project))
    config, state, hooks = cn_files(p)
    assert config.read_text(encoding="utf-8") == (DATA / golden).read_text(encoding="utf-8")
    assert json.loads(state.read_text(encoding="utf-8")) == {"autoUpdateCli": False}
    assert json.loads(hooks.read_text(encoding="utf-8")) == {"disableAllHooks": True}  # off, the default
    assert KEY not in every_file(p)


def test_the_command_and_its_environment_on_windows_with_a_desktop(windows, project):
    folder = installed(windows)
    chosen(windows, "llamacpp/gpu", MODEL)
    answer = windows.open(str(project))
    assert answer["ok"] and "opened in a window of its own" in answer["said"]
    made, = windows.out.popen.made
    config, _, _ = cn_files(windows)
    node = folder / "node" / "node.exe"
    entry = folder / "cli" / "node_modules" / "@continuedev" / "cli" / "dist" / "cn.js"
    command = [str(node), str(entry), "--config", str(config), "--ask", "Fetch"]
    assert made["argv"] == console.hold_command(command)
    assert made["cwd"] == str(project) and made["creationflags"] == harness.NEW_CONSOLE | harness.BREAKAWAY
    env = made["env"]
    assert env["CONTINUE_GLOBAL_DIR"] == str(windows.home / "config" / "continue" / "global")
    assert env["CONTINUE_METRICS_ENABLED"] == "0" and env["CONTINUE_CLI_AUTO_UPDATED"] == "true"
    assert env["CONTINUE_API_BASE"] == constants.CLOSED_BASE == "http" + "://127.0.0.1:9/"  # over the user's own
    assert env[constants.SECRET] == KEY  # the one place the key is
    for name in DROPPED_NAMES:
        if name != "CONTINUE_API_BASE":
            assert name not in env, name
    assert env["GITHUB_TOKEN"] == "gh-kept-as-in-your-terminal"  # what it does not name reaches it, as in your terminal
    assert KEY not in " ".join(made["argv"]) and KEY not in every_file(windows) and KEY not in json.dumps(answer)


def test_the_lines_to_paste_on_linux_unset_what_is_dropped_and_hold_no_key(linux, project):
    folder = installed(linux)
    chosen(linux, "llamacpp/gpu", MODEL)
    answer = linux.open(str(project))
    assert answer["said"] == harness.RUN_IT and linux.out.popen.made == []
    config, _, _ = cn_files(linux)
    glob = linux.home / "config" / "continue" / "global"
    argv = [str(folder / "node" / "bin" / "node"),
            str(folder / "cli" / "node_modules" / "@continuedev" / "cli" / "dist" / "cn.js"),
            "--config", str(config), "--ask", "Fetch"]
    assert answer["lines"] == [*(f"unset {n}" for n in sorted(DROPPED_NAMES)),
                               f"export CONTINUE_GLOBAL_DIR={shlex.quote(str(glob))}",
                               "export CONTINUE_METRICS_ENABLED=0", "export CONTINUE_CLI_AUTO_UPDATED=true",
                               f"export CONTINUE_API_BASE={shlex.quote(constants.CLOSED_BASE)}",
                               f"export LIMINAL_SERVER_KEY={shlex.quote(PLACEHOLDER)}",
                               f"cd {shlex.quote(str(project))}", shlex.join(argv)]
    assert linux.command(str(project))["lines"] == answer["lines"]
    assert KEY not in json.dumps(answer) and KEY not in every_file(linux)


def test_the_lines_on_windows_without_a_desktop_are_powershells(tmp_path, user, project):
    p = make(tmp_path, user, "windows", desktop=False)
    installed(p)
    chosen(p, "ollama/default", "qwen3:8b")
    answer = p.open(str(project))
    assert answer["said"] == harness.RUN_IT and p.out.popen.made == []
    q = machines_windows.quote
    lines = answer["lines"]
    assert lines[:len(DROPPED_NAMES)] == [f"Remove-Item Env:{n} -ErrorAction SilentlyContinue"
                                          for n in sorted(DROPPED_NAMES)]
    assert f"$env:CONTINUE_API_BASE = {q(constants.CLOSED_BASE)}" in lines
    assert not any("LIMINAL_SERVER_KEY" in line for line in lines)  # no key kept for Ollama: none named
    assert lines[-2] == f"Set-Location -LiteralPath {q(str(project))}" and lines[-1].startswith("& ")
    assert p.command(str(project))["lines"] == lines


def test_drop_holds_every_hosted_provider_and_tool_of_the_plan():
    assert constants.DROP == (
        "ANTHROPIC_*", "OPENAI_*", "AZURE_OPENAI_*", "OPENROUTER_*", "GEMINI_*", "GOOGLE_API_KEY",
        "GOOGLE_GENERATIVE_AI_API_KEY", "MISTRAL_*", "GROQ_*", "DEEPSEEK_*", "XAI_*", "COHERE_*", "TOGETHER_*",
        "FIREWORKS_*", "PERPLEXITY_*", "HF_TOKEN", "OLLAMA_*", "LM_STUDIO_*", "HOSTED_VLLM_*", "LITELLM_*", "OTEL_*",
        "OPENCODE_*", "AIDER_*", "CONTINUE_*")


def test_every_pair_of_liminals_is_dropped_by_the_base_too(windows, project):
    installed(windows)
    chosen(windows, "ollama/default", "qwen3:8b")
    windows.open(str(project))
    env = windows.out.popen.made[0]["env"]
    assert not any(name in env for name in ("MASSIVE_API_KEY", KEY_VARIABLE, "LIMINAL_AI_CONTINUE_USE"))
    assert constants.SECRET not in env  # no key kept for Ollama's instance: none handed over


# -- refusals ----------------------------------------------------------------------------------------------------------
def refusal(call) -> str:
    with pytest.raises(ValueError) as caught:
        call()
    return str(caught.value)


def test_a_server_that_does_not_say_the_models_context_is_refused_until_it_is_given(windows, project):
    installed(windows)
    chosen(windows, "llamacpp/cpu", "tiny.gguf")
    assert refusal(lambda: windows.command(str(project))) == ("llama.cpp / cpu does not say tiny.gguf's context: give "
                                                              "it under Use… (Context)")
    chosen(windows, "llamacpp/cpu", "tiny.gguf", context=8192)
    windows.command(str(project))
    assert "contextLength: 8192" in cn_files(windows)[0].read_text(encoding="utf-8")


def test_a_stopped_instance_is_refused_by_open_and_not_by_command(windows, project):
    installed(windows)
    chosen(windows, "llamacpp/cpu", "tiny.gguf", context=8192)
    assert refusal(lambda: windows.open(str(project))) == ("llama.cpp / cpu is not running: start it on llama.cpp's "
                                                           "page first")
    assert windows.command(str(project))["ok"]


def test_a_folder_on_another_systems_drive_is_refused(windows, project, monkeypatch):
    installed(windows)
    chosen(windows, "ollama/default", "qwen3:8b")
    monkeypatch.setattr(mounts, "foreign", lambda path, *a, **k: str(path) == str(project))
    assert refusal(lambda: windows.open(str(project))) == (f"{project} is on another system's drive: open it from "
                                                           "that system's platform")
    assert windows.out.popen.made == []


def test_its_own_folder_on_another_systems_drive_is_refused(windows, project, monkeypatch):
    installed(windows)
    chosen(windows, "ollama/default", "qwen3:8b")
    monkeypatch.setattr(mounts, "foreign", lambda path, *a, **k: str(path) == str(windows.home))
    assert "is on another system's drive: set LIMINAL_PLATFORM_DIR" in refusal(lambda: windows.command(str(project)))


def test_not_installed_or_nothing_chosen_is_refused(windows, project):
    assert refusal(lambda: windows.command(str(project))) == "Continue is not installed here: Install… first"
    installed(windows)
    assert refusal(lambda: windows.command(str(project))) == harness.CHOOSE


# -- options -----------------------------------------------------------------------------------------------------------
def test_tools_follow_the_option_and_else_the_servers_word(windows, project):
    installed(windows)
    for options, declared in (({}, True), ({"tools": "no"}, False), ({"tools": "yes"}, True)):
        chosen(windows, "vllm/box", "Qwen/Qwen3-8B", **options)  # its server says nothing of its tools
        windows.command(str(project))
        assert ('capabilities: ["tool_use"]' in cn_files(windows)[0].read_text(encoding="utf-8")) is declared
    windows.app.serving["vllm"]["instances"][0]["models"][0]["tools"] = False
    windows.refresh()
    chosen(windows, "vllm/box", "Qwen/Qwen3-8B")
    windows.command(str(project))
    assert "capabilities" not in cn_files(windows)[0].read_text(encoding="utf-8")


def test_a_context_typed_is_given_over_the_servers(windows, project):
    installed(windows)
    chosen(windows, "ollama/default", "qwen3:8b", context=16384)
    windows.command(str(project))
    text = cn_files(windows)[0].read_text(encoding="utf-8")
    assert "contextLength: 16384" in text and "40960" not in text


def test_claude_codes_hooks_are_off_unless_chosen_and_the_rest_of_the_file_is_kept(windows, project):
    installed(windows)
    _, _, hooks = cn_files(windows)
    hooks.parent.mkdir(parents=True)
    hooks.write_text(json.dumps({"hooks": {"Stop": []}, "disableAllHooks": False}), encoding="utf-8")
    chosen(windows, "ollama/default", "qwen3:8b")
    windows.command(str(project))
    assert json.loads(hooks.read_text(encoding="utf-8")) == {"hooks": {"Stop": []}, "disableAllHooks": True}
    chosen(windows, "ollama/default", "qwen3:8b", hooks="on")
    windows.command(str(project))
    assert json.loads(hooks.read_text(encoding="utf-8")) == {"hooks": {"Stop": []}}


def test_cns_global_state_is_made_or_merged_with_its_self_update_off(windows, project):
    installed(windows)
    _, state, _ = cn_files(windows)
    state.parent.mkdir(parents=True)
    state.write_text(json.dumps({"selectedModelByRole": {"chat": "x"}, "autoUpdateCli": True}), encoding="utf-8")
    chosen(windows, "ollama/default", "qwen3:8b")
    windows.command(str(project))
    assert json.loads(state.read_text(encoding="utf-8")) == {"selectedModelByRole": {"chat": "x"},
                                                              "autoUpdateCli": False}
    state.write_text("{not json", encoding="utf-8")  # cn would delete it and turn its self-update on again
    windows.command(str(project))
    assert json.loads(state.read_text(encoding="utf-8")) == {"autoUpdateCli": False}
    assert not list(state.parent.glob("*.part"))  # written whole


def test_the_files_texts_are_yaml_scalars_whatever_was_typed():
    at = {"plugin": "x", "plugin_title": 'A "quoted" title', "name": "i", "native": "", "openai": HTTPS + "h/v1"}
    text = files.config_yaml(at, "m:1é", 4096, keyed=False, tools=False)
    assert '  - name: "A \\"quoted\\" title / i: m:1\\u00e9"' in text and '    apiKey: "none"' in text
    assert files.is_liminals(text.splitlines()[0]) and not files.is_liminals("name: Main Config")
