"""The editor: VS Code's command and Continue's extension found by their files; the extension installed as a job (its
package for this platform downloaded from Open VSX through its redirect, checked against the pinned sha256, VS Code's
command word for word) and removed (asked twice); each refusal in its words (no code, Windows' code under WSL, VS Code's
remote server, 2.0.0 there already, no package pinned, a path cmd.exe would read, the licence not accepted); a cancel;
Liminal's configuration for the editor written with its mark, never with a key and never over a file of another's,
and removed. Nothing is run, installed or downloaded for real."""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import pytest

from conftest import HTTPS, chosen, make
from liminal_libs import mounts
from liminal_libs.machines import ai
from plugin_platform_continue import constants, editor

DATA = Path(__file__).resolve().parent / "data"
CODE_WINDOWS = "C:\\Users\\you\\AppData\\Local\\Programs\\Microsoft VS Code\\bin\\code.cmd"
CODE_LINUX = "/usr/bin/code"


def extension(folder: Path, version="2.0.0", target="win32-x64", publisher="Continue") -> Path:
    """An extension's folder as VS Code leaves it."""
    found = folder / f"continue.continue-{version}-{target}"
    found.mkdir(parents=True, exist_ok=True)
    (found / "package.json").write_text(json.dumps({"publisher": publisher, "name": "continue",
                                                    "version": version}), encoding="utf-8")
    return found


def extensions_of(user: Path) -> Path:
    return user / ".vscode" / "extensions"


def vsix_pinned(monkeypatch, target: str, data: bytes) -> None:
    """The extension's package for this run pinned at `data`'s size and sum (the real figures cannot be met)."""
    import plugin_platform_continue as plugin

    vsix = dict(constants.VSIX)
    vsix[target] = (len(data), hashlib.sha256(data).hexdigest())
    monkeypatch.setattr(plugin, "VSIX", vsix)


def refusal(call) -> ai.Refusal:
    with pytest.raises(ai.Refusal) as caught:
        call()
    return caught.value


def code_does(user: Path, target: str):
    """What VS Code's command does to the disk: the extension's folder made, or marked obsolete."""
    def does(argv, cwd):
        folder = extensions_of(user)
        if argv[1] == "--install-extension":
            extension(folder, target=target)
        elif argv[1] == "--uninstall-extension":
            (folder / ".obsolete").write_text(json.dumps({f"continue.continue-2.0.0-{target}": True}),
                                              encoding="utf-8")
    return does


# -- found by its files ------------------------------------------------------------------------------------------------
def test_the_extension_is_found_by_its_folder_the_newest_not_obsolete(user):
    folder = extensions_of(user)
    assert editor.find_extension(folder) == ("", "")
    extension(folder, "1.2.22")
    newest = extension(folder, "2.0.0")
    extension(folder, "2.0.1", publisher="SomeoneElse")  # not Continue's
    assert editor.find_extension(folder) == ("2.0.0", str(newest))
    (folder / ".obsolete").write_text(json.dumps({"continue.continue-2.0.0-win32-x64": True}), encoding="utf-8")
    assert editor.find_extension(folder)[0] == "1.2.22"


def test_vs_codes_own_variable_moves_its_extensions_folder(user, tmp_path):
    elsewhere = tmp_path / "portable-extensions"
    assert editor.extensions_folder({"VSCODE_EXTENSIONS": str(elsewhere)}, user) == elsewhere
    assert editor.extensions_folder({}, user) == user / ".vscode" / "extensions"


def test_a_code_that_is_not_this_systems_own_is_not_used(monkeypatch):
    assert editor.code_problem("", "windows", lambda p: False) == "VS Code's command (code) is not on PATH here"
    windows_code = "/mnt/c/Users/you/AppData/Local/Programs/Microsoft VS Code/bin/code"
    assert editor.code_problem(windows_code, "linux", lambda p: p.startswith("/mnt/c/")) == (
        f"the code found here is Windows' ({windows_code}): its extensions are installed from the Windows platform")
    remote = "/home/you/.vscode-server/bin/abc/bin/remote-cli/code"
    assert "VS Code's remote server for a window of Windows'" in editor.code_problem(remote, "linux", lambda p: False)
    assert editor.code_problem(CODE_LINUX, "linux", lambda p: False) == ""


