"""D61 request gates and individual Continue consumers, with the real library and the suite's stand-ins."""
from __future__ import annotations

import subprocess
from pathlib import Path
from unittest.mock import Mock, call

import pytest

from conftest import App, Pairs, chosen, installed, make, node_archive, npm_does, pinned
from liminal_libs import console, deployment, internal
from liminal_libs.apps import Refused, asking
from liminal_libs.apps.authorization import Unauthorized
from liminal_libs.machines.children import ChildError
from liminal_libs.machines.harness import Harness, Use
from plugin_platform_continue import MACHINE, ContinuePlugin, Refusal, constants, editor, files
from plugin_platform_continue.__main__ import main
from test_editor import CODE_WINDOWS, code_does, vsix_pinned

INHERITED = {"install", "uninstall", "use", "open", "setup", "run"}
ADDED = {"status", "refresh", "command", "ask_models", "api_facts", "extension_install", "extension_remove",
         "editor_config"}
PROGRAM = INHERITED | ADDED
NETWORK = {"install", "extension_install", "open", "ask_models"}
SERVER, MODEL = "ollama/default", "qwen3:8b"


def test_each_inherited_and_extra_hook_is_accounted_for():
    assert isinstance(MACHINE, Harness)
    assert internal.problems(MACHINE) == []
    assert set(ContinuePlugin.SPAWNS_USER_PROGRAM_HOOKS) == ADDED
    assert set(ContinuePlugin.FETCHES_URL_HOOKS) == NETWORK - {"install"}
    assert set(MACHINE.HOOKS) == PROGRAM | {"present", "instances", "scan", "settings"}
    for hook in MACHINE.HOOKS:
        expected = {asking.SPAWNS_USER_PROGRAM} if hook in PROGRAM else set()
        if hook in NETWORK:
            expected.add(asking.FETCHES_URL)
        assert internal.hook_flags(MACHINE, hook) == expected, hook
    assert set(MACHINE.JOB_HOOKS) == set(MACHINE.CANCEL_HOOKS) == {"install", "extension_install"}
    assert not MACHINE.MCP_WIRES and not MACHINE.SERVICE_HOOKS


@pytest.mark.parametrize("hook", sorted(PROGRAM))
def test_only_this_desktop_admin_request_can_dispatch(frame, windows, monkeypatch, hook):
    p = windows
    exposed = hook in p.interface()["hooks"]
    reached = Mock(return_value=hook)
    if exposed:
        monkeypatch.setattr(p, hook, reached)

    def denied(who):
        assert frame.present(who, p, hook) is False
        with pytest.raises(Refused) as error, frame.authorize_hook(who, p, hook):
            pytest.fail("dispatch reached")
        assert error.value.status == 403

    def dispatch():
        asking.check(p, hook)
        if exposed:
            assert p.ask(hook) == hook

    with asking.asking(asking.PAGE):
        assert frame.present("member") is True
        denied("member")
        denied("federated")
        with pytest.raises(asking.AskRefused):
            dispatch()
        assert frame.present("admin", p, hook) is True
        with frame.authorize_hook("admin", p, hook):
            dispatch()
            denied("other")
            # A different request on the same thread cannot borrow the outer proof.
            with frame.authorize_hook("other", p, "present"):
                with pytest.raises(asking.AskRefused):
                    dispatch()
                if exposed:
                    with pytest.raises(asking.AskRefused):
                        p.ask(hook)
            job = asking.handed(dispatch)
        with pytest.raises(asking.AskRefused):
            dispatch()
    job()
    frame.sessions.signed_in.remove("admin")
    denied("admin")
    frame.sessions.signed_in.add("admin")
    deployment.front_seen()
    denied("admin")
    with pytest.raises(asking.AskRefused):
        job()
    assert reached.call_count == (2 if exposed else 0)


@pytest.mark.parametrize("hook,args", [
    ("install", (True,)), ("uninstall", (True,)), ("use", (SERVER, MODEL)), ("open", ()), ("command", ()),
    ("refresh", ()), ("ask_models", (SERVER,)), ("extension_install", (True,)), ("extension_remove", (True,)),
    ("editor_config", ("write",)),
])
def test_direct_calls_need_more_than_a_page_marker(windows, hook, args):
    with asking.asking(asking.PAGE), pytest.raises(asking.AskRefused) as error:
        getattr(windows, hook)(*args)
    assert error.value.hook == hook
    assert not windows.app.asked and not windows.out.opener.asked and not windows.out.streamer.ran
    assert not windows.out.popen.made and not windows.home.exists()


