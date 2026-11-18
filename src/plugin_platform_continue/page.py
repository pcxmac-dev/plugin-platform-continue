"""What the Continue plugin says on its page: its line, its problem, "Before you use it", the words appended to Open…'s
confirmation and those of its own forms. Constants and pure functions: nothing is read, run or asked here.

Continue is end of life (its repository read-only since 2026-06-04, its last commit of 2026-07-21; DECISIONS A.3 and
A-revisions 5): that is said in its `about`, as its `problem`, first in "Before you use it" and in every install's
confirmation. What cn sends by itself at every start has no switch (its source, version.ts at the commit 1.5.47 was
built from: the address is a literal, not CONTINUE_API_BASE): that is said before each start.
"""
from __future__ import annotations

from typing import Mapping

from .constants import (CLI_PUBLISHED, CLI_VERSION, EXTENSION_LICENCE, EXTENSION_PRERELEASE, EXTENSION_PUBLISHED,
                        EXTENSION_VERSION, NODE_END, NODE_VERSION, VERSION_HOST)

ABOUT = ("Continue's command-line agent and VS Code extension, end of life: its final builds, started against a local "
         "model server")
PROBLEM = "Continue is end of life: these are its final builds, and no fix, security fixes included, will come."
LICENCE = ("Apache-2.0 (Continue Dev, Inc.); Node.js: MIT and the licences of what it bundles. Continue is end of "
           "life: this is its final build, and no fix will come.")
SENDS = (f"its version request to {VERSION_HOST} (cn/info), with a SHA-256 of this machine's id, at every start of "
         "cn; it has no switch")
WHAT, SAID = "What", "Said"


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
        "started here: its metrics are forbidden (CONTINUE_METRICS_ENABLED=0), its self-update is off twice "
        "(autoUpdateCli false, CONTINUE_CLI_AUTO_UPDATED), it is given its configuration (--config), so it asks for "
        "none, and the base of its other calls to its maker (CONTINUE_API_BASE) is a closed port of this machine, so "
        "a secret it cannot find is never asked of its maker by name.")]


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


def acts(home: str) -> list[str]:
    return ["It acts as you", (
        "Its tools run with your rights. In its normal mode Edit, MultiEdit, Write and Bash ask each time (on Windows "
        "Bash is powershell.exe with -ExecutionPolicy Bypass), and from here Fetch asks too: out of the box it fetches "
        "any address without asking, the one tool allowed so that reaches other hosts (Read, List, Search and a few "
        "more run without asking). Shift+Tab switches to plan mode, where Bash and Fetch run without asking, and to "
        "auto mode, where every tool does. Continue + don't ask again is kept in "
        f"{home}/config/continue/global/permissions.yaml.")]


def own_folder(home: str) -> list[str]:
    return ["Its own folder", (
        f"Started from here cn keeps its sessions, logs and development data in {home}/config/continue/global, not in "
        "your ~/.continue. It also reads the opened folder's .env into its environment, for every variable not set "
        "already: keep none there that names another model server or key.")]


def commits() -> list[str]:
    return ["Commits", "A commit cn makes carries Generated with Continue and a Co-Authored-By: Continue trailer."]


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
    server's, with both numbers."""
    server = server_words(at)
    if used is None:
        return ["The context", (f"{server} does not say {model}'s context: Open… is refused until you give it under "
                                "Use… (Context).")]
    whose = "yours, under Use…" if typed is not None else f"{server}'s word"
    words = (f"cn keeps the conversation within {used:,} tokens ({whose}), a budget of its own that it never sends: "
             "what the server holds for the model is the server's own setting.")
    if typed is not None and said is not None and typed > said:
        words += (f" You gave {typed:,} tokens, and {server} says {said:,} for {model}: cn keeps more of the "
                  "conversation than the server holds, and the server cuts what does not fit.")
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
            "replacing another version of it there. It is the final build of an end-of-life product: no fix will "
            "come; its maker says telemetry was removed from it. VS Code does not update an extension installed from "
            f"a file by itself. Its progress shows in the panel below; Cancel stops it. Its licence, first: "
            f"{EXTENSION_LICENCE} You are asked to accept it next.")


def remove_words(version: str) -> str:
    return (f"VS Code's own command removes Continue {version} (code --uninstall-extension Continue.continue). Your "
            "~/.continue stays. You are asked a second time.")


def write_words(path: str, name: str, folder: str) -> str:
    return (f"{path} is written: a whole configuration named {name}, for Continue's VS Code extension to pick in its "
            f"configuration picker. Your own config.yaml and every other file under {folder} are not touched. The "
            "editor has no other way to be told: it takes no switch and reads no environment. Remove… deletes it.")


def forget_words(path: str, folder: str) -> str:
    return f"{path} is deleted; nothing else under {folder} is touched."