@pytest.mark.parametrize("system,machine,musl,target", [
    ("windows", "x64", False, "win32-x64"), ("windows", "arm64", False, "win32-arm64"),
    ("linux", "x64", False, "linux-x64"), ("linux", "arm64", False, "linux-arm64"),
    ("linux", "armhf", False, "linux-armhf"), ("linux", "x64", True, "alpine-x64"), ("linux", "arm64", True, ""),
    ("windows", "x86", False, "")])
def test_the_package_for_each_vs_code_platform(system, machine, musl, target):
    assert editor.target_of(system, machine, musl) == target


def test_the_packages_pins_are_the_registries_figures():
    assert constants.VSIX["win32-x64"] == (74469463, "d681aca70f24e1a3b9adea8d9bbe4d24d954ae74f71c7b648ed589e53dc8354b")
    assert constants.VSIX["linux-x64"] == (79836678, "e06893353f943dd4ed87d5438474d77ea850e6033abdf2c0694e42cb754c4c22")
    assert constants.vsix_url("win32-x64") == (HTTPS + "open-vsx.org/api/Continue/continue/win32-x64/2.0.0/file/"
                                               "Continue.continue-2.0.0@win32-x64.vsix")
    assert constants.VSIX_HOSTS == ("openvsx.eclipsecontent.org",)


# -- the extension installed and removed -------------------------------------------------------------------------------
@pytest.mark.parametrize("system,target,code", [("windows", "win32-x64", CODE_WINDOWS),
                                                ("linux", "linux-x64", CODE_LINUX)])
def test_the_extension_is_installed_from_its_checked_package(tmp_path, user, monkeypatch, system, target, code):
    p = make(tmp_path, user, system, found={"code": code})
    data = b"PK a stand-in package " * 100
    vsix_pinned(monkeypatch, target, data)
    url = constants.vsix_url(target)
    stored = (HTTPS + f"openvsx.eclipsecontent.org/Continue/continue/{target}/2.0.0/"
              f"Continue.continue-2.0.0@{target}.vsix")  # where Open VSX sends it on to (302)
    p.out.opener.moves[url] = stored
    p.out.opener.files[stored] = data
    p.out.streamer.does = code_does(user, target)
    refused = refusal(lambda: p.extension_install())
    assert refused.accept == "accept_licence" and p.out.opener.asked == []  # nothing before the licence
    answer = p.extension_install(accept_licence=True)
    assert answer["ok"], answer
    assert answer["said"].startswith("Continue for VS Code 2.0.0 installed in VS Code (")
    assert p.out.opener.asked == [url, stored]
    vsix = p.home / "downloads" / f"continue-2.0.0-{target}.vsix"
    ran, = p.out.streamer.ran
    assert ran["argv"] == [code, "--install-extension", str(vsix), "--force"] and ran["timeout"] == 600.0
    assert not vsix.exists()  # removed once installed
    assert "MASSIVE_API_KEY" not in ran["env"] and "LIMINAL_AI_LLAMACPP_GPU_KEY" not in ran["env"]
    assert p.status()["editor"].startswith(f"VS Code {code}; Continue for VS Code 2.0.0")
    refused = refusal(lambda: p.extension_install(accept_licence=True))
    assert str(refused).startswith("Continue for VS Code 2.0.0 is installed already")


def test_the_install_says_vs_code_then_asks_its_gallery_by_itself(tmp_path, user):
    """The review's case: after an install from a file VS Code asks its gallery for the extension's details
    (InstallExtensionInProfileTask.doRun calls updateMetadata, which asks galleryService.getExtensions, errors
    ignored: microsoft/vscode, read 2026-11-18); the words named Open VSX alone."""
    p = make(tmp_path, user, "windows", found={"code": CODE_WINDOWS})
    form = next(f for f in p.status()["forms"] if f["id"] == "continue-extension")
    assert ("VS Code itself then asks its gallery (the Visual Studio Marketplace, for Microsoft's VS Code) for the "
            "extension's details, as it does after any install from a file.") in form["confirm"]["words"]
    from plugin_platform_continue.apis import VSCODE

    install = next(a for a in VSCODE.areas if a.name == "Install")
    assert "VS Code then asks its gallery for the extension's details by itself" in install.covered


