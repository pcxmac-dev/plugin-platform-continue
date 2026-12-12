"""Continue for Liminal (the user, 2026-11-16: "i also need 3 harness plugins for the platform :: OpenCode, Aider, and
Continue"; "they will be classified as AI plugins"; "all three plugins need to allow installation and configuration of
their respective code"; "also remote connection to instances if possible"; 2026-11-17: "all plugins are middleware",
"even for other plugins", "and then the app object code"): Continue's command-line agent, cn, and its VS Code
extension, both end of life, their final builds installed, configured against one instance of an inference plugin's
and opened in a folder you give.

A harness (liminal_libs.machines.harness.Harness, liminal-libs 1.121.1): the middleware of its kind between Continue and
the platform. Its standard interface is the base's, which the platform's object code asks (Install…, Uninstall…, Use…,
Open…, Command…, Ask…). It adds three editor actions and declares the API card read separately.
It asks the inference plugins what they serve through the platform (`serving`, `models_of`), never by their
objects, and no plugin asks it anything.

- Install (a desktop admin job, its size and licence said first, the licence accepted in a second confirmation):
  Node.js 20.20.2's archive for this system from nodejs.org, checked against the sha256 pinned here, unpacked into
  <the platform's folder>/ai/continue/app/1.5.47/node (a copy of the plugin's own, never on PATH); then its npm installs
  @continuedev/cli 1.5.47 into app/1.5.47/cli (no scripts, no audit, no fund message, no update notice, its cache in
  downloads/ and removed afterwards, an empty user and global npm configuration, the public registry named, and none
  of your npm or Node.js settings, proxies or OpenSSL configuration in its environment: NPM_DROP, whatever a name's
  case), and the CLI's sha512 as npm's lock file records it is compared with the one pinned here before the install is
  put in use: a lock that records none puts nothing in use. Nothing on a musl Linux (Node.js publishes no build for
  it). cn is never run to look: every start of it sends.
- What a found install means: a cn on your PATH is yours, said on the page and never run, read, configured, replaced
  or removed from here.
- Use… (one instance of an inference plugin's, a model, its context, its tools, Claude Code's hooks, the commit
  trailer) is kept through the login; Open… starts cn in a folder you give (a console window of its own on Windows
  with a desktop; anywhere else the lines to paste into a terminal of yours), and Command… shows those lines. For each
  start the plugin writes into its own folder the configuration of that choice, a file of its own named by its server
  and its text's sha256 (one model, the key named and never written; the newest 16 kept), cn's global state with its
  self-update off, and its own hook settings in the global folder of that hooks setting (one for off, one for on), and
  starts `cn --config <that file> --ask Fetch` with its global folder moved there (CONTINUE_GLOBAL_DIR), its metrics
  forbidden, its self-update stopped twice, the base of its calls to its maker pointed at a closed port of this
  machine, and every hosted provider's key and every pair of Liminal's left out of its environment: lines shown for
  one choice start cn with that choice, whatever is chosen or started after them.
- What it must say before it is used ("Before you use it", Open…'s words): it is end of life; cn asks api.continue.dev
  for its newest version at every start with a hashed id of this machine, and that has no switch, and its /update
  still installs with your own npm; Claude Code's hooks (off unless chosen); its tools ask in their normal mode, and
  Shift+Tab leaves that mode; what it keeps and where; the commit trailer and its switch; the programs it starts by
  itself; its Node.js; and for the instance chosen what its server does past its context.
- The editor (its own three hooks): Continue for VS Code 2.0.0 installed from its package for this VS Code's platform,
  downloaded from Open VSX and checked against the sha256 pinned here, by VS Code's own command (a job; removed the
  same way, asked twice); and Liminal's configuration for it, ~/.continue/configs/liminal.yaml, the one file written
  among Continue's own (the editor takes no switch and reads no environment), marked as Liminal's, never over a file
  that is not, never with a key.

    python -m plugin_platform_continue status | command [FOLDER] | install --force | uninstall --force
        | extension-install --force | extension-remove --force | editor write|remove
"""
from __future__ import annotations

import contextvars
import itertools
import json
import os
import platform as py_platform
import subprocess
import threading
from dataclasses import replace
from functools import wraps
from pathlib import Path
from typing import Mapping

from liminal_libs import deployment, mounts
from liminal_libs.apps import asking
from liminal_libs.apps.authorization import Unauthorized
from liminal_libs.machines import children, download
from liminal_libs.machines.ai import ACCEPT_LICENCE, ACCEPT_REMOVAL, DOWNLOADS, Installed, Package, Refusal, Setting
from liminal_libs.machines.ai import PLATFORM_DIR_VAR, exactly
from liminal_libs.machines.children import Launch
from liminal_libs.machines.download import Source
from liminal_libs.machines.harness import CHOOSE, NO_APP, Harness, HarnessRun, Use
from liminal_libs.machines.terminal import Cancelled
from liminal_libs.machines.world import size_words

from . import downloads, editor, files, page
from .apis import APIS, CN, NODE, VSCODE
from .constants import (CLI, CLI_DIR, CLI_INTEGRITY, CLI_PACKAGES, CLI_TARBALL_SIZE, CLI_VERSION, CLOSED_BASE,
                        CN_DIR, CODE_S, CONFIGS, CONFIGS_KEPT, CONTEXT_MAX, CONTEXT_MIN, DROP, EXTENSION,
                        EXTENSION_LICENCE, EXTENSION_VERSION, GLOBAL, GLOBAL_HOOKS, HOSTS, NAME, NODE_ARCHIVES,
                        NODE_DIST, NODE_NPM, NODE_PROGRAM, NODE_VERSION, NPM_CLI, NPM_DROP, NPM_FLAGS, NPM_S, PIN,
                        REGISTRY, SECRET, SIGNATURE, TITLE, VSIX, VSIX_HOSTS, vsix_name, vsix_url)

__version__ = "0.2.0"
LIBS_FLOOR = "1.121.1"
EDITOR_S = 30.0  # what the files said of VS Code and the editor is kept this long between two draws
EDITOR_TABLE = "Editor extension"
BEFORE_TABLE = "Before you use it"
JSON_MOST = 4 << 20  # bytes of a JSON file of Continue's or npm's read at the most
LINES_MOST = 60  # lines of one answer
EXTENSION_TITLE = "Continue for VS Code"
LOOKED_MOST = 512  # entries of the configurations' folder looked at, at the most, to keep the newest
# What else is taken out of a child's environment while the install's npm runs, in this thread alone (npm_dropped):
# set around that one command, so cn, VS Code's command and the rest keep the base's drop
_NPM_RUN: contextvars.ContextVar[tuple[str, ...]] = contextvars.ContextVar("plugin_platform_continue_npm",
                                                                           default=())


def machine_word(raw) -> str:
    """This machine's processor as the pins name it: "x64", "arm64", "armhf", else what Python says, lowered."""
    said = str(raw or "").strip().lower()
    if said in ("amd64", "x86_64", "x64", "em64t"):
        return "x64"
    if said in ("arm64", "aarch64", "arm64e"):
        return "arm64"
    if said.startswith("armv7") or said in ("armhf", "arm"):
        return "armhf"
    return said or "unknown"


