"""What the page shows: a status that runs nothing and asks nothing over the network; "Before you use it", its rows
and those that depend on the instance chosen; Open…'s words ending in what Continue must say before each start; its
problem and facts; the order of its tables; its API facts. Nothing is started: every outside thing is a stand-in."""
from __future__ import annotations

import pytest

from conftest import KEY, MODEL, chosen, installed, make, table
from plugin_platform_continue import page

pytestmark = pytest.mark.usefixtures("admin_page")

ALWAYS = ["End of life", "What cn sends at every start", "Claude Code's hooks", "It acts as you", "Its own folder",
          "Commits", "The editors", "Programs it starts by itself", "Node.js"]


def rows(status: dict) -> dict:
    return {r[0]: r[1] for r in table(status, "Before you use it")["rows"]}


@pytest.mark.parametrize("system", ["windows", "linux"])
def test_a_status_runs_nothing_and_asks_nothing_over_the_network(tmp_path, user, system):
    p = make(tmp_path, user, system)
    installed(p)
    chosen(p, "llamacpp/gpu", MODEL)
    status = p.status()
    assert status["valid"] and status["present"]
    assert p.out.opener.asked == [] and p.out.streamer.ran == [] and p.out.popen.made == []
    assert p.out.runner.asked == []
    assert {name for name, hook, _ in p.app.asked} == {"ollama", "llamacpp", "vllm"}
    assert {hook for _, hook, _ in p.app.asked} == {"serving"}  # what they hold: no network, no process
    assert KEY not in repr(status)


def test_before_you_use_it_says_what_continue_is_and_does(windows):
    status = windows.status()
    said = rows(status)
    assert list(said) == ALWAYS  # nothing chosen yet: the rows that hold for every start
    assert "Continue is finished" in said["End of life"] and "2026-07-21" in said["End of life"]
    assert "api.continue.dev (cn/info)" in said["What cn sends at every start"]
    assert "It has no switch" in said["What cn sends at every start"]
    assert "MachineGuid" in said["What cn sends at every start"]
    assert said["Claude Code's hooks"].startswith("Off (under Use…, the default)")
    assert "Shift+Tab switches to plan mode" in said["It acts as you"]
    assert "out of the box it fetches any address without asking" in said["It acts as you"]
    assert "reached its end of life on 2026-04-30" in said["Node.js"]
    assert "REG.exe" in said["Programs it starts by itself"]


def test_the_rows_that_depend_on_the_instance_chosen(windows):
    installed(windows)
    chosen(windows, "vllm/box", "Qwen/Qwen3-8B", context=65536, hooks="on")
    said = rows(windows.status())
    assert said["Plain http"].startswith("vLLM / box is asked over plain http on another machine")
    assert "is not listed as calling tools on vLLM / box" in said["The model's tools"]
    assert said["Claude Code's hooks"].startswith("On (under Use…)")
    context = said["The context"]
    assert "within 65,536 tokens (yours, under Use…)" in context  # A-revisions M6: both numbers
    assert "You gave 65,536 tokens, and vLLM / box says 32,768 for Qwen/Qwen3-8B" in context
    chosen(windows, "ollama/default", "qwen3:8b")
    said = rows(windows.status())
    assert "within 40,960 tokens (Ollama / default's word)" in said["The context"]
    assert "You gave" not in said["The context"] and "Plain http" not in said and "The model's tools" not in said


@pytest.mark.parametrize("server,model,typed,said,past", [
    ("vllm/box", "Qwen/Qwen3-8B", 65536, "32,768", "vLLM refuses each request with an error"),
    ("llamacpp/gpu", MODEL, 65536, "32,768", "llama.cpp's server refuses each request with an error"),
    ("ollama/default", "qwen3:8b", 65536, "40,960", "Ollama leaves out the oldest messages that do not fit, without a "
                                                     "word"),
])
def test_a_context_larger_than_the_servers_says_what_that_server_does_then(windows, server, model, typed, said, past):
    """The review's case: the row said that the server cuts what does not fit, which is Ollama's way alone (its
    chatPrompt at 0.40.16); vLLM 0.33.0 (get_max_tokens) and llama.cpp b12359's server (server-context.cpp) refuse
    a request past their context."""
    installed(windows)
    chosen(windows, server, model, context=typed)
    context = rows(windows.status())["The context"]
    assert f"once what cn sends is longer than that, {past}. Give a Context no larger than {said} under Use…." in (
        context)
    assert "the server cuts what does not fit" not in context
    other = page.context({"plugin_title": "Another", "name": "x", "native": "sglang"}, "m", typed, typed, 4096)
    assert "what the server does then is its own" in other[1]


def test_the_commits_row_names_the_trailers_switch(windows):
    """The review's case: the row said every commit carries the trailer, while cn has a switch for it, which the
    plugin's drop of CONTINUE_* took away from you: Use… now offers it (Commit trailer)."""
    installed(windows)
    commits = rows(windows.status())["Commits"]
    assert commits.startswith("cn asks the model to end each commit message it writes with Generated with Continue")
    assert "Commit trailer under Use… turns that off (CONTINUE_CLI_DISABLE_COMMIT_SIGNATURE)" in commits
    assert "one of your own is not read from here" in commits
    chosen(windows, "ollama/default", "qwen3:8b", trailer="off")
    assert rows(windows.status())["Commits"].startswith(
        "Off (under Use…, Commit trailer): CONTINUE_CLI_DISABLE_COMMIT_SIGNATURE is set for it")
    use = next(f for f in windows.status()["forms"] if f["id"] == "ai-use")
    assert [f["name"] for f in use["fields"]][-4:] == ["context", "tools", "hooks", "trailer"]


