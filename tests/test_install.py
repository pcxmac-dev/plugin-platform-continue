"""Install, update and uninstall of the CLI: the pins (each archive's name, size and sha256 as its maker publishes
them), the target per system, processor and C library, and the licences said first for each platform; a whole install
over stand-ins (Node.js's archive served and checked, unpacked in the layout of Node's own, npm's command and
environment word for word, none of your npm or Node.js settings in it, the CLI looked at before it is put in use); a
wrong sum, a cancel, a failed npm, another sha512 or none recorded, an older folder that cannot be removed; what
uninstall leaves; a cn of yours never run. Nothing is downloaded, installed or started for real."""
from __future__ import annotations

import json

import pytest

from conftest import ENV, HTTPS, Opener, chosen, cli_files, installed, make, node_archive, npm_does, pinned
from liminal_libs.machines import ai, download
from plugin_platform_continue import constants, page

pytestmark = pytest.mark.usefixtures("admin_page")

# the figures as their makers publish them (figures/continue.md: Node.js's SHASUMS256.txt and a HEAD of each archive)
FIGURES = {
    ("windows", "x64"): ("node-v20.20.2-win-x64.zip", 30283903,
                         "dc3700fdd57a63eedb8fd7e3c7baaa32e6a740a1b904167ff4204bc68ed8bf77"),
    ("windows", "arm64"): ("node-v20.20.2-win-arm64.zip", 26863758,
                           "d5c5b1d56f7f9469830eb1f57efeec0a6a9078c0a9e88cd5b4b4b48f46c22069"),
    ("linux", "x64"): ("node-v20.20.2-linux-x64.tar.xz", 26169540,
                       "df770b2a6f130ed8627c9782c988fda9669fa23898329a61a871e32f965e007d"),
    ("linux", "arm64"): ("node-v20.20.2-linux-arm64.tar.xz", 25271160,
                         "73093db209e4e9e09dd7d15a47aeaab1b74833830df03efa5f942a1122c5fa71"),
}


class Output:
    """A job's panel as the platform hands one (liminal-libs 1.62.0's Output): its lines, and a cancel."""

    def __init__(self):
        self.lines: list[str] = []
        self._cancelled = False

    def __call__(self, line: str) -> None:
        self.lines.append(str(line))

    def cancel(self) -> None:
        self._cancelled = True

    @property
    def cancelled(self) -> bool:
        return self._cancelled

    def wait_cancelled(self, timeout: float) -> bool:
        return self._cancelled


def test_the_pins_are_the_makers_figures():
    assert constants.NODE_ARCHIVES == FIGURES
    assert constants.NODE_DIST == "https://nodejs.org/dist/v20.20.2/" and constants.NODE_VERSION == "20.20.2"
    assert (constants.CLI, constants.CLI_VERSION, constants.CLI_TARBALL_SIZE) == ("@continuedev/cli", "1.5.47",
                                                                                 17945195)
    assert constants.CLI_INTEGRITY == ("sha512-gtpewV3RoIOD9dyTtKIBi1SY0VOHRu3Ehe7C/mmnswm+j34MPyrcQhQaWj/m+jdfGO4fN"
                                       "IKdrgGIlLso1ULDFw==")
    assert constants.CLI_COMMIT == "d3f60ba9dd3fb5bfd3c91d6fbb41ce1aa768db45"


@pytest.mark.parametrize("system,machine", list(FIGURES))
def test_each_system_gets_its_archive_and_its_package(tmp_path, user, system, machine):
    p = make(tmp_path, user, system, machine=machine)
    name, size, _ = FIGURES[(system, machine)]
    assert p.runs_here() == ""
    pkg = p.package()
    assert (pkg.title, pkg.version, pkg.pin, pkg.hosts) == ("Continue CLI", "1.5.47", "1.5.47",
                                                           ("nodejs.org", "registry.npmjs.org"))
    assert pkg.size == size + 17945195 and name in pkg.parts and pkg.licence == page.licence(system, machine)
    assert "Continue is end of life" in pkg.licence and "sha512" in pkg.checked


