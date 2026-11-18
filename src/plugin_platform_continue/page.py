"""What the Continue plugin says on its page: its line, its problem, "Before you use it", the words appended to Open…'s
confirmation and those of its own forms. Constants and pure functions: nothing is read, run or asked here.

Continue is end of life (its repository read-only since 2026-06-04, its last commit of 2026-07-21; DECISIONS A.3 and
A-revisions 5): that is said in its `about`, as its `problem`, first in "Before you use it" and in every install's
confirmation. What cn sends by itself at every start has no switch (its source, version.ts at the commit 1.5.47 was
built from: the address is a literal, not CONTINUE_API_BASE): that is said before each start. The licence asked before
the install names what npm brings with the CLI for this platform too (`licence`).
"""
from __future__ import annotations

from pathlib import Path
from typing import Mapping

from .constants import (CLI_PUBLISHED, CLI_VERSION, EXTENSION_LICENCE, EXTENSION_PRERELEASE, EXTENSION_PUBLISHED,
                        EXTENSION_VERSION, NODE_END, NODE_VERSION, SIGNATURE, VERSION_HOST)

ABOUT = ("Continue's command-line agent and VS Code extension, end of life: its final builds, started against a local "
         "model server")
PROBLEM = "Continue is end of life: these are its final builds, and no fix, security fixes included, will come."
SENDS = (f"its version request to {VERSION_HOST} (cn/info), with a SHA-256 of this machine's id, at every start of "
         "cn; it has no switch")
WHAT, SAID = "What", "Said"
# The licences of what npm brings with the CLI, as the npm registry names them for the versions its four dependency
# ranges gave on 2026-11-16 (npm resolves them on the day of the install): eight packages under MIT, fzf under
# BSD-3-Clause, argparse under Python-2.0; and sharp's image library where npm brings one for this platform (none on
# Windows arm64; a musl Linux gets no install)
BROUGHT = ("what npm brings with the CLI, as the npm registry named them on 2026-11-16 (npm resolves them on the day): "
           "MIT (eight packages), BSD-3-Clause (fzf), Python-2.0 (argparse)")
SHARP = {
    ("windows", "x64"): ("sharp's image library for Windows x64 (@img/sharp-win32-x64): Apache-2.0 and "
                         "LGPL-3.0-or-later, the libvips inside it"),
    ("linux", "x64"): ("sharp's image library for Linux x64: Apache-2.0 (@img/sharp-linux-x64) and LGPL-3.0-or-later "
                       "(its libvips, @img/sharp-libvips-linux-x64)"),
    ("linux", "arm64"): ("sharp's image library for Linux arm64: Apache-2.0 (@img/sharp-linux-arm64) and "
                         "LGPL-3.0-or-later (its libvips, @img/sharp-libvips-linux-arm64)"),
}
# what a server does with a request longer than its context, by its plugin's `native` (read in each server's source at
# its plugin's pin: Ollama 0.40.16's server/prompt.go, chatPrompt; vLLM 0.33.0's entrypoints/serve/utils/api_utils.py,
# get_max_tokens; llama.cpp b12359's tools/server/server-context.cpp)
PAST_CONTEXT = {
    "ollama": "Ollama leaves out the oldest messages that do not fit, without a word",
    "vllm": "vLLM refuses each request with an error",
    "llamacpp": "llama.cpp's server refuses each request with an error",
}
PAST_OTHER = ("what the server does then is its own (Ollama leaves out the oldest messages; vLLM and llama.cpp's "
              "server refuse each request)")


def licence(system: str, machine: str) -> str:
    """The licences the install brings to `system` on `machine` (x64, arm64), said first and accepted next:
    Continue's, Node.js's, and those of the packages npm brings with the CLI there."""
    sharp = SHARP.get((system, machine))
    return (f"Apache-2.0 (Continue Dev, Inc.); Node.js: MIT and the licences of what it bundles; {BROUGHT}"
            f"{f'; {sharp}' if sharp else ''}. Continue is end of life: this is its final build, and no fix will "
            "come.")


def server_words(at: Mapping) -> str:
    """A model server in words: "{its plugin's title} / {instance}"."""
    return f"{at.get('plugin_title') or at.get('plugin') or 'a model server'} / {at.get('name') or '?'}"


def end_of_life() -> list[str]:
    return ["End of life", (
        "Continue is finished: its maker joined Cursor, the repository is read-only and its last commit is of "
        f"2026-07-21. These are its final builds (cn {CLI_VERSION} of {CLI_PUBLISHED}, the VS Code extension "
        f"{EXTENSION_VERSION} of {EXTENSION_PUBLISHED}): no fix, security fixes included, will come. Its sign-in and "
        "hub are gone: it works from local files only.")]