def test_its_self_update_words_name_what_update_still_does(windows):
    """The review's case: "its self-update is off twice" left out cn's /update (Run update), which runs npm i -g with
    the npm on your PATH (UpdateService.performUpdate at the commit 1.5.47 was built from)."""
    sends = rows(windows.status())["What cn sends at every start"]
    assert "its automatic self-update is off twice (autoUpdateCli false, CONTINUE_CLI_AUTO_UPDATED)" in sends
    assert ("Its /update command is yours to run: Run update there installs the newest cn with the npm on your PATH "
            "and your own npm settings, into that npm's global folder, never into this plugin's copy") in sends


def test_its_folders_are_named_as_this_system_writes_them_and_follow_the_hooks(windows):
    """The review's case: on Windows two rows printed C:\\...\\ai\\continue/config/continue/global/permissions.yaml (a
    path is now written as this system's Path writes it: the same with either separator on Linux)."""
    said = rows(windows.status())
    glob = windows.home / "config" / "continue" / "global"
    assert f"Continue + don't ask again is kept in {glob / 'permissions.yaml'}." in said["It acts as you"]
    assert f"development data in {glob}, not in your ~/.continue." in said["Its own folder"]
    installed(windows)
    chosen(windows, "ollama/default", "qwen3:8b", hooks="on")
    said = rows(windows.status())
    hooked = windows.home / "config" / "continue" / "global-hooks"
    assert f"kept in {hooked / 'permissions.yaml'}." in said["It acts as you"]
    assert f"data in {hooked}, not in your ~/.continue. With Claude Code's hooks on it has this global folder" in (
        said["Its own folder"])


def test_open_says_what_continue_must_say_before_each_start(windows):
    installed(windows)
    chosen(windows, "ollama/default", "qwen3:8b")
    words = next(f for f in windows.status()["forms"] if f["id"] == "ai-open")["confirm"]["words"]
    assert words.startswith("A terminal window opens there with Continue started against Ollama / default.")
    assert words.endswith(page.open_words(False)) and "are off (Use…)" in words
    assert "asks api.continue.dev for its newest version and sends a hashed id of this machine" in words
    chosen(windows, "ollama/default", "qwen3:8b", hooks="on")
    words = next(f for f in windows.status()["forms"] if f["id"] == "ai-open")["confirm"]["words"]
    assert words.endswith(page.open_words(True)) and "It runs the hooks of your Claude Code settings" in words


def test_its_problem_facts_and_tables(tmp_path, user):
    p = make(tmp_path, user, "windows", found={"code": "C:\\VS Code\\bin\\code.cmd"})
    installed(p)
    status = p.status()
    assert status["problem"].endswith(page.PROBLEM)
    assert status["pinned"] == "cn 1.5.47 on Node.js 20.20.2; Continue for VS Code 2.0.0"
    assert status["sends"] == page.SENDS
    assert status["editor"] == ("VS Code C:\\VS Code\\bin\\code.cmd; Continue for VS Code not installed; Liminal's "
                                "configuration not written")
    assert [t["title"] for t in status["tables"]] == ["Before you use it", "Model servers", "Editor extension"]
    assert status["installed"].startswith("1.5.47, installed by this plugin in") and "Node.js 20.20.2" in (
        status["installed"])
    assert "yours" not in status
    assert p.about == page.ABOUT and "end of life" in p.about


def test_the_install_is_said_with_continues_state_before_it_is_asked(windows):
    status = windows.status()
    assert status["installed"] == "not installed: Install… brings Continue CLI 1.5.47 (about 46.0 MB)"
    words = next(f for f in status["forms"] if f["id"] == "ai-install")["confirm"]["words"]
    assert words.startswith("Node.js 20.20.2 (node-v20.20.2-win-x64.zip, a copy of the plugin's own) and "
                            "@continuedev/cli 1.5.47 with the packages npm resolves for it on the day")
    assert "Continue is end of life: this is its final build, and no fix will come." in words


def test_its_api_facts_ask_nothing(windows):
    installed(windows)
    chosen(windows, "ollama/default", "qwen3:8b")
    facts = windows.api_facts()
    assert facts["Continue CLI (cn)"]["Installed"].startswith("1.5.47 in ")
    assert facts["Continue CLI (cn)"]["Started against"] == "ollama/default: qwen3:8b"
    assert facts["Continue for VS Code"] == {"VS Code": "not found on PATH", "Continue for VS Code": "not installed",
                                             "Liminal's configuration": "not written"}
    assert facts["Node.js and npm"]["Node.js"] == "20.20.2, the plugin's own"
    assert windows.app.asked == [] and windows.out.opener.asked == [] and windows.out.streamer.ran == []


def test_a_library_older_than_its_floor_refuses_every_own_hook(windows, monkeypatch):
    import liminal_libs

    monkeypatch.setattr(liminal_libs, "__version__", "1.121.0")
    status = windows.status()
    assert not status["valid"] and "needs liminal-libs 1.121.1 or newer" in status["why"]
    for call in (lambda: windows.extension_install(True), lambda: windows.extension_remove(True),
                 lambda: windows.editor_config("write")):
        with pytest.raises(ValueError) as caught:
            call()
        assert "needs liminal-libs 1.121.1 or newer" in str(caught.value)