@pytest.mark.parametrize("system,machine,sharp", [
    ("windows", "x64", "@img/sharp-win32-x64): Apache-2.0 and LGPL-3.0-or-later, the libvips inside it"),
    ("linux", "x64", "Apache-2.0 (@img/sharp-linux-x64) and LGPL-3.0-or-later (its libvips, "
                     "@img/sharp-libvips-linux-x64)"),
    ("linux", "arm64", "Apache-2.0 (@img/sharp-linux-arm64) and LGPL-3.0-or-later (its libvips, "
                       "@img/sharp-libvips-linux-arm64)"),
    ("windows", "arm64", ""),  # npm brings no sharp package there
])
def test_the_licence_asked_first_names_what_npm_brings_for_this_platform(tmp_path, user, system, machine, sharp):
    """As the npm registry names them for the versions the CLI's four ranges gave on 2026-11-16 (figures/work-continue/
    npm-deps): eight packages under MIT, fzf under BSD-3-Clause, argparse under Python-2.0, and sharp's for x64 and
    Linux arm64, libvips among them under LGPL-3.0-or-later."""
    p = make(tmp_path, user, system, machine=machine)
    said = p.package().licence
    assert said.startswith("Apache-2.0 (Continue Dev, Inc.); Node.js: MIT and the licences of what it bundles; ")
    assert ("what npm brings with the CLI, as the npm registry named them on 2026-11-16 (npm resolves them on the "
            "day): MIT (eight packages), BSD-3-Clause (fzf), Python-2.0 (argparse)") in said
    assert said.endswith("Continue is end of life: this is its final build, and no fix will come.")
    assert (sharp in said) if sharp else ("sharp" not in said and "LGPL" not in said)
    form = next(f for f in p.status()["forms"] if f["id"] == "ai-install")
    assert said in form["confirm"]["words"] and form["fields"][0]["words"].startswith(said)


@pytest.mark.parametrize("raw,word", [("AMD64", "x64"), ("x86_64", "x64"), ("ARM64", "arm64"), ("aarch64", "arm64"),
                                      ("armv7l", "armhf"), ("i686", "i686"), ("", "unknown")])
def test_the_processor_is_named_as_the_pins_name_it(raw, word):
    import plugin_platform_continue as plugin

    assert plugin.machine_word(raw) == word


def test_a_musl_linux_and_a_processor_without_a_pin_install_nothing(tmp_path, user):
    p = make(tmp_path, user, "linux", musl=True)
    assert p.runs_here() == "Node.js publishes no build for musl systems: Continue's CLI is not installed here"
    assert p.package() is None
    with pytest.raises(ai.Refusal) as caught:
        p.install(accept_licence=True)
    assert str(caught.value) == p.runs_here()
    q = make(tmp_path, user, "windows", machine="x86")
    assert q.runs_here() == ("no build of Node.js 20.20.2 is pinned for Windows on x86: Continue's CLI is not "
                             "installed here")
    assert q.status()["installed"] == f"not installed: {q.runs_here()}"


def test_the_licence_is_accepted_in_a_second_confirmation_with_the_end_of_life_said_first(windows):
    with pytest.raises(ai.Refusal) as caught:
        windows.install()
    assert caught.value.accept == "accept_licence"
    words = next(f for f in windows.status()["forms"] if f["id"] == "ai-install")["confirm"]["words"]
    assert "Continue is end of life" in words and "nodejs.org and registry.npmjs.org" in words
    assert "checked against the sha256 pinned in this plugin" in words and "requires a Liminal desktop admin" in words
    assert windows.out.opener.asked == [] and windows.out.streamer.ran == []


