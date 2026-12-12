"""D61 admin proof does not replace the audience check on Continue's editor actions.

Exercise the library's App with a verified admin request. Only its page may install or remove the extension and
write or delete the editor configuration. Other plugins can still request reads inside that admin request.
"""
from __future__ import annotations

import json

import pytest

from conftest import Pairs, make, serving
from liminal_libs import internal
from liminal_libs.apps import App, asking
from liminal_libs.machines.harness import Harness
from liminal_libs.machines.plugin import MachinePlugin
from plugin_platform_continue import MACHINE, ContinuePlugin, constants
from test_editor import CODE_WINDOWS, code_does, vsix_pinned

pytestmark = pytest.mark.usefixtures("admin")

TARGET = "win32-x64"  # the extension's package for the stand-in VS Code
CHANGES = ("extension_install", "extension_remove", "editor_config")  # what it adds to the harness's changes
READS = ("present", "status", "refresh", "command", "ask_models", "api_facts")
BASES = Harness.PAGE_ONLY_HOOKS
ASKS = {  # each change as an ask, its second confirmation said: an argument the asker sets
    "extension_install": (True,),
    "extension_remove": (True,),
    "editor_config": ("write",),
}


class Neighbour(MachinePlugin):
    """Another plugin of the platform, asking Continue's plugin through its app as any plugin may (the MCP plugin for
    a local agent)."""

    name, title = "neighbour", "Neighbour"

    def wants(self, hook, *args):
        """Not a hook: one of Continue's plugin's asked through the app."""
        return self.app.ask("continue", hook, *args)


class Serves(MachinePlugin):
    """Ollama's plugin as a harness asks it through the app: what conftest's `serving` says it serves. A harness asks
    in the platform's form, the arguments as one list, which the library's own App hands on as one argument."""

    name, title = "ollama", "Ollama"
    HOOKS = (*MachinePlugin.HOOKS, "serving", "models_of")
    READ_HOOKS = ("serving", "models_of")
    SERVICE_HOOKS = ("serving", "models_of")

    def serving(self, name=""):
        """What it serves: its instances, as a model server's plugin says them."""
        return serving()["ollama"]

    def models_of(self, name):
        """One instance's models, asked now."""
        return {"said": "Ollama / default lists 2 models", "ok": True, "asked": "", "models": []}


class Platform(App):
    """The library's App asking as the platform does: from its page's route, the page named in so many words, or from
    its own code, no one named."""

    NAME, TITLE, ICON = "platform", "Platform", "chip"

    def from_page(self, hook, *args, **more):
        """As the page's route asks a hook."""
        with asking.asking(asking.PAGE):
            return self.ask("continue", hook, *args, **more)

    def on_its_own(self, hook, *args):
        """As the app's own code asks a hook."""
        return self.ask("continue", hook, *args)


@pytest.fixture
def attached(tmp_path, user, monkeypatch):
    """The plugin on the library's App beside a model server's plugin and another, with VS Code's command found, the
    extension's package pinned and served by the stand-in Open VSX, and a choice kept under Use…; let go after."""
    p = make(tmp_path, user, "windows", attached=False, found={"code": CODE_WINDOWS})
    pairs = Pairs()
    app, serves, neighbour = Platform(log=lambda m: None, login=pairs), Serves(), Neighbour()
    for plugin in (p, serves, neighbour):
        app.attach(plugin)
    pairs.kept[p.variable("use")] = json.dumps({"v": 1, "server": "ollama/default", "model": "qwen3:8b",
                                                "folder": "", "options": {}})
    data = b"PK a stand-in package " * 100
    vsix_pinned(monkeypatch, TARGET, data)
    p.out.opener.files[constants.vsix_url(TARGET)] = data
    p.out.streamer.does = code_does(user, TARGET)
    yield app, neighbour, p, user / ".continue" / "configs" / "liminal.yaml"
    for plugin in (neighbour, serves, p):
        app.detach(plugin.name)


def test_admin_still_needs_the_page_for_changes_but_can_request_reads_from_a_plugin():
    assert ContinuePlugin.PAGE_ONLY_HOOKS == CHANGES and set(ASKS) == set(CHANGES)  # its own alone, each named here
    assert set(internal.page_only(MACHINE)) == {*BASES, *CHANGES}  # what the platform reads: the base's with them
    assert internal.plugin_only(MACHINE) == ()
    assert [p for p in internal.problems(MACHINE) if "_ONLY_HOOKS" in p] == []  # each a hook of its own
    assert set(MACHINE.HOOKS) >= {*CHANGES, *READS}
    for hook in CHANGES:
        assert asking.refusal(MACHINE, hook, asking.PAGE) == ""
        assert asking.refusal(MACHINE, hook, "neighbour") == (f"continue's {hook} is asked only from its page, never "
                                                              "by another plugin: neighbour asked it.")
        assert asking.refusal(MACHINE, hook, None).endswith("This ask names no asker: neither the page nor a plugin.")
    for hook in READS:
        assert {asking.refusal(MACHINE, hook, who) for who in (asking.PAGE, "neighbour", None)} == {""}


def test_another_plugin_or_no_one_asking_a_change_runs_and_writes_nothing_and_its_page_does(attached):
    app, neighbour, p, config = attached
    askers = (lambda hook: neighbour.wants(hook, *ASKS[hook]), lambda hook: app.on_its_own(hook, *ASKS[hook]))

    def refused(hook):
        for ask in askers:
            with pytest.raises(asking.AskRefused, match=f"continue's {hook} is asked only from its page") as said:
                ask(hook)
            assert said.value.status == 403 and said.value.hook == hook

    for hook in CHANGES:  # each as a program would send it
        refused(hook)
    assert p.out.opener.asked == [] and p.out.streamer.ran == []  # nothing downloaded, VS Code's command not run
    assert not config.exists()  # and no file written
    # its page's asks are done, as before
    assert app.from_page("extension_install", *ASKS["extension_install"])["ok"]
    assert [ran["argv"][1] for ran in p.out.streamer.ran] == ["--install-extension"]
    refused("extension_remove")  # installed now, so a removal would be done: refused all the same, nothing run
    assert len(p.out.streamer.ran) == 1
    assert app.from_page("extension_remove", *ASKS["extension_remove"])["ok"]
    assert p.out.streamer.ran[-1]["argv"][1:] == ["--uninstall-extension", "Continue.continue"]
    assert app.from_page("editor_config", *ASKS["editor_config"])["ok"] and config.exists()
    # the harness's reads, asked by another plugin as before
    assert isinstance(neighbour.wants("status"), dict) and neighbour.wants("refresh")["ok"]
