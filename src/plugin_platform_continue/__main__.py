"""The command interface requires a verified desktop admin request. A standalone shell supplies no proof.

`status` prints the status as the page gets it; `command [FOLDER]` the lines that start cn against what Use… chose
(nothing is started; the folder kept from the last Open… when none is given); `install` and `uninstall` change what
they say, `--force` accepting what the page asks a second time (the licence, the removal); `extension-install` and
`extension-remove` do the same for Continue's VS Code extension; `editor write|remove` writes or deletes Liminal's
configuration for the editor. The model servers are those the installed inference plugins hold, asked directly as
the platform would ask them (what each keeps: nothing over the network, nothing started). The exit code is 0 when the
answer says ok, 1 when it does not or the plugin refused, 2 for a command it does not know.
"""
from __future__ import annotations

import json
import sys

from liminal_libs.apps import asking

from . import MACHINE, Refusal

USAGE = ("python -m plugin_platform_continue status | command [FOLDER] | install [--force] | uninstall [--force]"
         " | extension-install [--force] | extension-remove [--force] | editor write|remove")


class Lent:
    """The platform as this command line lends it: the installed machine plugins (the registry's), each asked
    directly by name as the platform asks it (`ask(name, hook, args)`), the arguments as one list."""

    def __init__(self, machines=None):
        self._machines = machines  # name -> plugin; None: the registry's, read when first asked

    def _all(self) -> dict:
        if self._machines is None:
            from liminal_libs.sources import registry  # when asked: the registry loads every plugin

            self._machines = dict(registry.machines())
        return self._machines

    def plugins(self) -> dict:
        out = {}
        for name, plugin in self._all().items():
            try:
                out[name] = plugin.interface()
            except Exception:  # noqa: BLE001 - one that cannot say what it offers is left out
                continue
        return out

    def ask(self, name: str, hook: str, args: list):
        return self._all()[name].ask(hook, *args)


def said(answer: dict) -> int:
    print(answer.get("said", ""))
    for line in answer.get("lines") or []:
        print(f"  {line}")
    return 0 if answer.get("ok", True) else 1


def main(argv: list[str] | None = None, machine=None, app=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    what, rest = (argv[0], argv[1:]) if argv else ("status", [])
    force = "--force" in rest
    rest = [r for r in rest if r != "--force"]
    plugin = machine if machine is not None else MACHINE
    if plugin.app is None:
        plugin.attach(app if app is not None else Lent(), None)
    try:
        if what == "status" and not rest:
            s = plugin.status()
            print(json.dumps(s, indent=1, ensure_ascii=False))
            return 0 if s.get("valid") else 1
        if what == "command" and len(rest) <= 1:
            return said(plugin.command(rest[0] if rest else None))
        if what == "install" and not rest:
            return said(plugin.install(accept_licence=force, log=print))
        if what == "uninstall" and not rest:
            return said(plugin.uninstall(accept_removal=force))
        if what == "extension-install" and not rest:
            return said(plugin.extension_install(accept_licence=force, log=print))
        if what == "extension-remove" and not rest:
            return said(plugin.extension_remove(accept_removal=force))
        if what == "editor" and len(rest) == 1 and rest[0] in ("write", "remove"):
            return said(plugin.editor_config(rest[0]))
    except asking.AskRefused:
        print("refused: use the Continue page in Platform with a verified desktop admin session", file=sys.stderr)
        return 1
    except Refusal as e:
        accepting = getattr(e, "accept", None)
        print(f"refused: {e}" + (" (--force accepts it)" if accepting else ""), file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"refused: {e}", file=sys.stderr)
        return 1
    except Exception as e:  # noqa: BLE001 - a failure in its own words
        print(f"failed: {type(e).__name__}: {e}", file=sys.stderr)
        return 1
    print(USAGE, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