@pytest.mark.parametrize("system", ["windows", "linux"])
def test_a_whole_install(tmp_path, user, monkeypatch, system):
    p = make(tmp_path, user, system)
    top = constants.NODE_ARCHIVES[(system, "x64")][0].replace(".zip", "").replace(".tar.xz", "")
    data = node_archive(system, top)
    name, url = pinned(monkeypatch, system, "x64", data)
    p.out.opener.files[url] = data
    p.out.streamer.does = npm_does()
    answer = p.install(accept_licence=True)
    assert answer["ok"], answer
    folder = p.home / "app" / "1.5.47"
    assert answer["said"] == f"Continue CLI 1.5.47 installed in {folder}"
    assert (p.home / "app" / "CURRENT").read_text(encoding="utf-8").strip() == "1.5.47"
    have = p.installed()
    assert (have.version, have.path, have.how) == ("1.5.47", str(folder), "plugin")
    assert p.out.opener.asked == [url]
    ran, = p.out.streamer.ran
    node = folder / ("node/node.exe" if system == "windows" else "node/bin/node")
    npm = folder / ("node/node_modules/npm/bin/npm-cli.js" if system == "windows"
                    else "node/lib/node_modules/npm/bin/npm-cli.js")
    prefix = folder / "cli"
    assert ran["argv"] == [str(node), str(npm), "install", "--prefix", str(prefix), "--no-audit", "--no-fund",
                           "--no-update-notifier", "--ignore-scripts", "@continuedev/cli@1.5.47"]
    assert ran["cwd"] == str(prefix) and ran["timeout"] == 900.0
    npmrc = p.home / "config" / "npmrc"
    env = ran["env"]
    assert env["npm_config_cache"] == str(p.home / "downloads" / "npm-cache")
    assert env["npm_config_userconfig"] == env["npm_config_globalconfig"] == str(npmrc)
    assert env["npm_config_registry"] == "https://registry.npmjs.org/"  # over the user's own mirror
    assert npmrc.read_text(encoding="utf-8") == ""
    assert not any(n in env for n in ("MASSIVE_API_KEY", "LIMINAL_AI_LLAMACPP_GPU_KEY", "LIMINAL_PLATFORM_DIR"))
    assert not (p.home / "downloads" / name).exists() and not (p.home / "downloads" / "npm-cache").exists()
    assert any("is the one pinned in this plugin" in line for line in answer["lines"])
    assert p.out.popen.made == []  # nothing started: cn is never run to look
    assert p.status()["summary"] == "Continue 1.5.47"


def test_a_wrong_sum_removes_the_part_and_installs_nothing(windows, monkeypatch):
    data = node_archive("windows", "node-v20.20.2-win-x64")
    _, url = pinned(monkeypatch, "windows", "x64", data)
    windows.out.opener.files[url] = bytes(reversed(data))  # the same size, another file
    answer = windows.install(accept_licence=True)
    assert not answer["ok"] and "was not installed" in answer["said"]
    assert windows.installed() is None and not (windows.home / "app" / "CURRENT").exists()
    assert not (windows.home / "app" / "1.5.47").exists()
    assert not list((windows.home / "downloads").glob("*.part")) and windows.out.streamer.ran == []


def test_a_cancel_keeps_the_part_and_says_so(windows, monkeypatch):
    data = node_archive("windows", "node-v20.20.2-win-x64") * 3
    _, url = pinned(monkeypatch, "windows", "x64", data)
    opener: Opener = windows.out.opener
    opener.files[url], opener.chunk, opener.stop_after = data, 64, 1
    job = Output()
    opener.stop = job.cancel
    answer = windows.install(accept_licence=True, log=job)
    assert answer["said"] == ai.CANCELLED and not answer["ok"]
    assert list((windows.home / "downloads").glob("*.part")) and windows.installed() is None
    assert not (windows.home / "app" / "1.5.47").exists() and windows.out.streamer.ran == []


@pytest.mark.parametrize("what,words", [
    ({"code": 1}, "npm ended with exit code 1"),
    ({"integrity": "sha512-" + "A" * 86 + "=="}, "with another sha512 than the one pinned in this plugin"),
    ({"version": "1.5.46"}, "npm installed @continuedev/cli 1.5.46, not 1.5.47"),
])
def test_nothing_is_put_in_use_when_npm_or_the_cli_is_not_what_is_pinned(windows, monkeypatch, what, words):
    data = node_archive("windows", "node-v20.20.2-win-x64")
    _, url = pinned(monkeypatch, "windows", "x64", data)
    windows.out.opener.files[url] = data
    windows.out.streamer.does = npm_does(**{k: v for k, v in what.items() if k != "code"})
    windows.out.streamer.code = what.get("code", 0)
    answer = windows.install(accept_licence=True)
    assert not answer["ok"] and words in answer["said"], answer
    assert windows.installed() is None and not (windows.home / "app" / "CURRENT").exists()
    assert not (windows.home / "app" / "1.5.47").exists()  # the half-built folder removed