def sends() -> list[str]:
    return ["What cn sends at every start", (
        f"Each time it starts, cn asks {VERSION_HOST} (cn/info) for its newest version and sends an id with the "
        "request: a SHA-256 of this machine's MachineGuid (on Linux, of its machine-id). It has no switch: its address "
        "is written into cn itself, so only blocking that host stops it. Nothing else goes to its maker from what is "
        "started here: its metrics are forbidden (CONTINUE_METRICS_ENABLED=0), its automatic self-update is off twice "
        "(autoUpdateCli false, CONTINUE_CLI_AUTO_UPDATED), it is given its configuration (--config), so it asks for "
        "none, and the base of its other calls to its maker (CONTINUE_API_BASE) is a closed port of this machine, so "
        "a secret it cannot find is never asked of its maker by name. Its /update command is yours to run: Run update "
        "there installs the newest cn with the npm on your PATH and your own npm settings, into that npm's global "
        "folder, never into this plugin's copy, which it then starts again.")]


def hooks(on: bool) -> list[str]:
    also = ("It also loads the folder's .claude/skills and reads its AGENTS.md (else AGENT.md, CLAUDE.md or "
            "CODEX.md).")
    if on:
        return ["Claude Code's hooks", (
            "On (under Use…): cn runs the hooks of ~/.claude/settings.json and of the folder's .claude and .continue "
            "settings files (settings.json, settings.local.json) beside its own: the shell commands and the web "
            f"requests they name run without asking. {also}")]
    return ["Claude Code's hooks", (
        "Off (under Use…, the default): its own settings file in this plugin's folder says disableAllHooks, so cn "
        "runs none of the hooks of ~/.claude/settings.json or of the folder's .claude and .continue settings files; "
        f"out of the box it runs them all, without asking. {also}")]


def acts(glob: Path) -> list[str]:
    """`glob`: cn's global folder for the choice made (CONTINUE_GLOBAL_DIR)."""
    return ["It acts as you", (
        "Its tools run with your rights. In its normal mode Edit, MultiEdit, Write and Bash ask each time (on Windows "
        "Bash is powershell.exe with -ExecutionPolicy Bypass), and from here Fetch asks too: out of the box it fetches "
        "any address without asking, the one tool allowed so that reaches other hosts (Read, List, Search and a few "
        "more run without asking). Shift+Tab switches to plan mode, where Bash and Fetch run without asking, and to "
        "auto mode, where every tool does. Continue + don't ask again is kept in "
        f"{Path(glob) / 'permissions.yaml'}.")]


def own_folder(glob: Path, hooks_on: bool) -> list[str]:
    """`glob`: cn's global folder for the choice made, one for each setting of Claude Code's hooks."""
    apart = (" With Claude Code's hooks on it has this global folder of its own, apart from the one it has with them "
             "off, so that lines shown for either setting never start it with the other." if hooks_on else
             " With Claude Code's hooks on (Use…) it has another global folder beside this one, so that lines shown "
             "for either setting never start it with the other.")
    return ["Its own folder", (
        f"Started from here cn keeps its sessions, logs and development data in {Path(glob)}, not in your ~/.continue."
        f"{apart} It also reads the opened folder's .env into its environment, for every variable not set already: "
        "keep none there that names another model server or key.")]


def commits(on: bool) -> list[str]:
    """`on`: cn asks the model for its commit trailer (Use…'s Commit trailer, its own way by default)."""
    if on:
        return ["Commits", (
            "cn asks the model to end each commit message it writes with Generated with Continue and a Co-Authored-By: "
            f"Continue <noreply@continue.dev> trailer. Commit trailer under Use… turns that off ({SIGNATURE}); one "
            "of your own is not read from here, since every CONTINUE_* name is left out of cn's environment.")]
    return ["Commits", (
        f"Off (under Use…, Commit trailer): {SIGNATURE} is set for it, so cn does not ask the model to end the commit "
        "messages it writes with Continue's trailer (Generated with Continue, Co-Authored-By: Continue).")]


def editors() -> list[str]:
    return ["The editors", (
        f"VS Code: the final extension, {EXTENSION_VERSION}, installed from the Editor extension table below from its "
        f"package file, which VS Code does not update by itself (a pre-release {EXTENSION_PRERELEASE} exists). "
        "JetBrains: left out: its last build (1.0.67) predates the telemetry removal and its maker points to cn "
        "instead.")]


