"""VS Code and Continue's editor configuration, looked at by their files alone (nothing is run to look).

- VS Code's command: `code` on PATH. Under Linux one of another system's drive (WSL's view of Windows' C:) is Windows'
  own, and one under ~/.vscode-server is VS Code's remote server for a window of Windows': the extension is installed
  from the Windows platform then, never from here.
- The extension: a folder continue.continue-<version>[-<platform>] with its package.json in VS Code's extensions
  folder (VSCODE_EXTENSIONS, else ~/.vscode/extensions, as VS Code's own page says), one that VS Code has marked
  obsolete (its .obsolete file: removed, not deleted yet) left out. The folder's usual name is VS Code's, not stated
  on its pages.
- The editor's configuration of Liminal's: ~/.continue/configs/liminal.yaml, read by Continue's VS Code extension
  (1.2.22 and newer) in its configuration picker and never by cn. A file there whose first line does not say it is
  Liminal's is left as it is.
- The extension's package for this VS Code's platform (its target): win32-x64, win32-arm64, linux-x64, linux-arm64,
  linux-armhf, alpine-x64 on a musl x64 Linux; none pinned for another.

VS Code's command is a batch file on Windows (code.cmd), whose words cmd.exe reads again: a package's path holding a
character cmd.exe takes for its own is refused rather than handed to it.
"""
from __future__ import annotations

import itertools
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Mapping

from liminal_libs import deployment

from . import files
from .constants import EXTENSION_VERSION, VSIX

EXTENSION_FOLDER = re.compile(r"^continue\.continue-(\d+(?:\.\d+){1,3})(?:-[a-z0-9-]+)?$", re.I)
MANIFEST_MOST = 4 << 20  # bytes of a package.json read at the most
LOOKED_MOST = 4000  # entries of the extensions folder looked at, at the most
CMD_SPECIAL = set('%^&|<>!"\r\n')  # what cmd.exe reads as its own in a batch file's words
CONFIG_NAME = "liminal.yaml"


@dataclass(frozen=True)
class Editor:
    """What the files say of VS Code and Continue here: `code`, VS Code's command found on PATH ("": none) and
    `code_problem`, why it is not used from here ("": it is); `extensions`, its extensions folder; `version` and
    `path` of the Continue extension installed there ("": none); `config`, the editor's configuration file of
    Liminal's, with `config_state` ("absent", "liminal" or "foreign": another's) and `config_name` (its name: line);
    `home`, ~/.continue, and `home_problem`, why it is not written from here ("": it is)."""

    code: str
    code_problem: str
    extensions: Path
    version: str
    path: str
    config: Path
    config_state: str
    config_name: str
    home: Path
    home_problem: str


def user_home(env: Mapping[str, str], system: str) -> Path:
    """The user's home folder as `env` says it (USERPROFILE on Windows, HOME on Linux), else Python's word."""
    value = env.get("USERPROFILE" if system == "windows" else "HOME", "")
    named = str(deployment.check_setting("Continue user home", value) or "").strip()
    return deployment.check_setting("Continue user folder", Path(named) if named else Path.home())


def extensions_folder(env: Mapping[str, str], home: Path) -> Path:
    """VS Code's extensions folder: VSCODE_EXTENSIONS when it is set, else ~/.vscode/extensions."""
    named = str(deployment.check_setting("VS Code extensions setting", env.get("VSCODE_EXTENSIONS", "")) or "").strip()
    return Path(named).expanduser() if named else home / ".vscode" / "extensions"


def code_problem(path: str, system: str, foreign: Callable[[str], bool]) -> str:
    """"" or why VS Code's command found at `path` is not used from here, in words."""
    deployment.check_setting("VS Code program", path)
    if not path:
        return "VS Code's command (code) is not on PATH here"
    if system == "linux":
        if "/.vscode-server/" in path.replace("\\", "/"):
            return (f"the code found here is VS Code's remote server for a window of Windows' ({path}): Continue runs "
                    "on that window's own side, so it is installed from the Windows platform")
        try:
            theirs = bool(foreign(path))
        except Exception:  # noqa: BLE001 - a path that cannot be judged is this system's
            theirs = False
        if theirs:
            return f"the code found here is Windows' ({path}): its extensions are installed from the Windows platform"
    return ""


