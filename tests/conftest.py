"""What the tests here share.

Nothing real is reached: no process is started, no connection opened, no name resolved (the guard below, as the
library's own tests/conftest.py no_outside has it, for every test: a reach raises Reached, a BaseException no `except
Exception` swallows, and is failed at the test's end in case something caught even that); no program is found on PATH
(shutil.which); no folder is another system's (mounts.foreign); and none of this process's variables that the plugin
drops (the hosted providers', Liminal's, npm's) shows through. Nothing is installed, downloaded or started for real.

The stand-ins the plugin is driven with, all through the library's Outside: the platform (`App`: three inference
plugins' `serving` rows, as in the library's harness tests: a found Ollama without a key, a llama.cpp instance with a
key and one stopped, a remote vLLM over plain http whose model says nothing of its tools), the login (`Pairs`), the
http of a download (`Opener`: the pinned packages' bytes), a streamed
command (`Streamer`: npm and VS Code's command, each doing to the disk what the real one would), a window's process
(`Popen`), PATH (`Which`) and the clock. Archives are made here, small, in the layout of the real ones; a test that
downloads one pins its own sum and size in place of the real figures for that run (`pinned`).
"""
from __future__ import annotations

import copy
import hashlib
import io
import json
import os
import shutil
import socket
import subprocess
import tarfile
import zipfile
from pathlib import Path

import pytest

from liminal_libs import deployment, mounts
from liminal_libs.apps import App as Frame, asking
from liminal_libs.apps.authorization import Login, Unauthorized, pair_name, variable_name
from liminal_libs.logbook.pytest_plugin import no_saved_variables
from liminal_libs.machines.ai import Outside
from liminal_libs.machines.endpoint import Reply
from plugin_platform_continue import MACHINE, ContinuePlugin, constants

try:
    import requests  # noqa: F401 - imported before any guard: urllib3's own check binds a socket when first imported
except ImportError:
    pass

HTTP, HTTPS = "http:" + "//", "https:" + "//"  # an address's start, put together here
KEY = "sk-llama-key-0123456789"  # the key llama.cpp's plugin kept for its instance gpu: in no answer, line or file
KEY_VARIABLE = "LIMINAL_AI_LLAMACPP_GPU_KEY"  # the pair it is kept under, as the `serving` row names it
DECLARED = ("MASSIVE_API_KEY", "GROK_API_KEY")  # what the registry says the installed plugins declare
MODEL = "Qwen3-8B-Q4_K_M"
# this process's variables as the platform's process holds them (on Windows every pair is a user variable): what the
# plugin's launch, the registry and Liminal's own names drop, and what they leave
ENV = {"PATH": "/usr/bin", "MASSIVE_API_KEY": "m-key-1", "OPENAI_API_KEY": "o-key-1", "ANTHROPIC_API_KEY": "a-key-1",
       "CONTINUE_API_BASE": HTTPS + "elsewhere.example.test/", "OTEL_EXPORTER_OTLP_ENDPOINT": HTTPS + "otel.test/",
       "LIMINAL_AI_CONTINUE_USE": "{}", "LIMINAL_PLATFORM_DIR": "/data/platform", KEY_VARIABLE: KEY,
       "npm_config_registry": HTTPS + "mirror.example.test/", "GITHUB_TOKEN": "gh-kept-as-in-your-terminal"}
DROPPED_NAMES = ("ANTHROPIC_API_KEY", "CONTINUE_API_BASE", KEY_VARIABLE, "LIMINAL_AI_CONTINUE_USE",
                 "LIMINAL_PLATFORM_DIR", "MASSIVE_API_KEY", "OPENAI_API_KEY", "OTEL_EXPORTER_OTLP_ENDPOINT")

STOOD_IN = [
    (subprocess, "subprocess", ("Popen", "run", "call", "check_call", "check_output", "getoutput", "getstatusoutput",
                                "_fork_exec")),
    (os, "os", ("system", "startfile", "posix_spawn", "posix_spawnp", "spawnv", "spawnve", "spawnvp", "spawnvpe",
                "fork", "forkpty", "execv", "execve")),
    (socket, "socket", ("create_connection", "create_server", "socketpair", "getaddrinfo", "gethostbyname",
                        "gethostbyname_ex", "gethostbyaddr", "getnameinfo")),
    (socket.socket, "socket.socket", ("connect", "connect_ex", "bind", "listen", "sendto", "sendmsg")),
]
if os.name == "nt":
    import _winapi

    STOOD_IN.append((_winapi, "_winapi", ("CreateProcess",)))
else:
    import _posixsubprocess

    STOOD_IN.append((_posixsubprocess, "_posixsubprocess", ("fork_exec",)))


class Reached(BaseException):
    """A test reached for real what it must stand in for."""