def programs() -> list[str]:
    return ["Programs it starts by itself", (
        "Beside the shell its Bash tool runs, cn starts REG.exe (on Windows) or sh (on Linux) at every start to read "
        "the machine's id, git, git-ai --version and rg --version to see whether they are there (its Search tool is "
        "offered only with ripgrep), and npm --version under /info.")]


def node() -> list[str]:
    return ["Node.js", (
        f"This copy runs on a Node.js {NODE_VERSION} of its own, never on your PATH: the newest of its line and a "
        f"security release, though Node.js 20 itself reached its end of life on {NODE_END}.")]


def plain(at: Mapping) -> list[str]:
    return ["Plain http", f"{server_words(at)} is asked over plain http on another machine: prompts and code can be "
                          "read on the way."]


def tools_missing(at: Mapping, model: str) -> list[str]:
    return ["The model's tools", (
        f"{model} is not listed as calling tools on {server_words(at)}: cn's agent edits files and runs commands "
        "through its tools, and without them it can only answer (vLLM's server needs --enable-auto-tool-choice and a "
        "--tool-call-parser: its plugin's settings).")]


def context(at: Mapping, model: str, used: int | None, typed: int | None, said: int | None) -> list[str]:
    """The context row: what cn is given, whose word it is, and (A-revisions M6) a typed one larger than the
    server's, with both numbers and what that server does with a request past its context."""
    server = server_words(at)
    if used is None:
        return ["The context", (f"{server} does not say {model}'s context: Open… is refused until you give it under "
                                "Use… (Context).")]
    whose = "yours, under Use…" if typed is not None else f"{server}'s word"
    words = (f"cn keeps the conversation within {used:,} tokens ({whose}), a budget of its own that it never sends: "
             "what the server holds for the model is the server's own setting.")
    if typed is not None and said is not None and typed > said:
        past = PAST_CONTEXT.get(str(at.get("native") or ""), PAST_OTHER)
        words += (f" You gave {typed:,} tokens, and {server} says {said:,} for {model}: cn keeps more of the "
                  f"conversation than the server holds, and once what cn sends is longer than that, {past}. Give a "
                  f"Context no larger than {said:,} under Use….")
    return ["The context", words]


def yours(path: str) -> list[str]:
    return ["A cn of yours", (
        f"{path} is on your PATH: left as it is, never run from here (it updates itself through npm unless its "
        "autoUpdateCli is false). This copy keeps its own program, configuration and global folder.")]


def open_words(hooks_on: bool) -> str:
    """What Open… says before each start, after the base's words."""
    hooked = ("It runs the hooks of your Claude Code settings (~/.claude/settings.json) and of the folder's .claude "
              "and .continue settings files." if hooks_on else
              "The hooks of your Claude Code settings and of the folder's .claude are off (Use…).")
    return (f" Continue is end of life: no fix will come. Each time it starts, cn asks {VERSION_HOST} for its newest "
            f"version and sends a hashed id of this machine with the request: it has no switch. {hooked} In its "
            "normal mode its tools ask before an edit, a shell command and a fetch; Shift+Tab switches to modes where "
            "they do not.")


def extension_words(size: str, target: str, checked: str) -> str:
    return (f"Continue for VS Code {EXTENSION_VERSION}, its package for {target} ({size}), is downloaded from Open VSX "
            f"(the Eclipse Foundation's registry: the same file the Visual Studio Marketplace serves) and {checked}; "
            "then VS Code's own command installs it for you alone (code --install-extension <the file> --force), "
            "replacing another version of it there. VS Code itself then asks its gallery (the Visual Studio "
            "Marketplace, for Microsoft's VS Code) for the extension's details, as it does after any install from a "
            "file. It is the final build of an end-of-life product: no fix will come; its maker says telemetry was "
            "removed from it. VS Code does not update an extension installed from a file by itself. Its progress "
            f"shows in the panel below; Cancel stops it. Its licence, first: {EXTENSION_LICENCE} You are asked to "
            "accept it next.")


def remove_words(version: str) -> str:
    return (f"VS Code's own command removes Continue {version} (code --uninstall-extension Continue.continue). Your "
            "~/.continue stays. You are asked a second time.")


def write_words(path: str, name: str, folder: str) -> str:
    return (f"{path} is written: a whole configuration named {name}, for Continue's VS Code extension to pick in its "
            f"configuration picker. Your own config.yaml and every other file under {folder} are not touched. The "
            "editor has no other way to be told: it takes no switch and reads no environment. Remove… deletes it.")


def forget_words(path: str, folder: str) -> str:
    return f"{path} is deleted; nothing else under {folder} is touched."
