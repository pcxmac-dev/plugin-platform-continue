"""How cn is started: for each instance the inference plugins serve, the exact command, its environment and the files
written for it (golden texts in tests/data); the key in no command, no file and no line; what is dropped from its
environment; each refusal in its words; each option's effect; cn's global state and hook settings made and merged;
and that lines shown for one choice keep starting cn with that choice, whatever is chosen or started after them (a
configuration file for each choice, a global folder for each setting of Claude Code's hooks, the newest kept).
Nothing is started: a window's process and PATH are stand-ins."""
from __future__ import annotations

import hashlib
import json
import re
import shlex
from pathlib import Path

import pytest

from conftest import DROPPED_NAMES, ENV, HTTPS, KEY, KEY_VARIABLE, MODEL, chosen, installed, make
from liminal_libs import console, mounts
from liminal_libs.machines import harness, windows as machines_windows
from liminal_libs.machines.children import PLACEHOLDER
from plugin_platform_continue import constants, files

pytestmark = pytest.mark.usefixtures("admin_page")

DATA = Path(__file__).resolve().parent / "data"
ROWS = (("ollama/default", "qwen3:8b", "ollama.yaml"), ("llamacpp/gpu", MODEL, "llamacpp.yaml"),
        ("vllm/box", "Qwen/Qwen3-8B", "vllm.yaml"))


def words_of(line: str, system: str) -> list[str]:
    """A shown line's words as its shell reads them: sh's, or PowerShell's single-quoted ones."""
    if system == "windows":
        return [w.replace("''", "'") for w in re.findall(r"'((?:[^']|'')*)'", line)]
    return shlex.split(line)


def cn_files(argv, glob) -> tuple[Path, Path, Path]:
    """What a start of cn names: its configuration (--config), and the global state and hook settings of its global
    folder (CONTINUE_GLOBAL_DIR)."""
    words = list(argv)
    glob = Path(glob)
    return Path(words[words.index("--config") + 1]), glob / "index" / "globalContext.json", glob / "settings.json"


def shown(lines: list[str], system: str) -> tuple[Path, Path, Path]:
    """The files the lines of Command… (or of Open… without a window) start cn with."""
    named = next(line for line in lines if "CONTINUE_GLOBAL_DIR" in line)
    glob = words_of(named, system)[-1] if system == "windows" else shlex.split(named)[1].split("=", 1)[1]
    return cn_files(words_of(lines[-1], system), glob)


def command_files(p, project) -> tuple[Path, Path, Path]:
    return shown(p.command(str(project))["lines"], p.system)


def every_file(p) -> str:
    return "\n".join(path.read_text(encoding="utf-8") for path in sorted((p.home / "config").rglob("*"))
                     if path.is_file())


@pytest.mark.parametrize("system", ["windows", "linux"])
@pytest.mark.parametrize("server,model,golden", ROWS)
def test_each_instance_gets_its_configuration_word_for_word(tmp_path, user, project, system, server, model, golden):
    p = make(tmp_path, user, system)
    installed(p)
    chosen(p, server, model)
    config, state, hooks = command_files(p, project)
    text = (DATA / golden).read_text(encoding="utf-8")
    assert config.read_text(encoding="utf-8") == text
    plugin, instance = server.split("/")
    assert config.parent == p.home / "config" / "continue" / "configs"
    assert config.name == f"{plugin}-{instance}-{hashlib.sha256(text.encode('utf-8')).hexdigest()[:12]}.yaml"
    assert state.parent.parent == p.home / "config" / "continue" / "global"  # Claude Code's hooks off, the default
    assert json.loads(state.read_text(encoding="utf-8")) == {"autoUpdateCli": False}
    assert json.loads(hooks.read_text(encoding="utf-8")) == {"disableAllHooks": True}  # off, the default
    assert KEY not in every_file(p)