def musl_here() -> bool:
    """Whether this Linux is a musl one, told without running anything: /etc/alpine-release is there, or Python's own
    word on its C library does not name glibc."""
    if os.path.exists("/etc/alpine-release"):
        return True
    try:
        library, _ = py_platform.libc_ver()
    except (OSError, ValueError):
        return False
    return library != "glibc"


def _npm_reads(name: str) -> bool:
    """Whether npm or the Node.js it runs on reads the variable `name` as a setting (NPM_DROP), whatever its case."""
    upper = name.upper()
    return any(upper.startswith(p[:-1].upper()) if p.endswith("*") else upper == p.upper() for p in NPM_DROP)


def npm_dropped(env: Mapping[str, str]) -> tuple[str, ...]:
    """What the install's npm is run without, beside the base's drop: NPM_DROP, and every name of `env` it names
    whatever its case (npm reads npm_config_* and the proxy variables so on Linux too, where a name's case counts and
    a pattern is matched as it is written)."""
    return tuple(dict.fromkeys([*NPM_DROP, *(str(n) for n in env if _npm_reads(str(n)))]))


def _read(path: Path, most: int = JSON_MOST) -> str | None:
    """A small file's text; None when it is not there, too large or not text."""
    try:
        if path.stat().st_size > most:
            return None
        return path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError):
        return None


def _first_line(path: Path) -> str:
    """A file's first line ("": it cannot be read as text)."""
    try:
        with open(path, encoding="utf-8-sig") as f:
            return f.readline(4096)
    except (OSError, UnicodeError):
        return ""


def _json(path: Path):
    text = _read(path)
    if text is None:
        return None
    try:
        return json.loads(text)
    except ValueError:
        return None