def _dropped_here(name: str) -> bool:
    upper = name.upper()
    return (upper.startswith(("LIMINAL_", "NPM_CONFIG_", "VSCODE_")) or any(
        upper.startswith(p[:-1]) if p.endswith("*") else upper == p for p in constants.DROP))


@pytest.fixture(autouse=True)
def no_outside(monkeypatch, tmp_path):
    no_saved_variables(monkeypatch)
    monkeypatch.setattr(deployment, "_mode", "desktop")
    reached: list[str] = []

    def refuse(what):
        def stand_in(*args, **kwargs):
            __tracebackhide__ = True  # its arguments (an environment, with its keys' values) never printed
            reached.append(what)
            raise Reached(f"the test reached {what} for real: give the code a stand-in")
        return stand_in

    for owner, said, names in STOOD_IN:
        for name in names:
            if hasattr(owner, name):
                monkeypatch.setattr(owner, name, refuse(f"{said}.{name}"))
    monkeypatch.setattr(shutil, "which", lambda name, *a, **k: None)
    monkeypatch.setattr(mounts, "foreign", lambda path, *a, **k: False)
    for name in list(os.environ):
        if _dropped_here(name):
            monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("LIMINAL_PLATFORM_DIR", str(tmp_path / "platform-dir"))
    monkeypatch.setenv("LIMINAL_LOG_DIR", str(tmp_path / "log"))
    monkeypatch.setenv("LIMINAL_LOG_PINNED", "1")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    yield reached
    assert not reached, f"the test reached the outside for real: {reached}"


# -- the platform and its other plugins --------------------------------------------------------------------------------
class Sessions:
    """Only the current local admin session supplies proof."""

    def __init__(self):
        self.signed_in = {"admin", "member", "other", "federated"}

    def session(self, handler):
        return handler if handler in self.signed_in else None

    def is_admin(self, session):
        return session == "admin"


class Gate(Frame):
    """Real present and authorize_hook without starting Platform or Login."""

    def __init__(self):
        self.sessions = Sessions()
        self.login_object = lambda: self.sessions


@pytest.fixture
def frame():
    return Gate()


@pytest.fixture
def admin(frame):
    with frame.authorize_hook("admin", MACHINE, "status"):
        yield


@pytest.fixture
def admin_page(admin):
    with asking.asking(asking.PAGE):
        yield


def row(name, **given) -> dict:
    """One instance as a model server's `serving` says it (machines/modelserver.py's shape)."""
    out = {"name": name, "title": "", "where": "local", "local": True, "base": HTTP + "127.0.0.1:9931",
           "openai": HTTP + "127.0.0.1:9931/v1", "plain": False, "state": "running", "key": "", "model": "",
           "context": None, "models": [], "asked": "", "port": 9931}
    out.update(given)
    return out


def serving() -> dict:
    """What three inference plugins say they serve."""
    return {
        "ollama": {"plugin": "ollama", "title": "Ollama", "native": "ollama", "instances": [
            row("default", where="found", base=HTTP + "127.0.0.1:11434", openai=HTTP + "127.0.0.1:11434/v1",
                state="answering", asked="2026-11-17T20:00:00Z", port=11434,
                models=[{"id": "qwen3:8b", "context": 40960, "tools": True},
                        {"id": "llama3.2:3b", "context": 131072, "tools": True}])]},
        "llamacpp": {"plugin": "llamacpp", "title": "llama.cpp", "native": "llamacpp", "instances": [
            row("gpu", title="The GPU", key=KEY_VARIABLE, model=MODEL,
                models=[{"id": MODEL, "context": 32768, "tools": True}]),
            row("cpu", state="stopped", base=HTTP + "127.0.0.1:9932", openai=HTTP + "127.0.0.1:9932/v1", port=9932)]},
        "vllm": {"plugin": "vllm", "title": "vLLM", "native": "vllm", "instances": [
            row("box", where="remote", local=False, base=HTTP + "gpu-box.example.test:8000",
                openai=HTTP + "gpu-box.example.test:8000/v1", plain=True, state="unasked", port=8000,
                models=[{"id": "Qwen/Qwen3-8B", "context": 32768, "tools": None}])]},
    }


class App:
    """The platform as a harness asks it: the plugins attached with their hooks, and `ask(name, hook, args)`."""

    def __init__(self):
        self.serving = serving()
        self.asked: list[tuple[str, str, list]] = []

    def plugins(self) -> dict:
        faces = {name: {"name": name, "hooks": {"present": "()", "status": "()", "serving": "(name='')",
                                                "models_of": "(name)"}} for name in self.serving}
        faces["continue"] = {"name": "continue", "hooks": {"use": "(server, model, *values)"}}
        return faces

    def ask(self, name: str, hook: str, args: list):
        self.asked.append((name, hook, list(args)))
        if hook == "serving" and name in self.serving:
            return copy.deepcopy(self.serving[name])
        raise LookupError(f"{name} offers no {hook!r}")


