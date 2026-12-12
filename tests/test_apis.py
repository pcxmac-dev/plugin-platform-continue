"""Its API cards (plugin API 2.2): sound declarations; each call in one of its card's parts; every link a page of one of
the makers' hosts the plugin names; and the calls said to be used exactly the commands and addresses the plugin was
seen to use (an install, the extension's install and removal, a start), each recorded by a stand-in. Nothing is asked:
the links were read on the day `VERIFIED` names, never by a test."""
from __future__ import annotations

import re
from urllib.parse import urlsplit

import pytest

from conftest import MODEL, chosen, make, node_archive, npm_does, pinned
from liminal_libs.sources.apis import problems
from plugin_platform_continue import APIS, constants
from plugin_platform_continue.apis import VERIFIED

pytestmark = pytest.mark.usefixtures("admin_page")

# how each call said to be used is seen in what the stand-ins record: (the card, the call) -> a pattern of it
SEEN = {
    ("Continue CLI (cn)", "cn --config FILE --ask Fetch"):
        re.compile(r"^launch .*cn\.js --config .*[/\\]configs[/\\]llamacpp-gpu-[0-9a-f]{12}\.yaml --ask Fetch$"),
    ("Continue for VS Code", next(c.name for c in APIS[2].calls if c.name.startswith("GET "))):
        re.compile(r"^GET https://openvsx\.eclipsecontent\.org/Continue/continue/[a-z0-9-]+/2\.0\.0/"
                   r"Continue\.continue-2\.0\.0@[a-z0-9-]+\.vsix$"),
    ("Continue for VS Code", "code --install-extension FILE.vsix --force"):
        re.compile(r"^run \S*code\S* --install-extension .*\.vsix --force$"),
    ("Continue for VS Code", "code --uninstall-extension Continue.continue"):
        re.compile(r"^run \S*code\S* --uninstall-extension Continue\.continue$"),
    ("Node.js and npm", next(c.name for c in APIS[3].calls if c.name.startswith("GET "))):
        re.compile(r"^GET https://nodejs\.org/dist/v20\.20\.2/node-v20\.20\.2-[a-z0-9-]+\.(zip|tar\.xz)$"),
    ("Node.js and npm", next(c.name for c in APIS[3].calls if c.name.startswith("npm install"))):
        re.compile(r"^run \S*node\S* \S*npm-cli\.js install --prefix \S+ --no-audit --no-fund --no-update-notifier "
                   r"--ignore-scripts @continuedev/cli@1\.5\.47$"),
    # npm's own asks of the registry are seen as the npm install that makes them
    ("Node.js and npm", next(c.name for c in APIS[3].calls if c.name.startswith("GET https://registry"))):
        re.compile(r"^run \S*node\S* \S*npm-cli\.js install "),
}


def test_the_declarations_are_sound():
    assert problems(APIS) == []
    assert [a.name for a in APIS] == ["Continue CLI (cn)", "Continue config.yaml", "Continue for VS Code",
                                      "Node.js and npm"]
    assert all(a.verified == VERIFIED == "2026-11-18" for a in APIS)


def test_each_call_names_one_of_its_cards_own_parts():
    for api in APIS:
        areas = {a.name for a in api.areas}
        assert all(c.area in areas for c in api.calls), (api.name, [c.name for c in api.calls if c.area not in areas])


def test_every_link_is_a_page_of_a_makers_host_the_plugin_names():
    for api in APIS:
        for link in api.links:
            assert urlsplit(link.url).hostname in constants.MAKERS, link.url
        for item in (*api.areas, *api.calls):
            assert not item.docs or urlsplit(item.docs).hostname in constants.MAKERS, item.docs


def test_the_cli_card_links_the_commit_1_5_47_was_built_from():
    urls = [link.url for link in APIS[0].links]
    assert any(constants.CLI_COMMIT in u and u.endswith("/extensions/cli") for u in urls)
    assert any(u.endswith(f"{constants.CLI_COMMIT}/extensions/cli/src/version.ts") for u in urls)


def recorded(tmp_path, user, monkeypatch) -> list[str]:
    """What the plugin was seen to use: an install, a start, the extension's install and removal, on Windows."""
    p = make(tmp_path, user, "windows", found={"code": "C:\\VSCode\\bin\\code.cmd"})
    data = node_archive("windows", "node-v20.20.2-win-x64")
    _, url = pinned(monkeypatch, "windows", "x64", data)
    p.out.opener.files[url] = data
    p.out.streamer.does = npm_does()
    assert p.install(accept_licence=True)["ok"]
    project = tmp_path / "project-apis"
    project.mkdir()
    chosen(p, "llamacpp/gpu", MODEL)
    p.open(str(project))
    import hashlib

    import plugin_platform_continue as plugin

    package = b"PK a stand-in package"
    vsix = dict(constants.VSIX)
    vsix["win32-x64"] = (len(package), hashlib.sha256(package).hexdigest())
    monkeypatch.setattr(plugin, "VSIX", vsix)
    p.out.opener.files[constants.vsix_url("win32-x64")] = package

    def code(argv, cwd):
        folder = user / ".vscode" / "extensions" / "continue.continue-2.0.0-win32-x64"
        if argv[1] == "--install-extension":
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "package.json").write_text('{"publisher": "Continue", "name": "continue", "version": "2.0.0"}',
                                                 encoding="utf-8")
        else:
            (folder / "package.json").unlink()
    p.out.streamer.does = code
    assert p.extension_install(accept_licence=True)["ok"]
    assert p.extension_remove(accept_removal=True)["ok"]
    seen = [f"GET {u}" for u in p.out.opener.asked]
    seen += [f"run {' '.join(r['argv'])}" for r in p.out.streamer.ran]
    seen += [f"launch {' '.join(m['argv'][m['argv'].index('--') + 1:])}" for m in p.out.popen.made]
    return seen


def test_the_calls_said_to_be_used_are_exactly_those_seen(tmp_path, user, monkeypatch):
    seen = recorded(tmp_path, user, monkeypatch)
    used = {(api.name, call.name) for api in APIS for call in api.calls if call.used}
    assert used == set(SEEN)  # every used call has its pattern, and no unused one has
    for key, pattern in SEEN.items():
        assert any(pattern.search(s) for s in seen), (key, seen)
    for s in seen:
        assert any(pattern.search(s) for pattern in SEEN.values()), s