def test_no_status_fallback_or_card_probe_without_proof(windows, monkeypatch):
    monkeypatch.setattr(windows, "installed", lambda: pytest.fail("looked for files"))
    assert windows.present()
    assert windows.status()["valid"] is False
    assert windows.api_facts() == {}
    deployment.front_seen()
    assert windows.status()["valid"] is False
    assert windows.api_facts() == {}


@pytest.mark.parametrize("args", [["install", "--force"], ["uninstall", "--force"], ["extension-install", "--force"],
                                  ["extension-remove", "--force"], ["editor", "write"], ["command"], ["status"]])
def test_cli_cannot_authorize_itself(windows, args, capsys):
    assert main(args, machine=windows) == 1
    output = capsys.readouterr()
    if args == ["status"]:
        assert "requires an admin" in output.out
    else:
        assert "verified desktop admin session" in output.err
    assert not windows.out.streamer.ran and not windows.out.opener.asked and not windows.home.exists()


def test_hosted_startup_and_cached_reads_never_consult_login_or_files(windows, frame, monkeypatch):
    p = windows
    with frame.authorize_hook("admin", p, "status"):
        assert p._editor() and p.servers()
        deployment.front_seen()
        monkeypatch.setattr(p.login, "vector", lambda *a: pytest.fail("read shared login"))
        with pytest.raises(Unauthorized):
            p._login()
        with pytest.raises(asking.AskRefused):
            p._editor()
        with pytest.raises(asking.AskRefused):
            p.servers()
        assert not p.api_facts()
        other = ContinuePlugin(p.out)
        other.attach(App(), Pairs())
        assert other.present() and not other.status()["valid"]
        with pytest.raises(Unauthorized):
            other._login()
        other.detach()
        with pytest.raises(Unauthorized):
            other._login()


@pytest.fixture
def checked(monkeypatch, admin_page):
    """Record real checks, so a missing later check cannot hide behind an earlier refusal."""
    calls = Mock(wraps=deployment.check_setting)
    monkeypatch.setattr(deployment, "check_setting", calls)
    return calls


@pytest.mark.parametrize("values", [(), (8192, "yes", "on", "off")])
def test_use_checks_raw_saved_and_restored_choices(windows, checked, values):
    p = windows
    assert p.use(SERVER, MODEL, *values)["ok"]
    saved = p.login.kept[p.variable("use")]
    checked.assert_has_calls([call("Continue server", SERVER), call("Continue model", MODEL),
                              call("Continue options", values), call("Continue saved profile", ""),
                              call("Continue profile to save", saved)], any_order=True)
    checked.reset_mock()
    use = p.use_kept()
    assert use.model == MODEL and use.server == SERVER
    checked.assert_has_calls([call("Continue saved profile", saved), call("Continue saved server", SERVER),
                              call("Continue saved model", MODEL), call("Continue saved options", use.options),
                              call("Continue saved folder", "")])
    checked.reset_mock()
    with pytest.raises(Refusal):
        p.use(None, "", None)
    assert checked.call_args_list == [call("Continue server", None), call("Continue model", ""),
                                      call("Continue options", (None,))]


def test_model_query_and_cached_addresses(windows, checked, monkeypatch):
    for fresh in (True, False):
        checked.reset_mock()
        rows = windows.servers(fresh=fresh)
        for plugin in rows:
            for row in plugin["instances"]:
                checked.assert_any_call("Continue server base", row["base"])
                checked.assert_any_call("Continue OpenAI address", row["openai"])
    ask = Mock(return_value={"models": [MODEL]})
    monkeypatch.setattr(windows.app, "ask", ask)
    assert windows.ask_models(SERVER)["models"] == [MODEL]
    checked.assert_any_call("Continue model query", SERVER)
    ask.assert_called_once_with("ollama", "models_of", ["default"])