class Pairs(Login):
    """The platform's login as a test has it: pairs kept in memory."""

    def __init__(self):
        self.kept: dict[str, str] = {}

    def user(self) -> dict:
        return {"name": "someone"}

    def vector(self, name: str) -> str:
        variable = variable_name(name)
        if variable not in self.kept:
            raise Unauthorized(f"no {name}", 404)
        return self.kept[variable]

    def names(self) -> set[str]:
        return {pair_name(v) for v in self.kept}

    def save(self, variable: str, value: str | None) -> str:
        if value is None:
            self.kept.pop(variable, None)
        else:
            self.kept[variable] = value
        return "the test's pairs"


# -- this machine's outside --------------------------------------------------------------------------------------------
class Clock:
    def __init__(self):
        self.now = 1_000_000.0

    def __call__(self) -> float:
        return self.now


class Which:
    """PATH as a test has it: the programs found by name."""

    def __init__(self, found: dict | None = None):
        self.found = dict(found or {})

    def __call__(self, name, mode=None, path=None):
        return self.found.get(name)


class Window:
    def __init__(self, pid: int):
        self.pid, self.code = pid, None

    def poll(self):
        return self.code


class Popen:
    """A stand-in for subprocess.Popen: what each start was given, and the window it made."""

    def __init__(self):
        self.made: list[dict] = []

    def __call__(self, argv, **kw):
        self.made.append({"argv": list(argv), **kw})
        return Window(4321 + len(self.made))


class Never:
    """A stand-in that must not be asked (a status runs nothing)."""

    def __init__(self, what: str):
        self.what, self.asked = what, []

    def __call__(self, *args, **kwargs):
        self.asked.append(args)
        raise AssertionError(f"{self.what} was asked: it must not be")


class Opener:
    """Each pinned address answers with its bytes. `stop` is called after `stop_after` chunks (a cancel meanwhile)."""

    def __init__(self):
        self.files: dict[str, bytes] = {}
        self.asked: list[str] = []
        self.chunk = 4096
        self.stop_after: int | None = None
        self.stop = None

    def __call__(self, url, headers, timeout):
        self.asked.append(url)
        if url not in self.files:
            return Reply(404, {}, ())
        body = self.files[url]
        pieces = [body[i:i + self.chunk] for i in range(0, len(body), self.chunk)]

        def chunks():
            for n, piece in enumerate(pieces):
                if self.stop_after is not None and n == self.stop_after and self.stop is not None:
                    self.stop()
                yield piece
        return Reply(200, {"Content-Length": str(len(body))}, chunks())


class Streamer:
    """A streamed command (npm, VS Code's command): what each was given, its lines, and what the real one would do to
    the disk (`does`: a function of the command), its exit code (`code`)."""

    def __init__(self):
        self.ran: list[dict] = []
        self.does = None
        self.code = 0
        self.lines: list[str] = []

    def __call__(self, argv, line, *, env, cwd, timeout, cancel):
        self.ran.append({"argv": list(argv), "env": dict(env), "cwd": cwd, "timeout": timeout})
        for text in self.lines:
            line(text)
        if self.does is not None:
            self.does(list(argv), cwd)
        return self.code


@pytest.fixture
def user(tmp_path) -> Path:
    """The user's home folder."""
    folder = tmp_path / "home"
    folder.mkdir()
    return folder


@pytest.fixture
def project(tmp_path) -> Path:
    folder = tmp_path / "project"
    folder.mkdir()
    return folder


def outside(tmp_path: Path, system: str, user: Path, *, desktop: bool = True, found: dict | None = None,
            env: dict | None = None) -> Outside:
    given = dict(ENV if env is None else env)
    given["USERPROFILE" if system == "windows" else "HOME"] = str(user)
    return Outside(env=given, system=system, wsl="", home=tmp_path / "platform" / "ai" / "continue", clock=Clock(),
                   which=Which(found), interactive=lambda: desktop, popen=Popen(), streamer=Streamer(),
                   opener=Opener(), runner=Never("a short command"), variables=lambda: DECLARED)


def make(tmp_path: Path, user: Path, system: str = "windows", *, machine: str = "x64", musl: bool = False,
         attached: bool = True, **kw) -> ContinuePlugin:
    p = ContinuePlugin(outside(tmp_path, system, user, **kw), machine=machine, musl=musl)
    if attached:
        p.attach(App(), Pairs())
        p.login.kept[KEY_VARIABLE] = KEY  # kept by llama.cpp's plugin for its instance gpu, through the same login
    return p


@pytest.fixture
def windows(tmp_path, user) -> ContinuePlugin:
    return make(tmp_path, user, "windows")


@pytest.fixture
def linux(tmp_path, user) -> ContinuePlugin:
    return make(tmp_path, user, "linux")