def test_the_command_and_its_environment_on_windows_with_a_desktop(windows, project):
    folder = installed(windows)
    chosen(windows, "llamacpp/gpu", MODEL)
    answer = windows.open(str(project))
    assert answer["ok"] and "opened in a window of its own" in answer["said"]
    made, = windows.out.popen.made
    env = made["env"]
    config, _, _ = cn_files(made["argv"], env["CONTINUE_GLOBAL_DIR"])
    node = folder / "node" / "node.exe"
    entry = folder / "cli" / "node_modules" / "@continuedev" / "cli" / "dist" / "cn.js"
    command = [str(node), str(entry), "--config", str(config), "--ask", "Fetch"]
    keep = ("CONTINUE_GLOBAL_DIR", "CONTINUE_METRICS_ENABLED", "CONTINUE_CLI_AUTO_UPDATED", "CONTINUE_API_BASE",
            constants.SECRET)
    assert made["argv"] == console.hold_command(command, keep=keep)
    assert config.read_text(encoding="utf-8") == (DATA / "llamacpp.yaml").read_text(encoding="utf-8")
    assert made["cwd"] == str(project) and made["creationflags"] == harness.NEW_CONSOLE | harness.BREAKAWAY
    assert env["CONTINUE_GLOBAL_DIR"] == str(windows.home / "config" / "continue" / "global")
    assert env["CONTINUE_METRICS_ENABLED"] == "0" and env["CONTINUE_CLI_AUTO_UPDATED"] == "true"
    assert env["CONTINUE_API_BASE"] == constants.CLOSED_BASE == "http" + "://127.0.0.1:9/"  # over the user's own
    assert env[constants.SECRET] == KEY  # the one place the key is
    for name in DROPPED_NAMES:
        if name != "CONTINUE_API_BASE":
            assert name not in env, name
    assert "GITHUB_TOKEN" not in env
    assert constants.SIGNATURE not in env  # Commit trailer on, cn's own way, by default
    assert KEY not in " ".join(made["argv"]) and KEY not in every_file(windows) and KEY not in json.dumps(answer)


def test_the_lines_to_paste_on_linux_unset_what_is_dropped_and_hold_no_key(linux, project):
    folder = installed(linux)
    chosen(linux, "llamacpp/gpu", MODEL)
    answer = linux.open(str(project))
    assert answer["said"] == harness.RUN_IT and linux.out.popen.made == []
    config, _, _ = shown(answer["lines"], "linux")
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
    config, _, _ = shown(lines, "windows")
    assert config.read_text(encoding="utf-8") == (DATA / "ollama.yaml").read_text(encoding="utf-8")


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


# -- lines shown for one choice keep meaning it ------------------------------------------------------------------------
@pytest.mark.parametrize("system", ["windows", "linux"])
def test_lines_shown_for_one_server_keep_starting_cn_with_that_server(tmp_path, user, project, system):
    """The review's case: the lines for llama.cpp / gpu (a key, hooks off) are kept; later vLLM / box (another
    machine, plain http, a key) is chosen with Claude Code's hooks on and its lines shown. The first lines' files still
    hold what they held: their server, their key's name for that server alone, and every hook off."""
    p = make(tmp_path, user, system)
    installed(p)
    chosen(p, "llamacpp/gpu", MODEL)
    first = p.command(str(project))["lines"]
    config1, state1, hooks1 = shown(first, system)
    text1 = config1.read_text(encoding="utf-8")
    chosen(p, "vllm/box", "Qwen/Qwen3-8B", hooks="on")
    p.app.serving["vllm"]["instances"][0]["key"] = "LIMINAL_AI_VLLM_BOX_KEY"
    p.login.kept["LIMINAL_AI_VLLM_BOX_KEY"] = "vllm-box-key-0123456789"
    p.refresh()
    second = p.command(str(project))["lines"]
    config2, state2, hooks2 = shown(second, system)
    assert config2 != config1 and hooks2.parent != hooks1.parent
    assert "gpu-box.example.test" in config2.read_text(encoding="utf-8")
    assert config1.read_text(encoding="utf-8") == text1  # as shown, with its own server's address
    assert '    apiBase: "http://127.0.0.1:9931/v1"' in text1 and "gpu-box" not in text1
    assert json.loads(hooks1.read_text(encoding="utf-8")) == {"disableAllHooks": True}  # still off for those lines
    assert json.loads(hooks2.read_text(encoding="utf-8")) == {}  # on, for these
    assert hooks2.parent == p.home / "config" / "continue" / "global-hooks"
    for state in (state1, state2):
        assert json.loads(state.read_text(encoding="utf-8")) == {"autoUpdateCli": False}
    chosen(p, "llamacpp/gpu", MODEL)  # the same choice again: the same lines and the same file
    assert p.command(str(project))["lines"] == first and config1.read_text(encoding="utf-8") == text1


def test_another_model_context_or_tools_is_another_configuration(windows, project):
    installed(windows)
    seen = set()
    for options in ({}, {"context": 8192}, {"tools": "no"}):
        chosen(windows, "ollama/default", "qwen3:8b", **options)
        seen.add(command_files(windows, project)[0])
    chosen(windows, "ollama/default", "llama3.2:3b")
    seen.add(command_files(windows, project)[0])
    assert len(seen) == 4 and all(path.is_file() for path in seen)
    chosen(windows, "ollama/default", "qwen3:8b", hooks="on")  # the hooks are the global folder's, not the file's
    assert command_files(windows, project)[0] in seen


