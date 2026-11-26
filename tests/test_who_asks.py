"""Who may ask the plugin's own changes (0.1.1; the sweep after the review's finding PLT-H1, 2026-11-25). The platform
hands an ask from any program on this PC to a plugin's hook, so the plugin says its own three are asked only from its
page (PAGE_ONLY_HOOKS, as liminal-libs 1.66.0's apps/asking.py and liminal-platform 0.34.0 read them): Continue's
extension installed in VS Code or removed from it, and Liminal's configuration for the editor written or deleted.
Another plugin's ask of one is refused, and so is an ask that names no one: nothing is downloaded, VS Code's command
is not run and no file is written. The page's ask does each as before. The harness's reads are answered to anyone. It
names its own three alone: the harness's base says its own (liminal-libs 1.99.0), and the names add up along the
class line.

Asked through the library's own App (its ask names who asks as the platform's does), over this suite's stand-ins
(conftest.py): nothing is run, installed or downloaded for real, and its guard fails a test that reaches out."""
from __future__ import annotations

import json

import pytest

pytest.importorskip("liminal_libs.apps.asking", reason="no hook is asked only from its page before liminal-libs 1.66.0")

from liminal_libs import internal  # noqa: E402 - after the skip, as each of these
from liminal_libs.apps import App, asking  # noqa: E402
from liminal_libs.machines.harness import Harness  # noqa: E402
from liminal_libs.machines.plugin import MachinePlugin  # noqa: E402

from plugin_platform_continue import MACHINE, ContinuePlugin, constants  # noqa: E402
from conftest import HTTPS, Pairs, make, serving  # noqa: E402
from test_editor import CODE_WINDOWS, code_does, vsix_pinned  # noqa: E402

TARGET = "win32-x64"  # the extension's package for the stand-in VS Code
CHANGES = ("extension_install", "extension_remove", "editor_config")  # what it adds to the harness's changes
READS = ("present", "status", "refresh", "command", "ask_models")  # the harness's reads: it adds none
BASES = tuple(getattr(Harness, "PAGE_ONLY_HOOKS", ()))  # the base's own (liminal-libs 1.99.0's; none before)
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
    stored = (HTTPS + f"openvsx.eclipsecontent.org/Continue/continue/{TARGET}/2.0.0/"
              f"Continue.continue-2.0.0@{TARGET}.vsix")  # where Open VSX sends it on to (302)
    p.out.opener.moves[constants.vsix_url(TARGET)] = stored
    p.out.opener.files[stored] = data
    p.out.streamer.does = code_does(user, TARGET)
    yield app, neighbour, p, user / ".continue" / "configs" / "liminal.yaml"
    for plugin in (neighbour, serves, p):
        app.detach(plugin.name)


def test_its_own_changes_are_said_to_be_asked_only_from_its_page_and_the_harnesss_reads_by_anyone():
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