def test_a_package_that_is_not_the_one_pinned_is_never_installed(tmp_path, user, monkeypatch):
    p = make(tmp_path, user, "windows", found={"code": CODE_WINDOWS})
    vsix_pinned(monkeypatch, "win32-x64", b"the pinned one" * 10)
    p.out.opener.files[constants.vsix_url("win32-x64")] = b"another one!!!" * 10
    answer = p.extension_install(accept_licence=True)
    assert not answer["ok"] and "was not installed" in answer["said"]
    assert p.out.streamer.ran == [] and not list((p.home / "downloads").glob("continue-*"))


def test_a_cancel_or_a_detach_ends_the_install_as_cancelled(tmp_path, user, monkeypatch):
    p = make(tmp_path, user, "windows", found={"code": CODE_WINDOWS})
    data = b"PK a stand-in package " * 400
    vsix_pinned(monkeypatch, "win32-x64", data)
    opener = p.out.opener
    opener.files[constants.vsix_url("win32-x64")], opener.chunk, opener.stop_after = data, 256, 2
    opener.stop = p.detach  # the plugin turned off while it downloads
    answer = p.extension_install(accept_licence=True)
    assert answer["said"] == ("cancelled: Continue for VS Code 2.0.0 was not installed (what was downloaded is kept "
                              "for the next try)") and not answer["ok"]
    assert p.out.streamer.ran == [] and p.running() == []


def test_vs_codes_command_failing_is_said(tmp_path, user, monkeypatch):
    p = make(tmp_path, user, "windows", found={"code": CODE_WINDOWS})
    data = b"PK" * 50
    vsix_pinned(monkeypatch, "win32-x64", data)
    p.out.opener.files[constants.vsix_url("win32-x64")] = data
    p.out.streamer.code = 1
    answer = p.extension_install(accept_licence=True)
    assert answer["said"].startswith("VS Code's command ended with exit code 1") and not answer["ok"]


def test_the_extensions_refusals(tmp_path, user, monkeypatch):
    none = make(tmp_path, user, "windows")
    assert str(refusal(lambda: none.extension_install(True))) == "VS Code's command (code) is not on PATH here"
    wsl = make(tmp_path, user, "linux", found={"code": "/mnt/c/VS Code/bin/code"})
    monkeypatch.setattr(mounts, "foreign", lambda path, *a, **k: str(path).startswith("/mnt/c/"))
    assert "is Windows' (/mnt/c/VS Code/bin/code)" in str(refusal(lambda: wsl.extension_install(True)))
    monkeypatch.setattr(mounts, "foreign", lambda path, *a, **k: False)
    mac = make(tmp_path, user, "linux", machine="riscv64", found={"code": CODE_LINUX})
    assert str(refusal(lambda: mac.extension_install(True))) == ("no build of Continue for VS Code 2.0.0 is pinned "
                                                                 "for Linux on riscv64")
    assert none.out.opener.asked == wsl.out.opener.asked == mac.out.opener.asked == []


def test_a_path_cmd_would_read_as_its_own_is_never_handed_to_vs_codes_batch_file(tmp_path, user):
    p = make(tmp_path / "a&b", user, "windows", found={"code": CODE_WINDOWS})
    refused = refusal(lambda: p.extension_install(True))
    assert "holds '&', which cmd.exe reads as its own" in str(refused) and p.out.opener.asked == []
    assert editor.cmd_unsafe("C:\\plain\\path\\x.vsix") == "" and editor.cmd_unsafe("C:\\100%\\x.vsix") == "%"


def test_the_extension_is_removed_by_vs_codes_command_asked_twice(tmp_path, user):
    p = make(tmp_path, user, "windows", found={"code": CODE_WINDOWS})
    assert str(refusal(lambda: p.extension_remove(True))) == ("Continue is not installed in VS Code here: there is "
                                                              "nothing to remove")
    extension(extensions_of(user))
    p.refresh()
    refused = refusal(lambda: p.extension_remove())
    assert refused.accept == "accept_removal" and p.out.streamer.ran == []
    p.out.streamer.does = code_does(user, "win32-x64")
    answer = p.extension_remove(accept_removal=True)
    assert answer == {"said": "Continue removed from VS Code; your ~/.continue stays", "ok": True, "lines": []}
    assert p.out.streamer.ran[0]["argv"] == [CODE_WINDOWS, "--uninstall-extension", "Continue.continue"]


