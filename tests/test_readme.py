"""What the README and the CHANGELOG tell the user, where it is the plugin's promise in words: Continue's end of life,
the request cn sends that has no switch (read from its source, cited), the hooks' switch, what only a real run shows,
and the decisions taken against the plans. Read as text, nothing run."""
from __future__ import annotations

import re
from pathlib import Path

from plugin_platform_continue import __version__, constants

HERE = Path(__file__).resolve().parent.parent


def words(name: str) -> str:
    return re.sub(r"\s+", " ", (HERE / name).read_text(encoding="utf-8"))


def test_the_readme_says_continue_is_end_of_life_and_what_cn_sends():
    readme = words("README.md")
    assert "**Continue is end of life.**" in readme and "No fix, security fixes included, will come." in readme
    assert "`extensions/cli/src/version.ts`, lines 38-44" in readme and constants.CLI_COMMIT in readme
    assert "`CONTINUE_API_BASE` does not move it, and only blocking that host stops it" in readme


def test_the_readme_has_what_only_a_real_run_shows():
    text = (HERE / "README.md").read_text(encoding="utf-8")
    assert "\n## Not yet confirmed by a real run\n" in text
    part = words("README.md").split("## Not yet confirmed by a real run", 1)[1].split("## Tests", 1)[0]
    for said in ("npm-cli.js", "--no-update-notifier", "--ask Fetch", "disableAllHooks", "api.continue.dev",
                 "--install-extension", "configuration picker", "CONTINUE_API_BASE",
                 "none of your npm or Node.js settings", "a `--config` file that is not there", "its gallery",
                 "CONTINUE_CLI_DISABLE_COMMIT_SIGNATURE=1"):
        assert said in part, said


def test_the_readme_says_each_departure_from_the_plans():
    readme = words("README.md")
    for said in ("**Node.js 20.20.2, not 20.20.1**", "**The VS Code extension is installed from its pinned package**",
                 "**npm's tree is resolved on the day**",
                 "**Claude Code's hooks are a choice under Use…, off by default**",
                 "**The version request is said as sent, and `CONTINUE_API_BASE` still points at a closed port**",
                 "**`CONTINUE_CLI_AUTO_UPDATED`**"):
        assert said in readme, said


def test_the_readme_says_what_the_builds_review_changed():
    readme = words("README.md")
    part = readme.split("After the build's review (2026-11-18), before it landed:", 1)[1].split("## ", 1)[0]
    for said in ("**npm is run without any setting of yours**", "**A lock that records no sha512 puts nothing in use**",
                 "**A configuration file for each choice and a global folder for each setting of Claude Code's "
                 "hooks**", "**Commit trailer under Use…**", "LGPL-3.0-or-later", "`/update`", "its gallery"):
        assert said in part, said
    assert "Proxies and certificate authorities of your own are left out of this version" in readme


def test_desktop_admin_and_download_limits_are_documented():
    readme = words("README.md")
    for said in ("verified desktop admin", "hosted deployments refuse access", "standalone CLI cannot supply",
                 "`--force` accepts a confirmation only", "`egress.safe_fetch`", "refuses redirects",
                 "openvsx.eclipsecontent.org/Continue/continue/", "Pasted commands run in your shell's environment"):
        assert said in readme


def test_the_changelog_is_this_release():
    changelog = (HERE / "CHANGELOG.md").read_text(encoding="utf-8")
    assert changelog.startswith(f"# Changelog\n\n## {__version__} (2026-12-12)\n")
    latest = changelog.split("\n## ", 2)[1]
    assert "liminal-libs>=1.121.1" in latest and "D61" in latest