@pytest.mark.parametrize("lock", [False, "no integrity"])
def test_a_lock_that_records_no_sum_puts_nothing_in_use(windows, monkeypatch, lock):
    """The review's case: npm wrote no lock (as in global mode), or one without the CLI's integrity. Its sha512 is then
    not compared with the pin, and the install's words say it always is: nothing is put in use."""
    data = node_archive("windows", "node-v20.20.2-win-x64")
    _, url = pinned(monkeypatch, "windows", "x64", data)
    windows.out.opener.files[url] = data
    if lock is False:
        windows.out.streamer.does = npm_does(lock=False)
    else:
        windows.out.streamer.does = npm_does(integrity="")  # a row with no sum of any kind
    answer = windows.install(accept_licence=True)
    assert not answer["ok"], answer
    assert ("npm's lock file records no sha512 of @continuedev/cli 1.5.47, so it cannot be compared with the one "
            "pinned in this plugin: nothing is put in use") in answer["said"]
    assert windows.installed() is None and not (windows.home / "app" / "CURRENT").exists()
    assert not (windows.home / "app" / "1.5.47").exists()  # the half-built folder removed
    assert "nothing is put in use without that comparison" in windows.package().checked


# what npm and the Node.js it runs on would read as a setting of yours, in the cases a user's environment has them
YOURS = {"npm_config_strict_ssl": "false", "NPM_CONFIG_GLOBAL": "true", "npm_config_package_lock": "false",
         "npm_config_@continuedev:registry": HTTPS + "mirror.example.test/", "Npm_Config_Cafile": "ca-of-yours.pem",
         "NODE_TLS_REJECT_UNAUTHORIZED": "0", "NODE_OPTIONS": "--require preload-of-yours.js",
         "NODE_EXTRA_CA_CERTS": "ca-of-yours.pem", "NODE_PATH": "modules-of-yours", "HTTPS_PROXY": "proxy-of-yours",
         "http_proxy": "proxy-of-yours", "No_Proxy": "*", "proxy": "proxy-of-yours", "OPENSSL_CONF": "openssl.cnf"}


@pytest.mark.parametrize("system", ["windows", "linux"])
def test_npm_is_given_none_of_your_npm_or_node_settings(tmp_path, user, monkeypatch, project, system):
    """The review's case: every npm_config_* (in any case), NODE_*, proxy variable and OPENSSL_CONF in the platform's
    environment reached npm (TLS checks off, another registry, global mode, code loaded into npm). Now none does; npm's
    own four are the plugin's. The base also leaves ambient credentials out of a child environment.
    Commands pasted into a separate terminal still use that terminal's settings."""
    p = make(tmp_path, user, system, env={**ENV, **YOURS})
    top = constants.NODE_ARCHIVES[(system, "x64")][0].replace(".zip", "").replace(".tar.xz", "")
    data = node_archive(system, top)
    _, url = pinned(monkeypatch, system, "x64", data)
    p.out.opener.files[url] = data
    p.out.streamer.does = npm_does()
    assert p.install(accept_licence=True)["ok"]
    env = p.out.streamer.ran[0]["env"]
    reached = sorted(name for name in env if name in YOURS or name.upper() in {n.upper() for n in YOURS})
    assert reached == [], reached
    npmrc = str(p.home / "config" / "npmrc")
    assert {n: env[n] for n in env if n.lower().startswith("npm_config_")} == {
        "npm_config_cache": str(p.home / "downloads" / "npm-cache"), "npm_config_userconfig": npmrc,
        "npm_config_globalconfig": npmrc, "npm_config_registry": "https://registry.npmjs.org/"}
    assert "GITHUB_TOKEN" not in env and "PATH" in env
    chosen(p, "ollama/default", "qwen3:8b")
    lines = p.command(str(project))["lines"]
    assert not any("NODE_OPTIONS" in line for line in lines)  # cn's terminal keeps yours, as before