def _json(path: Path, most: int = MANIFEST_MOST):
    """A small JSON file's value; None when it is not there, too large or not JSON."""
    try:
        if path.stat().st_size > most:
            return None
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None


def _numbers(version: str) -> tuple[int, ...]:
    return tuple(int(x) for x in re.findall(r"\d+", version)[:4])


def find_extension(folder: Path) -> tuple[str, str]:
    """The Continue extension installed in `folder`: (its version, its folder), the newest of those VS Code has not
    marked obsolete; ("", "") for none."""
    deployment.check_setting("VS Code extensions folder", folder)
    try:
        with os.scandir(folder) as found:
            entries = sorted(itertools.islice(found, LOOKED_MOST), key=lambda e: e.name)
    except OSError:
        return "", ""
    gone = _json(folder / ".obsolete")
    gone = {str(k).lower() for k, v in gone.items() if v} if isinstance(gone, dict) else set()
    best: tuple[tuple[int, ...], str, str] | None = None
    for entry in entries:
        if not EXTENSION_FOLDER.match(entry.name) or entry.name.lower() in gone:
            continue
        try:
            if not entry.is_dir():
                continue
        except OSError:
            continue
        manifest = _json(Path(entry.path) / "package.json")
        if not isinstance(manifest, dict):
            continue
        if str(manifest.get("publisher", "")).lower() != "continue" or str(manifest.get("name", "")) != "continue":
            continue
        version = str(manifest.get("version") or "").strip()
        if not version:
            continue
        key = (_numbers(version), version, entry.path)
        if best is None or key[0] > best[0]:
            best = key
    return (best[1], best[2]) if best is not None else ("", "")


def config_state(path: Path) -> tuple[str, str]:
    """The editor's configuration file: ("absent", ""), ("liminal", its name: line's value) or ("foreign", "")."""
    deployment.check_setting("Continue editor profile", path)
    try:
        with open(path, encoding="utf-8-sig") as f:
            first = f.readline()
            second = f.readline()
    except FileNotFoundError:
        return "absent", ""
    except (OSError, UnicodeError):
        return "foreign", ""
    if not files.is_liminals(first):
        return "foreign", ""
    name = second.strip()
    if name.startswith("name:"):
        try:
            name = str(json.loads(name[5:].strip()))
        except ValueError:
            name = name[5:].strip()
    return "liminal", name


def look(env: Mapping[str, str], system: str, which: Callable, foreign: Callable[[str], bool]) -> Editor:
    """What the files say now (Editor): nothing is run and nothing is asked over the network."""
    home = user_home(env, system)
    deployment.check_setting("VS Code search path", env.get("PATH", ""))
    try:
        code = str(which("code") or "")
    except Exception:  # noqa: BLE001 - a PATH that cannot be read finds nothing
        code = ""
    extensions = extensions_folder(env, home)
    version, path = find_extension(extensions)
    continue_home = deployment.check_setting("Continue editor folder", home / ".continue")
    config = continue_home / "configs" / CONFIG_NAME
    state, name = config_state(config)
    try:
        theirs = bool(foreign(str(continue_home)))
    except Exception:  # noqa: BLE001 - a path that cannot be judged is this system's
        theirs = False
    problem = f"{continue_home} is on another system's drive: it is that system's to write" if theirs else ""
    return Editor(code, code_problem(code, system, foreign), extensions, version, path, config, state, name,
                  continue_home, problem)


def target_of(system: str, machine: str, musl: bool) -> str:
    """The extension's package for VS Code here ("": none pinned)."""
    if system == "windows":
        found = {"x64": "win32-x64", "arm64": "win32-arm64"}.get(machine, "")
    elif musl:
        found = "alpine-x64" if machine == "x64" else ""
    else:
        found = {"x64": "linux-x64", "arm64": "linux-arm64", "armhf": "linux-armhf"}.get(machine, "")
    return found if found in VSIX else ""


def cmd_unsafe(word: str) -> str:
    """"" or the first character of `word` that cmd.exe would read as its own in a batch file's words."""
    return next((c for c in word if c in CMD_SPECIAL or ord(c) < 32), "")


def batch(path: str) -> bool:
    """Whether VS Code's command at `path` is a batch file (code.cmd on Windows)."""
    return path.lower().endswith((".cmd", ".bat"))


def final(version: str) -> bool:
    """Whether an installed version is the final build pinned here."""
    return version == EXTENSION_VERSION