def chosen(p: ContinuePlugin, server="llamacpp/gpu", model=MODEL, folder="", **options) -> None:
    p.login.kept[p.variable("use")] = json.dumps({"v": 1, "server": server, "model": model, "folder": str(folder),
                                                  "options": options})


def cli_files(prefix: Path, *, version=constants.CLI_VERSION, integrity=constants.CLI_INTEGRITY,
              lock=True) -> None:
    """What npm install --prefix PREFIX @continuedev/cli@1.5.47 leaves: the package with its program, and its lock."""
    cli = prefix / "node_modules" / "@continuedev" / "cli"
    (cli / "dist").mkdir(parents=True, exist_ok=True)
    (cli / "package.json").write_text(json.dumps({"name": "@continuedev/cli", "version": version,
                                                  "bin": {"cn": "dist/cn.js"}, "type": "module"}), encoding="utf-8")
    (cli / "dist" / "cn.js").write_text("#!/usr/bin/env node\nimport './index.js';\n", encoding="utf-8")
    if lock:
        packages = {"": {"dependencies": {"@continuedev/cli": "^1.5.47"}},
                    "node_modules/@continuedev/cli": {"version": version, "integrity": integrity}}
        (prefix / "package-lock.json").write_text(json.dumps({"lockfileVersion": 3, "packages": packages}),
                                                  encoding="utf-8")


def installed(p: ContinuePlugin) -> Path:
    """The plugin's install as Install leaves it: app/1.5.47 with Node.js and the CLI, CURRENT naming it."""
    folder = p.home / "app" / constants.PIN
    node = folder.joinpath(*constants.NODE_PROGRAM[p.system])
    node.parent.mkdir(parents=True, exist_ok=True)
    node.write_bytes(b"a stand-in node")
    cli_files(folder / "cli")
    (p.home / "app" / "CURRENT").write_text(constants.PIN + "\n", encoding="utf-8")
    return folder


def node_archive(system: str, top: str) -> bytes:
    """A small archive in the layout of Node.js's own (its one top folder; node and npm-cli.js where its packaging
    puts them)."""
    if system == "windows":
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w") as z:
            z.writestr(f"{top}/node.exe", b"MZ a stand-in node")
            z.writestr(f"{top}/npm.cmd", b"@echo off\r\n")
            z.writestr(f"{top}/node_modules/npm/bin/npm-cli.js", b"// a stand-in npm\n")
            z.writestr(f"{top}/node_modules/npm/package.json", b'{"name": "npm", "version": "10.8.2"}')
        return out.getvalue()
    out = io.BytesIO()
    with tarfile.open(fileobj=out, mode="w:xz") as t:
        for name, data, mode in ((f"{top}/bin/node", b"\x7fELF a stand-in node", 0o755),
                                 (f"{top}/lib/node_modules/npm/bin/npm-cli.js", b"// a stand-in npm\n", 0o755),
                                 (f"{top}/lib/node_modules/npm/package.json", b'{"name": "npm"}', 0o644)):
            info = tarfile.TarInfo(name)
            info.size, info.mode = len(data), mode
            t.addfile(info, io.BytesIO(data))
        if os.name != "nt":  # Node's bin/npm, a link inside the archive (made only where links can be)
            link = tarfile.TarInfo(f"{top}/bin/npm")
            link.type, link.linkname = tarfile.SYMTYPE, "../lib/node_modules/npm/bin/npm-cli.js"
            t.addfile(link)
    return out.getvalue()


def pinned(monkeypatch, system: str, machine: str, data: bytes) -> tuple[str, str]:
    """Node.js's archive for this run pinned at `data`'s size and sum (the real figures cannot be met by a stand-in):
    (its name, its address)."""
    name, _, _ = constants.NODE_ARCHIVES[(system, machine)]
    archives = dict(constants.NODE_ARCHIVES)
    archives[(system, machine)] = (name, len(data), hashlib.sha256(data).hexdigest())
    import plugin_platform_continue as plugin

    monkeypatch.setattr(plugin, "NODE_ARCHIVES", archives)
    return name, constants.NODE_DIST + name


def npm_does(**kw):
    """What the real npm install does to the disk, for the Streamer."""
    def does(argv, cwd):
        if len(argv) > 2 and argv[2] == "install":
            cli_files(Path(argv[argv.index("--prefix") + 1]), **kw)
    return does


def table(status: dict, title: str) -> dict:
    return next(t for t in status["tables"] if t["title"] == title)


def form(status: dict, form_id: str) -> dict:
    return next(f for f in status["forms"] if f["id"] == form_id)


def button(status: dict, form_id: str) -> dict:
    found = [a for a in status["actions"] if a.get("form") == form_id]
    for t in status["tables"]:
        found += [a for a in t.get("actions") or [] if a.get("form") == form_id]
    return found[0]