# -- Liminal's configuration for the editor ----------------------------------------------------------------------------
def test_the_editors_configuration_is_written_with_its_mark_and_removed(windows, user):
    chosen(windows, "ollama/default", "qwen3:8b")
    answer = windows.editor_config("write")
    config = user / ".continue" / "configs" / "liminal.yaml"
    assert answer["ok"] and answer["said"].startswith(f"{config} written")
    assert config.read_text(encoding="utf-8") == (DATA / "editor-ollama.yaml").read_text(encoding="utf-8")
    state = windows.status()
    assert table(state, "Editor extension")["rows"][2][1] == f"{config}: Liminal: Ollama / default qwen3:8b"
    assert [p.name for p in (user / ".continue").rglob("*")] == ["configs", "liminal.yaml"]  # nothing else touched
    answer = windows.editor_config("remove")
    assert answer["ok"] and not config.exists() and (user / ".continue" / "configs").is_dir()
    assert str(refusal(lambda: windows.editor_config("remove"))) == f"{config} is not there: there is nothing to remove"


def test_the_editors_configuration_is_never_written_with_a_key_or_over_anothers(windows, user):
    chosen(windows, "llamacpp/gpu", "Qwen3-8B-Q4_K_M")
    assert str(refusal(lambda: windows.editor_config("write"))) == (
        "llama.cpp / gpu has a key: the editor reads none from the environment, and this plugin writes none into a "
        "file: use cn, or an instance without a key")
    config = user / ".continue" / "configs" / "liminal.yaml"
    config.parent.mkdir(parents=True)
    config.write_text("name: My own\nversion: 1.0.0\n", encoding="utf-8")
    chosen(windows, "ollama/default", "qwen3:8b")
    assert str(refusal(lambda: windows.editor_config("write"))) == f"{config} is not Liminal's: it is left as it is"
    assert str(refusal(lambda: windows.editor_config("remove"))) == f"{config} is not Liminal's: it is left as it is"
    assert config.read_text(encoding="utf-8") == "name: My own\nversion: 1.0.0\n"
    assert str(refusal(lambda: windows.editor_config("delete"))) == "what is write or remove, not 'delete'"


def test_the_editors_configuration_on_another_systems_drive_is_not_written(windows, user, monkeypatch):
    chosen(windows, "ollama/default", "qwen3:8b")
    monkeypatch.setattr(mounts, "foreign", lambda path, *a, **k: str(path) == str(user / ".continue"))
    assert "is on another system's drive" in str(refusal(lambda: windows.editor_config("write")))
    assert not (user / ".continue").exists()


def test_the_editor_table_and_its_buttons(windows, user):
    state = windows.status()
    editor_table = table(state, "Editor extension")
    assert [r[0] for r in editor_table["rows"]] == ["VS Code", "Continue for VS Code", "Liminal's configuration"]
    buttons = {a["form"]: a for a in editor_table["actions"]}
    assert buttons["continue-extension"]["note"] == "VS Code's command (code) is not on PATH here"
    assert buttons["continue-editor-write"]["note"] == "choose a model server first: Use…"
    assert buttons["continue-editor-remove"]["values"] == {"what": "remove"}
    forms = {f["id"]: f for f in state["forms"]}
    assert forms["continue-extension"]["job"] is True and forms["continue-extension-remove"]["confirm"]["danger"]
    assert "checked against the sha256 pinned in this plugin" in forms["continue-extension"]["confirm"]["words"]
    assert "about 71.0 MB" in forms["continue-extension"]["confirm"]["words"]  # win32-x64's package


def table(status: dict, title: str) -> dict:
    return next(t for t in status["tables"] if t["title"] == title)


def test_nothing_of_the_users_vs_code_is_run_to_look(tmp_path, user):
    p = make(tmp_path, user, "linux", found={"code": CODE_LINUX})
    extension(extensions_of(user), target="linux-x64")
    p.status()
    p.refresh()
    p.status()
    assert p.out.streamer.ran == [] and p.out.popen.made == [] and p.out.runner.asked == []
    assert shutil.which("code") is None  # the guard's: PATH is the stand-in's alone