def _write_whole(path: Path, text: str) -> None:
    """A file written whole: a part file beside it, renamed over it once written."""
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + download.PART)
    with open(part, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(part, path)


def _write_changed(path: Path, text: str) -> None:
    """`text` written whole into `path` unless the file holds it already (left as it is then)."""
    if _read(path) != text:
        _write_whole(path, text)


def _line(e: BaseException) -> str:
    said = " ".join(str(e).split())
    return said or type(e).__name__


def _answer(said: str, ok: bool = True, lines=()) -> dict:
    shown = [str(x) for x in lines if str(x).strip()]
    if len(shown) > LINES_MOST:
        shown = [*shown[:LINES_MOST - 1], f"… and {len(shown) - LINES_MOST + 1:,} more"]
    return {"said": said, "ok": ok, "lines": shown}


def _button(form: str, title: str, values: Mapping | None = None, why: str = "") -> dict:
    """A button that opens `form` (its fields filled from `values`), disabled with `why` when that is said."""
    out: dict = {"form": form, "title": title}
    if values is not None:
        out["values"] = dict(values)
    if why:
        out.update(disabled=True, note=why)
    return out


def _entry_of(cli: Path) -> tuple[Path, str] | None:
    """The file bin.cn names in the CLI's package.json, and the CLI's version; None when it is not there whole."""
    deployment.check_setting("Continue CLI folder", cli)
    manifest = _json(cli / "package.json")
    if not isinstance(manifest, dict):
        return None
    named = manifest.get("bin")
    named = named.get("cn") if isinstance(named, dict) else named
    deployment.check_setting("Continue manifest entry", named)
    if not isinstance(named, str) or not named.strip():
        return None
    parts = named.replace("\\", "/").split("/")
    if named.startswith(("/", "\\")) or ".." in parts or ":" in named:
        return None
    entry = cli.joinpath(*[p for p in parts if p and p != "."])
    deployment.check_setting("Continue CLI entry", entry)
    return (entry, str(manifest.get("version") or "")) if entry.is_file() else None


def model_of(at: Mapping, model: str) -> Mapping:
    """The model's row among those the instance listed last ({}: not listed)."""
    for m in at.get("models") or ():
        if isinstance(m, Mapping) and str(m.get("id") or "").strip() == model:
            return m
    return {}


def _number(value) -> int | None:
    return value if isinstance(value, int) and not isinstance(value, bool) and value > 0 else None


def server_context(at: Mapping, model: str) -> int | None:
    """What the server says of the model's context: the model's own as last listed, else the instance's setting."""
    return _number(model_of(at, model).get("context")) or _number(at.get("context"))


def server_tools(at: Mapping, model: str):
    """Whether the server lists the model as calling tools: True, False, or None where it says nothing."""
    said = model_of(at, model).get("tools")
    return said if isinstance(said, bool) else None


def _guarded(hook):
    """Direct calls (including the CLI) need the same request and audience as Platform dispatch."""
    @wraps(hook)
    def guarded(self, *args, **kwargs):
        asking.check(self, hook.__name__)
        return hook(self, *args, **kwargs)
    return guarded


def _check_command(argv, cwd) -> None:
    deployment.check_setting("Continue program", argv[0] if argv else "")
    deployment.check_setting("Continue arguments", tuple(argv[1:]))
    deployment.check_setting("Continue working folder", cwd)


def _start_program(argv, **kwargs):
    """Recheck the complete command after Harness adds its console helper and any Linux terminal."""
    _check_command(argv, kwargs.get("cwd"))
    return subprocess.Popen(argv, **kwargs)


class ContinueRun(HarnessRun):
    """Continue's run state, beside a harness's: what the files said of VS Code and the editor, and when; the stop of
    the extension's install under way."""

    def __init__(self):
        super().__init__()
        self.editor_lock = threading.Lock()
        self.editor: tuple[float, editor.Editor] | None = None
        self.extension: threading.Event | None = None


class ContinuePlugin(Harness):
    """Continue's harness plugin: its CLI installed into the plugin's own folder and started against one instance of
    an inference plugin's, and its VS Code extension and the editor's configuration, each on the user's click."""

    name = NAME
    title = TITLE
    version = __version__
    about = page.ABOUT
    order = 522  # the harnesses: OpenCode 520, Aider 521, Continue 522
    ICON = "continuedev"  # Continue's hexagon of three folded chevrons (liminal-libs 1.62.0's icons.js)
    LIBS_FLOOR = LIBS_FLOOR
    apis = APIS
    OPTIONS = (
        Setting("context", "Context", "number", min=CONTEXT_MIN, max=CONTEXT_MAX,
                note="the tokens the model really has on that server; left empty: the server's word. cn keeps the "
                     "conversation within it and never sends it"),
        Setting("tools", "Tools", "choice", "auto",
                choices=(("auto", "auto", "the server's word; yes where it says nothing"), ("yes", "yes"),
                         ("no", "no")),
                note="whether config.yaml declares the model as calling tools (capabilities: tool_use)"),
        Setting("hooks", "Claude Code's hooks", "choice", "off",
                choices=(("off", "off", "none run: cn's own settings file here says disableAllHooks"),
                         ("on", "on", "the hooks of ~/.claude/settings.json and of the folder's .claude and "
                                      ".continue settings run, without asking")),
                note="cn runs the hooks of Claude Code's settings files beside its own"),
        Setting("trailer", "Commit trailer", "choice", "on",
                choices=(("on", "on", "cn asks the model to end each commit message it writes with Generated with "
                                      "Continue and Co-Authored-By: Continue (its own way)"),
                         ("off", "off", f"not asked: {SIGNATURE} is set for it")),
                note=f"what cn asks the model to add to a commit it makes; a {SIGNATURE} of your own is not read from "
                     "here (every CONTINUE_* name is left out of cn's environment)"),
    )
    HOOKS = (*Harness.HOOKS, "extension_install", "extension_remove", "editor_config", "api_facts")
    JOB_HOOKS = (*Harness.JOB_HOOKS, "extension_install")
    CANCEL_HOOKS = (*Harness.CANCEL_HOOKS, "extension_install")
    # Platform also authorizes api_facts independently. These reads inspect the desktop installation,
    # its profile or its model servers. Command writes launch files even when no window opens.
    READ_HOOKS = ("api_facts",)
    SPAWNS_USER_PROGRAM_HOOKS = ("status", "refresh", "command", "ask_models", "api_facts",
                                 "extension_install", "extension_remove", "editor_config")
    # Harness already flags the Node download. cn sends on startup and models_of asks an inference plugin.
    FETCHES_URL_HOOKS = ("open", "ask_models", "extension_install")
    SERVICE_HOOKS: tuple[str, ...] = ()
    # Who may ask its own changes (0.1.1; liminal-libs 1.66.0's word, which liminal-platform 0.34.0 reads): its
    # extension installed in VS Code or removed, and Liminal's configuration for the editor written or deleted, are
    # asked only from its page, never by another plugin nor by an ask that names no one. Its own three alone: the names
    # add up along the class line, so the harness's changes (an install, Use…, Open…: liminal-libs 1.99.0 says them
    # on Harness) are the library's to say
    PAGE_ONLY_HOOKS = ("extension_install", "extension_remove", "editor_config")
    INTERNAL_NOTES = (
        "A harness: the platform's object code asks its standard hooks (install, uninstall, use, open, command, "
        "ask_models); its own three act on VS Code's Continue extension and on ~/.continue/configs/liminal.yaml.",
        "It asks the inference plugins through the platform (serving, models_of) and is asked by no plugin.",
    )
    RUN_STATE = ContinueRun

    def __init__(self, outside=None, *, machine: str | None = None, musl: bool | None = None):
        super().__init__(outside)
        self.out = replace(self.out,
                           opener=downloads.public_opener if self.out.opener is None else self.out.opener,
                           popen=_start_program if self.out.popen is None else self.out.popen)
        self._machine, self._musl = machine, musl  # a test's stand-ins: this machine's processor, a musl Linux

    install = _guarded(Harness.install)
    uninstall = _guarded(Harness.uninstall)
    open = _guarded(Harness.open)
    command = _guarded(Harness.command)

    def _login(self):
        # App.attach owns the login reference. Never consult it or fall back to saved variables when hosted.
        if deployment.hosted():
            raise Unauthorized("Continue is unavailable in hosted mode", 403)
        return super()._login()

    @property
    def home(self) -> Path:
        # The base can inspect the workspace while resolving a default.
        named = self.out.home if self.out.home is not None else self._env().get(PLATFORM_DIR_VAR, "")
        deployment.check_setting("Continue home setting", named)
        return deployment.check_setting("Continue home folder", super().home)

    def fetch(self, source: Source, folder=None, **kwargs) -> Path:
        """Check before the downloader inspects even a complete cached file or a resumable part."""
        deployment.check_setting("Continue archive address", source.url)
        target = self.home / DOWNLOADS if folder is None else folder
        deployment.check_setting("Continue download folder", target)
        return super().fetch(source, target, **kwargs)

    def stream(self, argv, log=None, *, cwd=None, **kwargs) -> int:
        """The final npm and VS Code commands, including the default working directory."""
        _check_command(argv, cwd)
        return super().stream(argv, log, cwd=cwd, **kwargs)

    def use(self, server, model, *values) -> dict:
        """Choose the server, model and profile for the next start."""
        asking.check(self, "use")
        deployment.check_setting("Continue server", server)
        deployment.check_setting("Continue model", model)
        deployment.check_setting("Continue options", values)
        return super().use(server, model, *values)

    def ask_models(self, server) -> dict:
        """Ask the selected inference plugin for the models its instance serves."""
        asking.check(self, "ask_models")
        deployment.check_setting("Continue model query", server)
        return super().ask_models(server)

    def pair(self, variable: str) -> str:
        value = super().pair(variable)
        if variable == self.variable("use"):
            deployment.check_setting("Continue saved profile", value)
        return value

    def keep_pair(self, variable: str, text: str | None) -> str:
        if variable == self.variable("use"):
            deployment.check_setting("Continue profile to save", text)
        return super().keep_pair(variable, text)

    def _kept(self) -> tuple[Use | None, str]:
        use, trouble = super()._kept()
        if use is not None:
            deployment.check_setting("Continue saved server", use.server)
            deployment.check_setting("Continue saved model", use.model)
            deployment.check_setting("Continue saved options", use.options)
            deployment.check_setting("Continue saved folder", use.folder)
        return use, trouble

    def _served(self, fresh: bool = False) -> tuple[list[dict], list[str]]:
        asking.check(self, "status")
        rows, notes = super()._served(fresh)
        for plugin in rows:
            for row in plugin["instances"]:
                deployment.check_setting("Continue server base", row.get("base", ""))
                deployment.check_setting("Continue OpenAI address", row.get("openai", ""))
        return rows, notes

    def _ready(self, folder, *, opening: bool) -> tuple[Use, dict, str]:
        deployment.check_setting("Continue requested folder", folder)
        return super()._ready(folder, opening=opening)

    def _folder(self, given) -> str:
        deployment.check_setting("Continue project folder", given)
        return super()._folder(given)

    def _terminal(self):
        deployment.check_setting("Continue terminal path", self._env().get("PATH", ""))
        found = super()._terminal()
        if found is not None:
            deployment.check_setting("Continue terminal program", found[0])
        return found

    def _window(self, launch: Launch, folder: str, token: str = "") -> tuple[int | None, str]:
        _check_command(launch.argv, launch.cwd or folder)
        return super()._window(launch, folder, token)

    # -- this system ---------------------------------------------------------------------------------------------------
    @property
    def arch(self) -> str:
        """This machine's processor as the pins name it (x64, arm64, armhf)."""
        return machine_word(self._machine if self._machine is not None else py_platform.machine())

    def musl(self) -> bool:
        """Whether this is a musl Linux (never on Windows)."""
        if self.system != "linux":
            return False
        return bool(self._musl) if self._musl is not None else musl_here()

    def _where(self) -> str:
        return f"{'Windows' if self.system == 'windows' else 'Linux'} on {self.arch}"

    def _env(self) -> Mapping[str, str]:
        return self.out.env if self.out.env is not None else os.environ

    def _node_pin(self) -> tuple[str, int, str] | None:
        return None if self.musl() else NODE_ARCHIVES.get((self.system, self.arch))

    # -- what every AI plugin says -------------------------------------------------------------------------------------
    def runs_here(self) -> str:
        if self.musl():
            return "Node.js publishes no build for musl systems: Continue's CLI is not installed here"
        if self._node_pin() is None:
            return (f"no build of Node.js {NODE_VERSION} is pinned for {self._where()}: Continue's CLI is not "
                    "installed here")
        return ""

    def package(self) -> Package | None:
        pin = self._node_pin()
        if pin is None:
            return None
        name, size, _ = pin
        return Package(
            "Continue CLI", CLI_VERSION, size + CLI_TARBALL_SIZE, page.licence(self.system, self.arch), HOSTS,
            parts=(f"Node.js {NODE_VERSION} ({name}, a copy of the plugin's own) and @continuedev/cli {CLI_VERSION} "
                   f"with the packages npm resolves for it on the day (the {CLI_PACKAGES} its four dependency ranges "
                   "bring today, and sharp's image library for this platform: not counted in its size)"),
            keeps=(f"{self._cn_folder()} (its sessions, logs and development data) stays; your own ~/.continue was "
                   "never touched; the VS Code extension and Liminal's editor configuration stay, each with a Remove… "
                   "of its own."),
            pin=PIN,
            checked=("Node.js's archive is checked against the sha256 pinned in this plugin; npm, given none of your "
                     "npm or Node.js settings and no proxy, checks every package against the sha512 the npm registry "
                     "gives for it, and the CLI's is compared with the one pinned in this plugin before it is put in "
                     "use; nothing is put in use without that comparison."))

    def install_form(self, pkg: Package, have: Installed | None) -> dict:
        form = super().install_form(pkg, have)
        # The base describes OS elevation. Liminal still requires an admin session.
        notice = "requires a Liminal desktop admin, without OS elevation"
        for part, field in ((form, "note"), (form["confirm"], "words")):
            part[field] = part[field].replace("no administrator is asked", notice)
        return form

    def _programs_in(self, folder: Path) -> tuple[Path, Path, str] | None:
        """(node, the CLI's entry, its version) of the install in `folder`; None when it is not there whole."""
        deployment.check_setting("Continue install folder", folder)
        node = folder.joinpath(*NODE_PROGRAM[self.system])
        deployment.check_setting("Continue Node program", node)
        found = _entry_of(folder.joinpath(*CLI_DIR))
        if not node.is_file() or found is None:
            return None
        return node, found[0], found[1]

    def installed(self) -> Installed | None:
        folder = self.current()
        found = self._programs_in(folder) if folder is not None else None
        if found is None:
            return None
        return Installed(found[2], str(folder), "plugin",
                         note=f"cn on a Node.js {NODE_VERSION} of its own, never on your PATH")

    def yours(self) -> str:
        """A cn on your PATH ("": none), looked up by name: never run, read, configured, replaced or removed."""
        deployment.check_setting("Continue search path", self._env().get("PATH", ""))
        try:
            found = str(self.out.which("cn") or "")
        except Exception:  # noqa: BLE001 - a PATH that cannot be read finds nothing
            return ""
        return deployment.check_setting("Continue PATH program", found)

    def install_into(self, log, cancel) -> list[str]:
        pin = self._node_pin()
        if pin is None:
            raise Refusal(self.runs_here())
        name, size, sha256 = pin
        folder = self.building(PIN)
        archive = self.fetch(Source(NODE_DIST + name, name, size, sha256), log=log, cancel=cancel)
        into = deployment.check_setting("Continue Node folder", folder / "node")
        self.unpack(archive, into, log=log, cancel=cancel, strip=1)
        node, npm = folder.joinpath(*NODE_PROGRAM[self.system]), folder.joinpath(*NPM_CLI[self.system])
        for what, path in (("node", node), ("npm-cli.js", npm)):
            deployment.check_setting("Continue installer program", path)
            if not path.is_file():
                raise download.DownloadError(f"{name} holds no {what} where Node.js's packaging puts it "
                                             f"({path.relative_to(folder).as_posix()}): nothing is installed")
        if cancel():
            raise Cancelled("cancelled before npm ran")
        npmrc = deployment.check_setting("Continue npm profile", self.home / "config" / "npmrc")
        _write_whole(npmrc, "")  # npm's user and global configuration: empty, so no setting of yours reaches it
        cache = self.home / DOWNLOADS / "npm-cache"
        prefix = deployment.check_setting("Continue npm prefix", folder / "cli")
        prefix.mkdir(parents=True, exist_ok=True)
        log(f"installing {CLI}@{CLI_VERSION} with npm {NODE_NPM} into {prefix}")
        leaving = _NPM_RUN.set(npm_dropped(self._env()))  # none of your npm or Node.js settings reaches it
        try:
            code = self.stream([str(node), str(npm), "install", "--prefix", str(prefix), *NPM_FLAGS,
                                f"{CLI}@{CLI_VERSION}"], log, env=self.npm_env(cache, npmrc), cwd=str(prefix),
                               timeout=NPM_S, cancel=cancel)
        finally:
            _NPM_RUN.reset(leaving)
        if code != 0:
            raise download.DownloadError(f"npm ended with exit code {code}: {CLI} {CLI_VERSION} is not installed "
                                         "(npm's lines are in the panel)")
        lines = self._checked(folder)
        if cancel():
            raise Cancelled("cancelled before it was put in use")
        lines += self._forget(cache, "npm's cache")
        lines += self.adopt(PIN)
        lines += self._forget(archive, archive.name)
        return lines

    @staticmethod
    def npm_env(cache: Path, npmrc: Path) -> dict[str, str]:
        """What npm is told for the install, by its own variables, laid over an environment without any setting of
        yours (`dropped` while it runs): its cache, an empty user and global configuration, and the public
        registry."""
        deployment.check_setting("Continue npm cache", cache)
        deployment.check_setting("Continue npm configuration", npmrc)
        registry = deployment.check_setting("Continue npm registry", REGISTRY)
        return {"npm_config_cache": str(cache), "npm_config_userconfig": str(npmrc),
                "npm_config_globalconfig": str(npmrc), "npm_config_registry": registry}

    def dropped(self) -> tuple[str, ...]:
        """What is taken out of a child's environment: the base's (every pair of Liminal's, LIMINAL_*), and while the
        install's npm runs, in that thread alone, every setting of yours npm or its Node.js would read (npm_dropped:
        npm_config_* in any case, NODE_*, the proxy variables, OPENSSL_CONF)."""
        return tuple(dict.fromkeys([*super().dropped(), *_NPM_RUN.get()]))

    def _checked(self, folder: Path) -> list[str]:
        """The CLI npm installed, looked at before it is put in use: its version, its program and its sha512 as npm's
        lock file records it, against the pins. A DownloadError in words when one of them is not what is pinned, and
        when no lock file records its sha512 (it is then not compared, so nothing is put in use)."""
        cli = folder.joinpath(*CLI_DIR)
        found = _entry_of(cli)
        if found is None:
            raise download.DownloadError(f"npm ended, and {CLI} is not in {cli} whole (its package.json and the "
                                         "program it names): nothing is put in use")
        if found[1] != CLI_VERSION:
            raise download.DownloadError(f"npm installed {CLI} {found[1] or '(no version)'}, not {CLI_VERSION}: "
                                         "nothing is put in use")
        recorded = ""
        for lock in (folder / "cli" / "package-lock.json", folder / "cli" / "node_modules" / ".package-lock.json"):
            data = _json(lock)
            packages = data.get("packages") if isinstance(data, dict) else None
            row = packages.get("node_modules/@continuedev/cli") if isinstance(packages, dict) else None
            if isinstance(row, dict) and isinstance(row.get("integrity"), str):
                recorded = row["integrity"]
                break
        sums = recorded.split()
        if CLI_INTEGRITY in sums:
            return [f"{CLI} {CLI_VERSION}: its sha512, as npm's lock file records it, is the one pinned in this plugin"]
        if any(s.startswith("sha512-") for s in sums):
            raise download.DownloadError(f"npm installed {CLI} {CLI_VERSION} with another sha512 than the one pinned "
                                         "in this plugin: nothing is put in use")
        raise download.DownloadError(f"npm's lock file records no sha512 of {CLI} {CLI_VERSION}, so it cannot be "
                                     "compared with the one pinned in this plugin: nothing is put in use")

    def _forget(self, path: Path, what: str) -> list[str]:
        """What was downloaded or cached for the install removed once it is not needed: its line."""
        deployment.check_setting("Continue cleanup path", path)
        if not os.path.lexists(path):
            return []
        try:
            freed = download.remove_tree(path, self.home)
        except (OSError, ValueError, mounts.NotHere) as e:
            return [f"{what} could not be removed ({_line(e)}): the next install or uninstall removes it"]
        return [f"removed {what} ({size_words(freed)})"]

    # -- what a harness says -------------------------------------------------------------------------------------------
    def _context(self, use: Use, at: Mapping) -> int:
        typed = _number(use.options.get("context"))
        said = typed or server_context(at, use.model)
        if said is None:
            raise Refusal(f"{page.server_words(at)} does not say {use.model}'s context: give it under Use… (Context)")
        return said

    def _tools(self, use: Use, at: Mapping) -> bool:
        chosen = str(use.options.get("tools") or "auto")
        if chosen in ("yes", "no"):
            return chosen == "yes"
        return server_tools(at, use.model) is not False

    @staticmethod
    def _hooks_on(use: Use | None) -> bool:
        return use is not None and use.options.get("hooks") == "on"

    @staticmethod
    def _trailer_on(use: Use | None) -> bool:
        return use is None or use.options.get("trailer") != "off"

    def _cn_folder(self) -> Path:
        return self.home.joinpath(*CN_DIR)

    def _global(self, use: Use | None) -> Path:
        """cn's global folder for the choice `use` (CONTINUE_GLOBAL_DIR): one for each setting of Claude Code's
        hooks, since cn reads that setting from the settings.json there."""
        folder = self._cn_folder() / (GLOBAL_HOOKS if self._hooks_on(use) else GLOBAL)
        return deployment.check_setting("Continue global folder", folder)

    def _configuration(self, at: Mapping, text: str) -> Path:
        """The file of the configuration `text`, written whole in the configurations' folder under the name of that
        text (files.config_name), and stamped with the plugin's clock: written again as it is when it is there, so it
        counts as the newest. The newest CONFIGS_KEPT of the plugin's own are kept: an older one is removed, and a line
        naming it then fails to start cn rather than start it with another configuration."""
        folder = deployment.check_setting("Continue configurations folder", self._cn_folder() / CONFIGS)
        path = folder / files.config_name(at, text)
        _write_changed(path, text)  # (the same text under its own name is left as it is: only its time is new)
        try:
            now = float(self.out.clock())
            os.utime(path, (now, now))
        except (OSError, ValueError, TypeError, OverflowError):
            pass  # (the time the system gave it stands)
        try:
            with os.scandir(folder) as found:
                entries = list(itertools.islice(found, LOOKED_MOST))
        except OSError:
            return path  # nothing is removed when the folder cannot be read
        mine = []  # the plugin's own beside it (a file there that is not, by its first line, is left as it is)
        for entry in entries:
            if not entry.name.endswith(".yaml") or entry.name == path.name:
                continue
            try:
                if not entry.is_file(follow_symlinks=False):
                    continue
                stamp = entry.stat(follow_symlinks=False).st_mtime
            except OSError:
                continue
            if files.is_liminals(_first_line(Path(entry.path))):
                mine.append((stamp, entry.name))
        for _, name in sorted(mine, reverse=True)[CONFIGS_KEPT - 1:]:
            try:
                (folder / name).unlink()
            except OSError:
                continue  # (one in use, or gone already: the next start looks again)
        return path

    def launch(self, folder: str, use: Use, at: dict, key: str = "") -> Launch:
        """cn started in `folder` against the instance `at` with the model `use` names: the configuration of that
        choice written under the plugin's folder in a file of its own (`_configuration`) and given by --config, Fetch
        asked, its global folder moved there (one for each setting of Claude Code's hooks: `_global`), its metrics
        forbidden, its self-update stopped, its maker's API base a closed port of this machine, its commit trailer as
        Use… says, the key (when one is kept) in SECRET alone. Lines shown for it name only files that hold that
        choice: a later choice or start writes others."""
        deployment.check_setting("Continue launch folder", folder)
        deployment.check_setting("Continue launch profile", use)
        trouble = self.home_problem()
        if trouble:
            raise Refusal(trouble)
        have = self.installed()
        found = self._programs_in(Path(have.path)) if have is not None else None
        if found is None:
            raise Refusal(f"{TITLE} is not installed here: Install… first")
        node, entry, _ = found
        context = self._context(use, at)
        text = files.config_yaml(at, use.model, context, keyed=bool(key), tools=self._tools(use, at))
        config, glob = self._configuration(at, text), self._global(use)
        state = glob / "index" / "globalContext.json"
        _write_changed(state, files.global_context(_read(state)))
        hooks = glob / "settings.json"
        _write_changed(hooks, files.hook_settings(_read(hooks), self._hooks_on(use)))
        env = {"CONTINUE_GLOBAL_DIR": str(glob), "CONTINUE_METRICS_ENABLED": "0", "CONTINUE_CLI_AUTO_UPDATED": "true",
               "CONTINUE_API_BASE": deployment.check_setting("Continue API base", CLOSED_BASE)}
        if not self._trailer_on(use):
            env[SIGNATURE] = "1"
        if key:
            env[SECRET] = key
        argv = (str(node), str(entry), "--config", str(config), "--ask", "Fetch")
        _check_command(argv, folder)
        return Launch(argv, env=env, drop=DROP, secret=(SECRET,) if key else ())

    def open_words(self, use: Use, at: Mapping) -> str:
        return page.open_words(self._hooks_on(use))

    def _before(self, use: Use | None, at: Mapping | None) -> list[list[str]]:
        """The rows of "Before you use it"."""
        glob = self._global(use)
        rows = [page.end_of_life(), page.sends(), page.hooks(self._hooks_on(use)), page.acts(glob),
                page.own_folder(glob, self._hooks_on(use)), page.commits(self._trailer_on(use)), page.editors(),
                page.programs(), page.node()]
        if use is not None and at is not None:
            typed = _number(use.options.get("context"))
            said = server_context(at, use.model)
            rows.append(page.context(at, use.model, typed or said, typed, said))
            if server_tools(at, use.model) is not True:
                rows.append(page.tools_missing(at, use.model))
            if at.get("plain"):
                rows.append(page.plain(at))
        mine = self.yours()
        if mine:
            rows.append(page.yours(mine))
        return rows

    def _chosen(self) -> tuple[Use | None, dict | None]:
        """What it is started against and that instance's row, from what is kept and what the servers said last."""
        use = self.use_kept()
        if use is None:
            return None, None
        try:
            return use, self.serving_of(use.server)
        except ValueError:
            return use, None

    def main_more(self) -> dict:
        use, at = self._chosen()
        state = self._editor()
        before = {"title": BEFORE_TABLE, "columns": [{"title": page.WHAT}, {"title": page.SAID}],
                  "rows": self._before(use, at)}
        return {"tables": [before, self._editor_table(state, use, at)], "forms": self._editor_forms(state, use, at),
                "actions": []}

    def status(self) -> dict:
        """Its Main: the harness's (its install, Use…, Open…, Command…, the model servers), "Before you use it", its
        editor's table and forms, its facts, and Continue's end of life as its problem. Nothing is run and nothing is
        asked over the network."""
        # The base retries a failed status by probing the install. Refuse without triggering that fallback.
        if why := asking.refusal(self, "status"):
            return {"present": True, "valid": False, "why": why}
        out = super().status()
        if out.get("applies") is False or not out.get("valid", True):
            return out
        tables = [t for t in (out.get("tables") or []) if isinstance(t, dict)]
        last = [t for t in tables if t.get("title") == EDITOR_TABLE]  # below the model servers
        out["tables"] = [t for t in tables if t.get("title") != EDITOR_TABLE] + last
        out["pinned"] = f"cn {CLI_VERSION} on Node.js {NODE_VERSION}; {EXTENSION_TITLE} {EXTENSION_VERSION}"
        out["sends"] = page.SENDS
        mine = self.yours()
        if mine:
            out["yours"] = f"{mine} is on your PATH: left as it is, not used from here"
        out["editor"] = self._editor_words(self._editor())
        out["problem"] = "; ".join(p for p in (str(out.get("problem") or ""), page.PROBLEM) if p)
        return out

    def refresh(self) -> dict:
        """What is installed here, VS Code and the editor's configuration looked at again now, and what the model
        servers serve asked again at the next draw: a read, nothing is changed."""
        asking.check(self, "refresh")
        with self._rt.editor_lock:
            self._rt.editor = None
        return super().refresh()

    def api_facts(self) -> dict:
        """Report the desktop installation and current choice for the External API tab."""
        try:
            asking.check(self, "api_facts")
            have, use, state = self.installed(), self.use_kept(), self._editor()
        except Exception:  # noqa: BLE001 - what it learned is extra: its page is drawn without it
            return {}
        return {
            CN.name: {"Installed": f"{have.version} in {have.path}" if have is not None else "not installed",
                      "Started against": f"{use.server}: {use.model}" if use is not None else "nothing yet",
                      "Sends at every start": page.SENDS},
            VSCODE.name: {"VS Code": state.code or "not found on PATH",
                          EXTENSION_TITLE: state.version or "not installed",
                          "Liminal's configuration": str(state.config) if state.config_state == "liminal"
                          else "not written"},
            NODE.name: {"Node.js": f"{NODE_VERSION}, the plugin's own" if have is not None else "not installed"},
        }

    def running(self) -> list[str]:
        busy = super().running()
        with self._rt.editor_lock:
            if self._rt.extension is not None:
                busy.append(f"{EXTENSION_TITLE}'s install")
        return busy

    def detach(self) -> None:
        with self._rt.editor_lock:
            stop = self._rt.extension
        if stop is not None:
            stop.set()  # the extension's install ends as cancelled, as the page's Cancel ends it
        super().detach()

    # -- the editor ----------------------------------------------------------------------------------------------------
    def _editor(self, fresh: bool = False) -> editor.Editor:
        """What the files say of VS Code and the editor's configuration, kept EDITOR_S (`fresh`: looked at now)."""
        asking.check(self, "status")
        now = self.out.clock()
        with self._rt.editor_lock:
            kept = self._rt.editor
        if not fresh and kept is not None and 0 <= now - kept[0] < EDITOR_S:
            return kept[1]
        state = editor.look(self._env(), self.system, self.out.which, lambda path: mounts.foreign(path))
        with self._rt.editor_lock:
            self._rt.editor = (self.out.clock(), state)
        return state

    def _forget_editor(self) -> None:
        with self._rt.editor_lock:
            self._rt.editor = None

    def _usable_now(self) -> None:
        old = self.too_old()
        if old:
            raise Refusal(old)

    def _vsix(self) -> tuple[str, Source]:
        """The extension's package for VS Code here: (its target, its pin). A Refusal where none is pinned."""
        target = editor.target_of(self.system, self.arch, self.musl())
        if not target:
            raise Refusal(f"no build of {EXTENSION_TITLE} {EXTENSION_VERSION} is pinned for {self._where()}")
        size, sha256 = VSIX[target]
        return target, Source(vsix_url(target), vsix_name(target), size, sha256, VSIX_HOSTS)

    def _install_why(self, state: editor.Editor) -> str:
        """"" or why the extension's install cannot be asked now, in words (its button's note, its first refusals)."""
        trouble = self.home_problem() or state.code_problem
        if trouble:
            return trouble
        if not editor.target_of(self.system, self.arch, self.musl()):
            return f"no build of {EXTENSION_TITLE} {EXTENSION_VERSION} is pinned for {self._where()}"
        if editor.final(state.version):
            return f"{EXTENSION_TITLE} {EXTENSION_VERSION} is installed already ({state.path})"
        with self._rt.editor_lock:
            if self._rt.extension is not None:
                return f"{EXTENSION_TITLE} is being installed already: wait for that to end"
        return self.changing_words()

    def extension_install(self, accept_licence=False, log=None) -> dict:
        """Continue for VS Code 2.0.0 installed for you alone, as a job: its package for this VS Code's platform
        downloaded from Open VSX and checked against the sha256 pinned here, then installed by VS Code's own command
        (code --install-extension <the file> --force). Refused in words before its first line: VS Code's command not
        here (or another system's), no package pinned for this platform, 2.0.0 installed already, an install under
        way, and its licence not accepted yet (a Refusal naming accept_licence, asked as a second confirmation)."""
        asking.check(self, "extension_install")
        self._usable_now()
        state = self._editor(fresh=True)
        why = self._install_why(state)
        if why:
            raise Refusal(why)
        target, source = self._vsix()
        vsix = deployment.check_setting("Continue extension package", self.home / DOWNLOADS / source.name)
        if self.system == "windows" and editor.batch(state.code):
            bad = editor.cmd_unsafe(str(vsix))
            if bad:
                raise Refusal(f"{vsix} holds {bad!r}, which cmd.exe reads as its own, and VS Code's command "
                              f"({state.code}) is a batch file: the extension is not installed from there")
        stop = threading.Event()
        with self._rt.editor_lock:
            if self._rt.extension is not None:
                raise Refusal(f"{EXTENSION_TITLE} is being installed already: wait for that to end")
            self._rt.extension = stop  # (before the install's lock is looked at: the two can never pass each other)
        try:
            changing = self.changing_words()
            if changing:
                raise Refusal(changing)
            if not exactly(accept_licence):
                raise Refusal(f"the licence of {EXTENSION_TITLE} {EXTENSION_VERSION} is not accepted yet",
                              accept=ACCEPT_LICENCE)
            return self._install_extension(state, target, source, stop, log)
        finally:
            with self._rt.editor_lock:
                self._rt.extension, self._rt.editor = None, None

    def _install_extension(self, state: editor.Editor, target: str, source: Source, stop: threading.Event,
                           log) -> dict:
        say = log if callable(log) else (lambda line: None)
        asked = self.cancel_of(log)

        def cancelled() -> bool:
            return stop.is_set() or asked()

        name = f"{EXTENSION_TITLE} {EXTENSION_VERSION}"
        try:
            say(f"downloading {name}, its package for {target}, from Open VSX")
            got = self.fetch(source, log=log, cancel=cancelled)
            say(f"installing it with VS Code's command: code --install-extension {got.name} --force")
            code = self.stream([state.code, "--install-extension", str(got), "--force"], log, timeout=CODE_S,
                               cancel=cancelled)
        except Cancelled:
            kept = any((self.home / DOWNLOADS / n).is_file() for n in (source.name, source.name + download.PART))
            said = (f"cancelled: {name} was not installed"
                    + (" (what was downloaded is kept for the next try)" if kept else ""))
            say(said)
            return _answer(said, False)
        except (download.DownloadError, children.ChildError, OSError, ValueError) as e:
            said = f"{name} was not installed: {_line(e)}"
            say(said)
            return _answer(said, False)
        if code != 0:
            said = (f"VS Code's command ended with exit code {code}: {name} was not installed (its lines are in the "
                    "panel; the package downloaded is kept for the next try)")
            say(said)
            return _answer(said, False)
        lines = self._forget(got, got.name)
        now = self._editor(fresh=True)
        if editor.final(now.version):
            said = f"{name} installed in VS Code ({now.path})"
        else:
            said = (f"VS Code's command says {name} is installed, and it is not found in {now.extensions}, where this "
                    "plugin looks (a portable VS Code, or one given --extensions-dir, keeps its extensions elsewhere)")
        say(said)
        return _answer(said, True, lines)

    def extension_remove(self, accept_removal=False) -> dict:
        """Continue removed from VS Code by VS Code's own command (code --uninstall-extension Continue.continue), asked
        twice; your ~/.continue stays. Refused in words: VS Code's command not here (or another system's), Continue
        not installed in VS Code, its install under way, and the removal not accepted yet (a Refusal naming
        accept_removal)."""
        asking.check(self, "extension_remove")
        self._usable_now()
        state = self._editor(fresh=True)
        if state.code_problem:
            raise Refusal(state.code_problem)
        if not state.version:
            raise Refusal("Continue is not installed in VS Code here: there is nothing to remove")
        with self._rt.editor_lock:
            if self._rt.extension is not None:
                raise Refusal(f"{EXTENSION_TITLE} is being installed: wait for that to end")
        if not exactly(accept_removal):
            raise Refusal(f"Continue {state.version} is removed from VS Code only once that is accepted",
                          accept=ACCEPT_REMOVAL)
        lines: list[str] = []
        try:
            code = self.stream([state.code, "--uninstall-extension", EXTENSION], lines.append, timeout=CODE_S,
                               cancel=lambda: False)
        except (children.ChildError, OSError, ValueError) as e:
            return _answer(f"Continue was not removed from VS Code: {_line(e)}", False, lines)
        finally:
            self._forget_editor()
        if code != 0:
            return _answer(f"VS Code's command ended with exit code {code}: Continue was not removed", False, lines)
        now = self._editor(fresh=True)
        if now.version:
            return _answer(f"VS Code's command ended, and Continue {now.version} is still in {now.path}", False, lines)
        return _answer("Continue removed from VS Code; your ~/.continue stays", True, lines)

    def _editor_use(self) -> tuple[Use, dict]:
        """What the editor's configuration is written for: the choice kept and its instance now. Refusals in words."""
        use = self.use_kept()
        if use is None:
            raise Refusal(CHOOSE)
        if self.app is None:
            raise Refusal(NO_APP)
        at = self.serving_of(use.server, fresh=True)
        if at is None:
            raise Refusal(f"{use.server} is not offered now (its plugin is off, or the instance was removed): Use… "
                          "chooses another")
        unfit = self.fits(at)
        if unfit:
            raise Refusal(unfit)
        return use, at

    @staticmethod
    def _key_words(at: Mapping) -> str:
        if not str(at.get("key") or "").strip():
            return ""
        return (f"{page.server_words(at)} has a key: the editor reads none from the environment, and this plugin "
                "writes none into a file: use cn, or an instance without a key")

    def editor_config(self, what) -> dict:
        """Liminal's configuration for Continue's VS Code extension written ("write": a whole configuration for what
        it is started against, in ~/.continue/configs/liminal.yaml, which the extension offers in its configuration
        picker) or deleted ("remove"); nothing else of Continue's is touched. Refused in words: nothing chosen, a
        server with a key, ~/.continue on another system's drive, and a file there that is not Liminal's."""
        asking.check(self, "editor_config")
        self._usable_now()
        word = str(what if what is not None else "").strip().lower()
        if word not in ("write", "remove"):
            raise Refusal(f"what is write or remove, not {str(what)[:40]!r}")
        state = self._editor(fresh=True)
        if state.home_problem:
            raise Refusal(state.home_problem)
        if word == "remove":
            return self._remove_config(state)
        use, at = self._editor_use()
        keyed = self._key_words(at)
        if keyed:
            raise Refusal(keyed)
        if state.config_state == "foreign":
            raise Refusal(f"{state.config} is not Liminal's: it is left as it is")
        context = self._context(use, at)
        text = files.config_yaml(at, use.model, context, keyed=False, tools=self._tools(use, at), editor=True)
        deployment.check_setting("Continue editor write", state.config)
        try:
            _write_whole(state.config, text)
        finally:
            self._forget_editor()
        name = f"Liminal: {page.server_words(at)} {use.model}"
        return _answer(f"{state.config} written: Continue's VS Code extension offers it as {name} in its "
                       "configuration picker", True, [f"its context: {context:,} tokens",
                                                      "your own config.yaml and every other file there are as they "
                                                      "were"])

    def _remove_config(self, state: editor.Editor) -> dict:
        now, _ = editor.config_state(state.config)  # looked at again just before
        if now == "absent":
            raise Refusal(f"{state.config} is not there: there is nothing to remove")
        if now != "liminal":
            raise Refusal(f"{state.config} is not Liminal's: it is left as it is")
        deployment.check_setting("Continue editor removal", state.config)
        try:
            state.config.unlink()
        finally:
            self._forget_editor()
        return _answer(f"{state.config} deleted; nothing else under {state.home} was touched")

    # -- what its page draws of the editor -----------------------------------------------------------------------------
    def _editor_words(self, state: editor.Editor) -> str:
        code = f"{state.code} (not used from here)" if state.code and state.code_problem else state.code or "not found"
        ext = state.version or "not installed"
        config = {"liminal": "written", "foreign": "a file there is not Liminal's", "absent": "not written"}
        return f"VS Code {code}; {EXTENSION_TITLE} {ext}; Liminal's configuration {config[state.config_state]}"

    def _write_why(self, state: editor.Editor, use: Use | None, at: Mapping | None) -> str:
        if state.home_problem:
            return state.home_problem
        if use is None:
            return CHOOSE
        if at is None:
            return f"{use.server} is not offered now: Use… chooses another"
        unfit = self.fits(at) or self._key_words(at)
        if unfit:
            return unfit
        if state.config_state == "foreign":
            return f"{state.config} is not Liminal's: it is left as it is"
        if server_context(at, use.model) is None and _number(use.options.get("context")) is None:
            return f"{page.server_words(at)} does not say {use.model}'s context: give it under Use… (Context)"
        return ""

    def _editor_table(self, state: editor.Editor, use: Use | None, at: Mapping | None) -> dict:
        code = state.code_problem or state.code
        if state.version:
            ext = (f"{state.version} in {state.path}" if editor.final(state.version) else
                   f"{state.version} in {state.path}: not the final {EXTENSION_VERSION}, which Install… puts in its "
                   "place")
        else:
            ext = f"not installed in {state.extensions}"
        config = {"liminal": f"{state.config}: {state.config_name}",
                  "foreign": f"{state.config} is there and is not Liminal's: left as it is",
                  "absent": f"not written ({state.config})"}[state.config_state]
        install = self._install_why(state)
        title = (f"Replace {state.version} with {EXTENSION_VERSION}…" if state.version and not install
                 else f"Install {EXTENSION_TITLE}…")
        remove = state.code_problem or ("" if state.version else "Continue is not installed in VS Code here")
        forget = {"absent": f"{state.config} is not there", "foreign": f"{state.config} is not Liminal's",
                  "liminal": ""}[state.config_state]
        actions = [_button("continue-extension", title, why=install),
                   _button("continue-extension-remove", "Remove it from VS Code…", why=remove),
                   _button("continue-editor-write", "Write Liminal's configuration…", {"what": "write"},
                                why=self._write_why(state, use, at)),
                   _button("continue-editor-remove", "Remove Liminal's configuration…", {"what": "remove"},
                                why=forget or state.home_problem)]
        return {"title": EDITOR_TABLE, "columns": [{"title": page.WHAT}, {"title": "State"}],
                "rows": [["VS Code", code], [EXTENSION_TITLE, ext], ["Liminal's configuration", config]],
                "note": (f"Looked at by their files alone (VS Code's command on PATH, its extensions folder, "
                         f"{state.config.parent}), again at most every {EDITOR_S:g} s while this page is shown and on "
                         "Read again. The extension and this file are the editor's; cn uses neither."),
                "actions": actions}

    def _editor_forms(self, state: editor.Editor, use: Use | None, at: Mapping | None) -> list[dict]:
        forms = []
        target = editor.target_of(self.system, self.arch, self.musl())
        if target:
            size, _ = VSIX[target]
            words = page.extension_words(f"about {size_words(size)}", target,
                                         "checked against the sha256 pinned in this plugin")
            forms.append({"id": "continue-extension", "hook": "extension_install", "job": True, "submit": "Review",
                          "title": f"Install {EXTENSION_TITLE} {EXTENSION_VERSION}",
                          "note": "Requires a Liminal desktop admin. VS Code installs it for this user alone.",
                          "fields": [{"name": ACCEPT_LICENCE, "type": "accept",
                                      "title": f"Accept {EXTENSION_TITLE}'s licence?", "yes": "Accept and install",
                                      "words": f"{EXTENSION_LICENCE} Accepted, {EXTENSION_TITLE} {EXTENSION_VERSION} "
                                               "is installed now."}],
                          "confirm": {"title": f"Install {EXTENSION_TITLE} {EXTENSION_VERSION}?", "words": words,
                                      "yes": "Install"}})
        version = state.version or EXTENSION_VERSION
        forms.append({"id": "continue-extension-remove", "hook": "extension_remove",
                      "title": "Remove Continue from VS Code",
                      "fields": [{"name": ACCEPT_REMOVAL, "type": "accept",
                                  "title": f"Remove Continue {version} from VS Code?", "yes": "Remove",
                                  "words": "VS Code deletes its files: only an install brings it back."}],
                      "confirm": {"title": "Remove Continue from VS Code?", "words": page.remove_words(version),
                                  "yes": "Remove", "danger": True}})
        server = page.server_words(at) if at is not None else (use.server if use is not None else "a model server")
        name = f"Liminal: {server} {use.model if use is not None else ''}".rstrip()
        folder = str(state.home)
        forms.append({"id": "continue-editor-write", "hook": "editor_config", "submit": "Review",
                      "title": "Write Liminal's configuration for the editor",
                      "fields": [{"name": "what", "label": "What", "type": "fixed", "value": "write"}],
                      "confirm": {"title": "Write Liminal's configuration for the editor?",
                                  "words": page.write_words(str(state.config), name, folder), "yes": "Write it"}})
        forms.append({"id": "continue-editor-remove", "hook": "editor_config",
                      "title": "Remove Liminal's configuration for the editor",
                      "fields": [{"name": "what", "label": "What", "type": "fixed", "value": "remove"}],
                      "confirm": {"title": "Remove Liminal's configuration for the editor?",
                                  "words": page.forget_words(str(state.config), folder), "yes": "Remove",
                                  "danger": True}})
        return forms


MACHINE = ContinuePlugin()

__all__ = ["MACHINE", "ContinuePlugin", "Refusal", "LIBS_FLOOR", "__version__"]