@pytest.mark.parametrize("typed", [True, False])
def test_preview_and_window_check_every_launch_input(windows, checked, project, typed):
    p = windows
    folder = installed(p)
    chosen(p, SERVER, MODEL, project)
    arg = str(project) if typed else None
    checked.reset_mock()
    assert p.command(arg)["ok"]
    node = folder.joinpath(*constants.NODE_PROGRAM["windows"])
    cli = folder.joinpath(*constants.CLI_DIR)
    entry = cli / "dist" / "cn.js"
    root = p.out.home.joinpath(*constants.CN_DIR)
    config, = (root / "configs").glob("*.yaml")
    args = (str(entry), "--config", str(config), "--ask", "Fetch")
    checked.assert_has_calls([
        call("Continue requested folder", arg), call("Continue project folder", str(project)),
        call("Continue saved folder", str(project)), call("Continue home setting", p.out.home),
        call("Continue home folder", p.out.home), call("Continue install folder", folder),
        call("Continue Node program", node), call("Continue CLI folder", cli),
        call("Continue manifest entry", "dist/cn.js"), call("Continue CLI entry", entry),
        call("Continue launch folder", str(project)), call("Continue launch profile", Use(SERVER, MODEL, str(project))),
        call("Continue configured model", MODEL), call("Continue context", 40960),
        call("Continue model address", p.app.serving["ollama"]["instances"][0]["base"]),
        call("Continue global folder", root / "global"), call("Continue configurations folder", root / "configs"),
        call("Continue API base", constants.CLOSED_BASE), call("Continue program", str(node)),
        call("Continue arguments", args), call("Continue working folder", str(project)),
    ], any_order=True)
    checked.reset_mock()
    assert p.open(arg)["ok"]
    for expected in (call("Continue program", str(node)), call("Continue arguments", args),
                     call("Continue working folder", str(project))):
        assert checked.call_args_list.count(expected) == 2  # preparing the launch and handing it to the window


def test_path_and_terminal_discovery(linux, checked):
    p = linux
    p.out.env["DISPLAY"] = ":0"
    p.out.which.found.update({"xterm": "/bin/xterm", "cn": "/bin/cn"})
    assert p.yours() == "/bin/cn" and p._terminal()[0] == "/bin/xterm"
    checked.assert_has_calls([call("Continue search path", p.out.env["PATH"]), call("Continue PATH program", "/bin/cn"),
                              call("Continue terminal path", p.out.env["PATH"]),
                              call("Continue terminal program", "/bin/xterm")])


def test_no_default_home_resolution_or_file_probe_while_hosted(windows, monkeypatch):
    p = windows
    p.out.home = None
    monkeypatch.setattr(Path, "home", lambda: pytest.fail("resolved default home"))
    monkeypatch.setattr(Path, "expanduser", lambda path: pytest.fail("expanded a platform path"))
    deployment.front_seen()
    for read in (lambda: p.home, lambda: p._folder(""), lambda: p._ready(None, opening=True),
                 lambda: editor.user_home({}, "windows"), lambda: editor.extensions_folder({}, Path()),
                 lambda: files.base_of({}), lambda: p.launch("", Use(SERVER, MODEL), {})):
        with pytest.raises(PermissionError):
            read()


def test_npm_job_checks_installer_inputs(windows, checked, monkeypatch):
    p = windows
    data = node_archive("windows", "node")
    name, url = pinned(monkeypatch, "windows", "x64", data)
    p.out.opener.files[url] = data
    p.out.streamer.does = npm_does()
    assert p.install(accept_licence=True)["ok"]
    root = p.out.home
    downloads = root / "downloads"
    folder = root / "app" / constants.PIN
    node, npm = (folder.joinpath(*parts["windows"]) for parts in (constants.NODE_PROGRAM, constants.NPM_CLI))
    profile = root / "config" / "npmrc"
    ran, = p.out.streamer.ran
    checked.assert_has_calls([
        call("Continue archive address", url), call("Continue download folder", downloads),
        call("Continue Node folder", folder / "node"), call("Continue installer program", node),
        call("Continue installer program", npm), call("Continue npm profile", profile),
        call("Continue npm prefix", folder / "cli"), call("Continue npm cache", downloads / "npm-cache"),
        call("Continue npm configuration", profile), call("Continue npm registry", constants.REGISTRY),
        call("Continue program", str(node)), call("Continue arguments", tuple(ran["argv"][1:])),
        call("Continue working folder", str(folder / "cli")), call("Continue cleanup path", downloads / name),
    ], any_order=True)