def test_what_npm_is_run_without_is_told_whatever_the_case():
    import plugin_platform_continue as plugin

    dropped = plugin.npm_dropped({"Npm_Config_Foo": "1", "node_options": "x", "HTTPS_PROXY": "y", "https_proxy": "z",
                                  "NO_PROXY": "*", "Openssl_Conf": "c", "PATH": "/bin", "NODEJS_HOME": "kept",
                                  "MY_NODE_OPTIONS": "kept", "GITHUB_TOKEN": "kept"})
    assert dropped == (*constants.NPM_DROP, "Npm_Config_Foo", "node_options", "https_proxy", "Openssl_Conf")


def test_an_archive_without_npm_where_nodes_packaging_puts_it_installs_nothing(windows, monkeypatch):
    import io
    import zipfile

    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("node-v20.20.2-win-x64/node.exe", b"MZ")
    data = out.getvalue()
    _, url = pinned(monkeypatch, "windows", "x64", data)
    windows.out.opener.files[url] = data
    answer = windows.install(accept_licence=True)
    assert not answer["ok"] and "holds no npm-cli.js where Node.js's packaging puts it" in answer["said"]
    assert windows.out.streamer.ran == []


def test_an_update_leaves_an_older_folder_it_cannot_remove_and_says_so(windows, monkeypatch):
    old = windows.home / "app" / "1.5.40"
    installed(windows)
    (windows.home / "app" / "1.5.47").rename(old)
    cli_files(old / "cli", version="1.5.40")
    (windows.home / "app" / "CURRENT").write_text("1.5.40\n", encoding="utf-8")
    assert (windows.installed().path, windows.installed().version) == (str(old), "1.5.40")
    data = node_archive("windows", "node-v20.20.2-win-x64")
    _, url = pinned(monkeypatch, "windows", "x64", data)
    windows.out.opener.files[url] = data
    windows.out.streamer.does = npm_does()
    real = download.remove_tree

    def stuck(folder, inside):
        if str(folder) == str(old):
            raise OSError("a program still runs from it")
        return real(folder, inside)
    monkeypatch.setattr(download, "remove_tree", stuck)
    answer = windows.install(accept_licence=True)
    assert answer["ok"] and windows.installed().version == "1.5.47"
    assert any(str(old) in line and "could not be removed" in line for line in answer["lines"])
    assert old.exists()


def test_uninstall_leaves_config_and_waits_for_its_windows(windows, project):
    installed(windows)
    keep = windows.home / "config" / "continue" / "global" / "sessions" / "one.json"
    keep.parent.mkdir(parents=True)
    keep.write_text("{}", encoding="utf-8")
    windows.login.kept[windows.variable("use")] = json.dumps({"v": 1, "server": "ollama/default",
                                                              "model": "qwen3:8b", "folder": "", "options": {}})
    words = next(f for f in windows.status()["forms"] if f["id"] == "ai-uninstall")["confirm"]["words"]
    assert f"{windows.home / 'config' / 'continue'} (its sessions, logs and development data) stays" in words
    windows.open(str(project))  # a window of its own, open
    with pytest.raises(ai.Refusal) as caught:
        windows.uninstall(accept_removal=True)
    assert str(caught.value).startswith(f"stop the window open in {project} first")
    for child, _ in windows._rt.windows:
        child.code = 0  # closed
    with pytest.raises(ai.Refusal) as caught:
        windows.uninstall()
    assert caught.value.accept == "accept_removal"
    answer = windows.uninstall(accept_removal=True)
    assert answer["ok"] and windows.installed() is None and keep.exists()
    assert not (windows.home / "app").exists()


def test_a_cn_of_yours_on_path_is_said_and_never_run(tmp_path, user):
    mine = "C:\\Users\\you\\AppData\\Roaming\\npm\\cn.cmd"
    p = make(tmp_path, user, "windows", found={"cn": mine})
    status = p.status()
    assert status["yours"] == f"{mine} is on your PATH: left as it is, not used from here"
    rows = {r[0]: r[1] for r in next(t for t in status["tables"] if t["title"] == "Before you use it")["rows"]}
    assert "never run from here" in rows["A cn of yours"]
    assert p.installed() is None  # yours is never taken for the plugin's
    assert p.out.streamer.ran == [] and p.out.popen.made == [] and p.out.runner.asked == []
