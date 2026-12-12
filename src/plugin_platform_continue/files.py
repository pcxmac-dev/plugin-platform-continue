"""The files the plugin writes for Continue, as text: pure functions, nothing read or written here.

- `config_yaml`: the configuration cn is started with (--config), one file for each choice under Use… in the plugin's
  own folder, named by its server and the start of its text's sha256 (`config_name`), so the lines shown for one
  choice always start cn with that one; the same text, named for the editor, is the one file the plugin writes among
  Continue's own (~/.continue/configs/liminal.yaml, on Write..., confirmed: the editor takes no switch and reads no
  environment). One model: the model server's instance and the model chosen under Use.... Ollama is told as
  `provider: ollama` (cn adds /v1 itself and speaks Ollama's OpenAI-compatible path; the editor speaks Ollama's own
  API at that base); llama.cpp's server, vLLM and any other as `provider: openai` at the instance's /v1 address, the
  one way that is the same in cn and in the editor. Every scalar is written as a JSON string, which YAML reads as its
  own double-quoted one: no YAML library is needed, and nothing typed can break out of its line.
- `global_context`: cn's global state file with its self-update off (autoUpdateCli false), whatever else it holds
  kept; written whole and as valid JSON, since cn deletes one it cannot parse and its self-update is on again.
- `hook_settings`: cn's own hook settings file in the plugin's folder, with every hook switched off
  (disableAllHooks) or on, whatever else it holds kept: the settings.json of the global folder for that setting (each
  setting of Claude Code's hooks has its own), so it is never turned from off to on under lines shown for off.

The key of a model server is never in any of them: config.yaml names the variable it is handed over in
(`${{ secrets.LIMINAL_SERVER_KEY }}`), and only when one is kept (cn would send a missing secret's name to its
maker's API base to be resolved).
"""
from __future__ import annotations

import hashlib
import json
import re
from typing import Mapping

from liminal_libs import deployment

from .constants import CONFIGS_KEPT, KEEP_ALIVE, SECRET

MARK = "# Liminal's (plugin-platform-continue)"  # the first line of every file the plugin writes for Continue
CN_MARK = f"{MARK}: one choice under Use..., given to cn by --config; the newest {CONFIGS_KEPT} are kept"
HASHED = 12  # hex digits of the text's sha256 in a configuration's name
NAMED = 64  # characters of the server's part of a configuration's name, at the most
EDITOR_MARK = f"{MARK}: written by its page's Write..., deleted by its Remove..."
SECRET_LINE = "${{ secrets." + SECRET + " }}"
ROLES = ("chat", "edit", "apply")
NONE_KEY = "none"  # what an OpenAI-compatible server is given as its key where none is kept: never empty


def q(text) -> str:
    """A scalar as YAML reads it: a JSON string (YAML's double-quoted form), every character beyond ASCII escaped."""
    return json.dumps(str(text), ensure_ascii=True)


def provider_of(at: Mapping) -> str:
    """How Continue is told the instance's server: "ollama" for Ollama's own (its plugin's `native`), "openai" for
    every other."""
    return "ollama" if str(at.get("native") or "") == "ollama" else "openai"


def base_of(at: Mapping) -> str:
    """The address config.yaml gives: Ollama's own base (cn adds /v1; the editor speaks Ollama's API there), else the
    instance's OpenAI-compatible address, ending in /v1."""
    base = str(at.get("base") or "").rstrip("/") if provider_of(at) == "ollama" else ""
    return deployment.check_setting("Continue model address", base or str(at.get("openai") or ""))


def model_title(at: Mapping, model: str) -> str:
    """The model's name in the configuration: "<plugin title> / <instance>: <model>"."""
    plugin = str(at.get("plugin_title") or at.get("plugin") or "a model server")
    return f"{plugin} / {at.get('name') or '?'}: {model}"


def config_yaml(at: Mapping, model: str, context: int, *, keyed: bool, tools: bool, editor: bool = False) -> str:
    """The configuration for the instance `at` (its `serving` row with its plugin's title) and `model`: `context`,
    the tokens cn keeps the conversation within (its own budget; the editor tells Ollama it as num_ctx); `keyed`, a
    key is handed over in SECRET (the editor's file is never written with one); `tools`, the model is declared as
    calling tools. `editor`: the text of the editor's file, named "Liminal: <server> <model>"."""
    deployment.check_setting("Continue configured model", model)
    deployment.check_setting("Continue context", context)
    ollama = provider_of(at) == "ollama"
    server = f"{at.get('plugin_title') or at.get('plugin') or 'a model server'} / {at.get('name') or '?'}"
    lines = [EDITOR_MARK if editor else CN_MARK,
             f"name: {q(f'Liminal: {server} {model}' if editor else 'Liminal')}",
             f"version: {q('1.0.0')}",
             f"schema: {q('v1')}",
             "models:",
             f"  - name: {q(model_title(at, model))}",
             f"    provider: {q('ollama' if ollama else 'openai')}",
             f"    model: {q(model)}",
             f"    apiBase: {q(base_of(at))}"]
    if keyed:
        lines.append(f"    apiKey: {q(SECRET_LINE)}")
    elif not ollama:
        lines.append(f"    apiKey: {q(NONE_KEY)}")
    lines.append("    roles: [" + ", ".join(q(r) for r in ROLES) + "]")
    if tools:
        lines.append(f"    capabilities: [{q('tool_use')}]")
    lines.append("    defaultCompletionOptions:")
    lines.append(f"      contextLength: {int(context)}")
    if ollama:
        lines.append(f"      keepAlive: {KEEP_ALIVE}")
    return "\n".join(lines) + "\n"


def config_name(at: Mapping, text: str) -> str:
    """The name of cn's configuration `text` for the instance `at`: <plugin>-<instance>-<the first HASHED hex digits
    of the text's sha256>.yaml, so that another choice (a server, a model, a context, the tools, a key named) is
    another file, and the same choice the same one."""
    server = re.sub(r"[^a-z0-9]+", "-", f"{at.get('plugin') or 'server'}-{at.get('name') or 'instance'}".lower())
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()[:HASHED]
    return f"{server.strip('-')[:NAMED] or 'server'}-{digest}.yaml"


def _object(text: str | None) -> dict:
    """A JSON object read from `text`; {} for none, for one that does not parse and for anything but an object."""
    if not text or not text.strip():
        return {}
    try:
        value = json.loads(text)
    except ValueError:
        return {}
    return dict(value) if isinstance(value, dict) else {}


def global_context(existing: str | None) -> str:
    """cn's index/globalContext.json with autoUpdateCli false, what else `existing` holds kept (none of it when it
    does not parse as a JSON object: cn would delete it)."""
    deployment.check_setting("Continue saved global context", existing)
    data = _object(existing)
    data["autoUpdateCli"] = False
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def hook_settings(existing: str | None, hooks_on: bool) -> str:
    """cn's own settings.json under its global folder: disableAllHooks true (every hook off: those of
    ~/.claude/settings.json and of the folder's .claude and .continue settings files too), or left out (`hooks_on`),
    what else `existing` holds kept."""
    deployment.check_setting("Continue saved hook profile", existing)
    data = _object(existing)
    if hooks_on:
        data.pop("disableAllHooks", None)
    else:
        data["disableAllHooks"] = True
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def is_liminals(first_line: str) -> bool:
    """Whether a file's first line says it is one of the plugin's."""
    return str(first_line or "").lstrip("﻿").startswith(MARK)