def test_editor_discovery_defaults_and_overrides(tmp_path, checked, monkeypatch):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    for env in ({}, {"VSCODE_EXTENSIONS": str(tmp_path / "portable"), "USERPROFILE": str(tmp_path)}):
        state = editor.look(env, "windows", lambda name: CODE_WINDOWS, lambda path: False)
        checked.assert_has_calls([
            call("Continue user home", env.get("USERPROFILE", "")), call("Continue user folder", tmp_path),
            call("VS Code search path", ""), call("VS Code program", CODE_WINDOWS),
            call("VS Code extensions setting", env.get("VSCODE_EXTENSIONS", "")),
            call("VS Code extensions folder", state.extensions), call("Continue editor folder", tmp_path / ".continue"),
            call("Continue editor profile", state.config),
        ], any_order=True)
        checked.reset_mock()


def test_extension_and_editor_check_the_actual_commands_and_files(tmp_path, user, checked, monkeypatch):
    p = make(tmp_path, user, found={"code": CODE_WINDOWS})
    target, data = "win32-x64", b"stand-in"
    vsix_pinned(monkeypatch, target, data)
    p.out.opener.files[constants.vsix_url(target)] = data
    p.out.streamer.does = code_does(user, target)
    assert p.extension_install(True)["ok"] and p.extension_remove(True)["ok"]
    vsix = p.out.home / "downloads" / constants.vsix_name(target)
    checked.assert_has_calls([call("Continue extension package", vsix),
                              call("Continue archive address", constants.vsix_url(target)),
                              call("Continue download folder", vsix.parent)], any_order=True)
    for ran in p.out.streamer.ran:
        checked.assert_has_calls([call("Continue program", CODE_WINDOWS),
                                  call("Continue arguments", tuple(ran["argv"][1:])),
                                  call("Continue working folder", None)])
    chosen(p, "vllm/box", "Qwen/Qwen3-8B")
    checked.reset_mock()
    assert p.editor_config("write")["ok"] and p.editor_config("remove")["ok"]
    path = user / ".continue" / "configs" / editor.CONFIG_NAME
    checked.assert_any_call("Continue model address", p.app.serving["vllm"]["instances"][0]["openai"])
    checked.assert_any_call("Continue editor write", path)
    checked.assert_any_call("Continue editor removal", path)


def test_switch_during_extension_install_stops_before_code(tmp_path, user, admin_page, monkeypatch):
    p = make(tmp_path, user, found={"code": CODE_WINDOWS})
    monkeypatch.setattr(p, "fetch", lambda source, **kw: deployment.front_seen() or tmp_path / source.name)
    answer = p.extension_install(True)
    assert not answer["ok"] and "hosted" in answer["said"] and not p.out.streamer.ran


@pytest.mark.parametrize("existing", [None, '{"hooks": {"Stop": []}}'])
def test_restored_global_and_hook_profiles(checked, existing):
    files.global_context(existing)
    files.hook_settings(existing, hooks_on=True)
    assert checked.call_args_list == [call("Continue saved global context", existing),
                                      call("Continue saved hook profile", existing)]


@pytest.mark.parametrize("late_front", [False, True])
def test_final_console_command_is_checked_after_composition(windows, project, checked, monkeypatch, late_front):
    # Use the production Outside default. The only stand-in here for starting a program is at Popen itself.
    start = windows.out.popen
    monkeypatch.setattr(subprocess, "Popen", start)
    windows.out.popen = None
    p = ContinuePlugin(windows.out, machine="x64", musl=False)
    p.attach(windows.app, windows.login)
    installed(p)
    chosen(p, SERVER, MODEL)
    if late_front:
        original = console.hold_command

        def compose(*args, **kwargs):
            command = original(*args, **kwargs)
            deployment.front_seen()
            return command

        monkeypatch.setattr(console, "hold_command", compose)
        with pytest.raises(ChildError, match="hosted"):
            p.open(str(project))
        assert not start.made
    else:
        assert p.open(str(project))["ok"]
        made, = start.made
        checked.assert_has_calls([call("Continue program", made["argv"][0]),
                                  call("Continue arguments", tuple(made["argv"][1:])),
                                  call("Continue working folder", made["cwd"])])