def test_the_newest_configurations_are_kept_and_an_older_one_is_removed(windows, project):
    installed(windows)
    folder = windows.home / "config" / "continue" / "configs"
    folder.mkdir(parents=True)
    theirs = folder / "mine.yaml"
    theirs.write_text("name: not Liminal's\n", encoding="utf-8")
    made = []
    for n in range(constants.CONFIGS_KEPT + 3):
        windows.out.clock.now += 60  # each choice a minute after the one before
        chosen(windows, "llamacpp/cpu", "tiny.gguf", context=4096 + n)
        made.append(command_files(windows, project)[0])
    kept = sorted(path.name for path in folder.iterdir() if files.is_liminals(path.read_text(encoding="utf-8")))
    assert kept == sorted(path.name for path in made[-constants.CONFIGS_KEPT:])
    assert not any(path.exists() for path in made[:3]) and theirs.exists()  # a file not the plugin's is left
    windows.out.clock.now += 60
    chosen(windows, "llamacpp/cpu", "tiny.gguf", context=4096 + 3)  # the oldest kept, again: written anew, the newest
    assert command_files(windows, project)[0] == made[3] and all(path.exists() for path in made[3:])
    windows.out.clock.now += 60
    chosen(windows, "llamacpp/cpu", "tiny.gguf", context=8192)  # one more: the oldest now is the next one
    assert command_files(windows, project)[0].exists() and made[3].exists() and not made[4].exists()


def test_the_commit_trailer_follows_the_option_and_never_your_own_variable(tmp_path, user, project):
    p = make(tmp_path, user, "linux", env={**ENV, constants.SIGNATURE: "1"})
    installed(p)
    chosen(p, "ollama/default", "qwen3:8b")
    lines = p.command(str(project))["lines"]
    assert f"unset {constants.SIGNATURE}" in lines  # yours is left out, as every CONTINUE_* name is
    assert not any(line.startswith(f"export {constants.SIGNATURE}") for line in lines)
    chosen(p, "ollama/default", "qwen3:8b", trailer="off")
    lines = p.command(str(project))["lines"]
    assert f"export {constants.SIGNATURE}=1" in lines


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
    config, _, _ = command_files(windows, project)
    assert "contextLength: 8192" in config.read_text(encoding="utf-8")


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
        config, _, _ = command_files(windows, project)
        assert ('capabilities: ["tool_use"]' in config.read_text(encoding="utf-8")) is declared
    windows.app.serving["vllm"]["instances"][0]["models"][0]["tools"] = False
    windows.refresh()
    chosen(windows, "vllm/box", "Qwen/Qwen3-8B")
    config, _, _ = command_files(windows, project)
    assert "capabilities" not in config.read_text(encoding="utf-8")


def test_a_context_typed_is_given_over_the_servers(windows, project):
    installed(windows)
    chosen(windows, "ollama/default", "qwen3:8b", context=16384)
    config, _, _ = command_files(windows, project)
    text = config.read_text(encoding="utf-8")
    assert "contextLength: 16384" in text and "40960" not in text


def test_claude_codes_hooks_are_off_unless_chosen_and_the_rest_of_the_file_is_kept(windows, project):
    installed(windows)
    for name in ("global", "global-hooks"):
        hooks = windows.home / "config" / "continue" / name / "settings.json"
        hooks.parent.mkdir(parents=True)
        hooks.write_text(json.dumps({"hooks": {"Stop": []}, "disableAllHooks": name == "global-hooks"}),
                         encoding="utf-8")
    chosen(windows, "ollama/default", "qwen3:8b")
    _, _, off = command_files(windows, project)
    assert json.loads(off.read_text(encoding="utf-8")) == {"hooks": {"Stop": []}, "disableAllHooks": True}
    chosen(windows, "ollama/default", "qwen3:8b", hooks="on")
    _, _, on = command_files(windows, project)
    assert on != off and json.loads(on.read_text(encoding="utf-8")) == {"hooks": {"Stop": []}}
    assert json.loads(off.read_text(encoding="utf-8")) == {"hooks": {"Stop": []}, "disableAllHooks": True}


def test_cns_global_state_is_made_or_merged_with_its_self_update_off(windows, project):
    installed(windows)
    state = windows.home / "config" / "continue" / "global" / "index" / "globalContext.json"
    state.parent.mkdir(parents=True)
    state.write_text(json.dumps({"selectedModelByRole": {"chat": "x"}, "autoUpdateCli": True}), encoding="utf-8")
    chosen(windows, "ollama/default", "qwen3:8b")
    assert command_files(windows, project)[1] == state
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
    assert re.fullmatch(r"x-i-[0-9a-f]{12}\.yaml", files.config_name(at, text))
    assert files.config_name({"plugin": "../up", "name": "a b"}, text).startswith("up-a-b-")  # a name, never a path
