"""`python -m plugin_platform_continue`: the same hooks from the command line, over a stand-in platform; what a refusal
prints and the exit codes. Nothing is installed or started."""
from __future__ import annotations

import json

import pytest

from conftest import App, MODEL, chosen, installed, make
from plugin_platform_continue.__main__ import Lent, main

pytestmark = pytest.mark.usefixtures("admin_page")


def test_status_prints_the_page_and_ends_0(tmp_path, user, capsys):
    p = make(tmp_path, user, "linux")
    assert main(["status"], machine=p) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["valid"] and out["problem"].endswith("no fix, security fixes included, will come.")


def test_command_prints_the_lines_to_paste(tmp_path, user, capsys):
    p = make(tmp_path, user, "linux")
    installed(p)
    chosen(p, "llamacpp/gpu", MODEL)
    folder = tmp_path / "work"
    folder.mkdir()
    assert main(["command", str(folder)], machine=p) == 0
    printed = capsys.readouterr().out
    assert printed.startswith("Run it in a terminal of yours") and "--ask Fetch" in printed
    assert "sk-llama" not in printed and p.out.popen.made == []


def test_install_without_force_prints_the_refusal_and_ends_1(tmp_path, user, capsys):
    p = make(tmp_path, user, "windows")
    assert main(["install"], machine=p) == 1
    assert "(--force accepts it)" in capsys.readouterr().err
    assert p.out.opener.asked == []


def test_an_unknown_command_prints_its_usage_and_ends_2(tmp_path, user, capsys):
    p = make(tmp_path, user, "windows")
    assert main(["editor", "delete"], machine=p) == 2
    assert "python -m plugin_platform_continue status" in capsys.readouterr().err


def test_a_plugin_left_unattached_is_lent_the_installed_model_servers(tmp_path, user):
    p = make(tmp_path, user, "windows", attached=False)

    class Server:
        """An inference plugin as the registry would hand it out: what it serves."""

        def interface(self):
            return {"name": "ollama", "hooks": {"serving": "(name='')"}}

        def ask(self, hook, *args):
            return App().serving["ollama"] if hook == "serving" else None

    lent = Lent({"ollama": Server()})
    p.attach(lent, None)
    assert [s["plugin"] for s in p.servers(fresh=True)] == ["ollama"]
    assert lent.plugins() == {"ollama": {"name": "ollama", "hooks": {"serving": "(name='')"}}}
