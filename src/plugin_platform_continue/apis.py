"""What the Continue plugin attaches to (plugin API 2.2, liminal_libs.sources.apis; the user, 2026-11-11: "each plugin
should reflect the the API its attached to, and present links that provide documentation"): cn, Continue's
command-line agent; the config.yaml it is given; Continue's VS Code extension, through VS Code's own command and Open
VSX's package; and the Node.js and npm the CLI is installed with. Every address is a page of its maker's (or the
project's) own, each read on 2026-11-18 (`VERIFIED`); the npm registry's page refuses automated readers (403), which
counts as there. The cards hold what is true on any machine; what is installed and chosen here is the plugin's
api_facts beside them. `APIS` is the tuple of cards, last in the module.
"""
from __future__ import annotations

from liminal_libs.sources.apis import Api, Area, Call, Link

from .constants import (CLI_COMMIT, CLI_VERSION, EXTENSION_PRERELEASE, EXTENSION_VERSION, NODE_DIST, NODE_NPM,
                        NODE_VERSION, OPEN_VSX, REGISTRY, VERSION_REQUEST)

VERIFIED = "2026-11-18"  # every address below read this day

# -- the makers' pages, as prefixes (every outside host the plugin names lives here or in constants.py) ----------------
DOCS = "https://docs.continue.dev/"
REPO = "https://github.com/continuedev/continue"
AT_BUILD = f"{REPO}/tree/{CLI_COMMIT}/extensions/cli"  # the CLI as 1.5.47 was built from it (there is no tag)
VERSION_TS = f"{REPO}/blob/{CLI_COMMIT}/extensions/cli/src/version.ts"  # the request it sends at every start
NPM_PAGE = "https://www.npmjs.com/package/@continuedev/cli"
VSCODE_DOCS = "https://code.visualstudio.com/docs/configure/"
MARKETPLACE = "https://marketplace.visualstudio.com/items?itemName=Continue.continue"
OPEN_VSX_PAGE = "https://open-vsx.org/extension/Continue/continue"
NODE_CLI = "https://nodejs.org/docs/latest-v20.x/api/cli.html"  # the page of v20.20.2, the newest of the 20 line
NPM_DOCS = "https://docs.npmjs.com/cli/v10/"  # the npm inside Node.js 20.20.2 is 10.8.2

CN = Api(
    name="Continue CLI (cn)",
    maker="Continue Dev, Inc.",
    about=("Continue's coding agent in the terminal: it chats, edits files and runs commands through its tools, "
           "against the model server it is configured with. The plugin installs its final build into its own folder "
           "on a Node.js of its own, and starts it in a folder you give with a configuration it writes, its global "
           "folder moved into the plugin's, its tools' permissions tightened and its phoning home switched off where "
           "it has a switch. End of life: no fix will come."),
    kind="command",
    base="cn: node <the plugin's folder>/app/1.5.47/cli/node_modules/@continuedev/cli/dist/cn.js",
    version=f"{CLI_VERSION} (2026-06-18), its final build, from the commit {CLI_COMMIT[:12]} (it has no tag)",
    auth=("none: its sign-in and its hub are retired; a model server's key is handed over in the environment "
          "(LIMINAL_SERVER_KEY), which config.yaml names"),
    limits="",
    costs="",
    links=(
        Link("Quickstart", DOCS + "cli/quickstart", "docs"),
        Link("Configuration: how cn finds its config", DOCS + "cli/configuration", "docs"),
        Link("TUI mode", DOCS + "cli/tui-mode", "reference"),
        Link("Tool permissions", DOCS + "cli/tool-permissions", "reference"),
        Link("Headless mode", DOCS + "cli/headless-mode", "docs"),
        Link("The repository (read-only)", REPO, "source"),
        Link("The CLI as 1.5.47 was built from it", AT_BUILD, "source"),
        Link("version.ts: the request at every start", VERSION_TS, "source"),
        Link("@continuedev/cli on npm", NPM_PAGE, "tool"),
    ),
    areas=(
        Area("Terminal interface", "the agent's full-screen interface in a terminal", DOCS + "cli/tui-mode",
             covered="started in a window of its own on Windows, or its command shown to run in a terminal of yours"),
        Area("Configuration", "config.yaml, given by --config or found in its global folder",
             DOCS + "cli/configuration",
             covered="one file for each choice under Use…, written by the plugin and given by --config; its global "
                     "folder moved into the plugin's (CONTINUE_GLOBAL_DIR), one for each setting of Claude Code's "
                     "hooks"),
        Area("Tool permissions", "allow, ask or exclude each tool; the normal, plan and auto modes",
             DOCS + "cli/tool-permissions",
             covered="Fetch asked (--ask Fetch); Edit, MultiEdit, Write and Bash ask by themselves; the modes are "
                     "yours (Shift+Tab)"),
        Area("Hooks and skills", "the hooks of Claude Code's and Continue's settings files, and .claude/skills",
             covered="every hook off by default (disableAllHooks in its own settings file), on under Use…"),
        Area("Version request", "its request for its newest version, with a hashed id of the machine, at every start",
             VERSION_TS, covered="not switchable: said on the page before each start"),
        Area("Self-update", "npm i -g @continuedev/cli by itself when a newer version is named, or by /update",
             covered="the automatic one off: autoUpdateCli false and CONTINUE_CLI_AUTO_UPDATED; /update's Run update, "
                     "when you run it, installs with the npm on your PATH and your npm settings into that npm's global "
                     "folder, never into this plugin's copy"),
        Area("Commit trailer", "Generated with Continue and Co-Authored-By: Continue, asked of the model for every "
                               "commit message it writes",
             covered="as Use… says (Commit trailer): on, cn's own way, or off by "
                     "CONTINUE_CLI_DISABLE_COMMIT_SIGNATURE"),
        Area("Metrics", "OpenTelemetry metrics, sent where OTEL_* names an exporter",
             covered="forbidden: CONTINUE_METRICS_ENABLED=0, OTEL_* dropped"),
        Area("Headless mode", "one prompt answered without the interface (cn -p)", DOCS + "cli/headless-mode"),
        Area("Serve", "cn serve: an HTTP server of /state and /message, without a key, on every interface"),
    ),
    calls=(
        Call("cn --config FILE --ask Fetch", "the agent started with the plugin's configuration, Fetch asked",
             "Terminal interface", used="what Open… starts, and what Command… shows", docs=DOCS + "cli/quickstart"),
        Call(f"GET {VERSION_REQUEST}?id=<a SHA-256 of the machine's id>",
             "its version request: sent by cn itself at every start, never by the plugin", "Version request",
             docs=VERSION_TS),
        Call("cn --version", "its version printed: it would send the version request too", "Version request"),
        Call("npm i -g @continuedev/cli", "its self-update, with the npm on PATH and its settings: never run by itself "
             "from here; /update's Run update runs it when you ask, into that npm's global folder", "Self-update",
             writes=True),
        Call("cn -p PROMPT", "one prompt answered without the interface (unattended: not offered)", "Headless mode",
             docs=DOCS + "cli/headless-mode"),
        Call("cn serve", "its HTTP server (no key, every interface): not offered", "Serve"),
    ),
    verified=VERIFIED,
)

CONFIG = Api(
    name="Continue config.yaml",
    maker="Continue Dev, Inc.",
    about=("Continue's configuration: its models, each with a provider, a model, an address, roles, capabilities and "
           "completion options, and its rules, MCP servers, docs and data destinations. The plugin writes one model, "
           "the model server and the model chosen under Use…, and nothing else."),
    kind="file",
    base="<the plugin's folder>/config/continue/configs/<plugin>-<instance>-<its sha256>.yaml (cn: one for each "
         "choice under Use…); ~/.continue/configs/liminal.yaml (the editor, on Write…)",
    version="schema v1",
    auth="a model server's key is named, never written: ${{ secrets.LIMINAL_SERVER_KEY }}",
    limits="",
    costs="",
    links=(
        Link("config.yaml reference", DOCS + "reference", "reference"),
        Link("Model roles", DOCS + "customize/model-roles/00-intro", "docs"),
        Link("Ollama", DOCS + "customize/model-providers/top-level/ollama", "reference"),
        Link("llama.cpp", DOCS + "customize/model-providers/more/llamacpp", "reference"),
        Link("OpenAI-compatible servers (vLLM and others)", DOCS + "customize/model-providers/top-level/openai",
             "reference"),
        Link("Rules", DOCS + "customize/deep-dives/rules", "docs"),
    ),
    areas=(
        Area("models", "the models and how each is reached", DOCS + "reference",
             covered="one: provider ollama for Ollama, openai at the /v1 address for llama.cpp's server, vLLM and "
                     "any other; roles chat, edit, apply; tool_use where the model calls tools; contextLength"),
        Area("rules", "instructions added to every request", DOCS + "customize/deep-dives/rules"),
        Area("mcpServers", "the tools of MCP servers it starts or reaches"),
        Area("docs", "sites the editor crawls"),
        Area("data", "destinations its development data is sent to"),
    ),
    calls=(),
    verified=VERIFIED,
)

VSCODE = Api(
    name="Continue for VS Code",
    maker="Continue Dev, Inc. (the extension); Microsoft (VS Code's command)",
    about=("Continue's extension for VS Code, its final build, installed through VS Code's own command from its "
           "package for this VS Code's platform, downloaded from Open VSX and checked against the sha256 pinned in "
           "the plugin; and removed the same way. VS Code itself then asks its gallery (the Visual Studio Marketplace, "
           "for Microsoft's VS Code) for the extension's details, as after any install from a file. Its configuration "
           "picker offers the configuration the plugin writes for it."),
    kind="command",
    base="code (VS Code's command on PATH)",
    version=(f"Continue.continue {EXTENSION_VERSION} (2026-06-19), its final build; the pre-release "
             f"{EXTENSION_PRERELEASE} is never installed from here"),
    auth="none",
    limits="",
    costs="",
    links=(
        Link("Install the extension", DOCS + "ide-extensions/install", "docs"),
        Link("Command line: --install-extension, --uninstall-extension", VSCODE_DOCS + "command-line", "reference"),
        Link("Extension Marketplace: a VSIX, its folder, updates", VSCODE_DOCS + "extensions/extension-marketplace",
             "reference"),
        Link("Continue on the Visual Studio Marketplace", MARKETPLACE, "tool"),
        Link("Continue on Open VSX", OPEN_VSX_PAGE, "tool"),
    ),
    areas=(
        Area("Install", "an extension installed by its id or from a package file", VSCODE_DOCS + "command-line",
             covered="from the package file downloaded and checked here, --force; VS Code then asks its gallery for "
                     "the extension's details by itself"),
        Area("Uninstall", "an extension removed by its id", VSCODE_DOCS + "command-line",
             covered="Remove it from VS Code… (asked twice)"),
        Area("Its packages", "a package for each VS Code platform, on Open VSX and the Marketplace", OPEN_VSX_PAGE,
             covered="this platform's 2.0.0 downloaded from Open VSX, its sha256 pinned"),
        Area("Listing", "the extensions installed, with their versions", VSCODE_DOCS + "command-line",
             covered="not run: the extensions folder is looked at"),
        Area("Updates", "VS Code's own updates of an extension",
             VSCODE_DOCS + "extensions/extension-marketplace",
             covered="none by itself for an extension installed from a file"),
    ),
    calls=(
        Call(f"GET {OPEN_VSX}<target>/{EXTENSION_VERSION}/file/Continue.continue-{EXTENSION_VERSION}@<target>.vsix",
             "its package for this platform, sent on to openvsx.eclipsecontent.org", "Its packages",
             used="Install… (Editor extension), as a job, checked against the pinned sha256", docs=OPEN_VSX_PAGE),
        Call("code --install-extension FILE.vsix --force", "the package installed for this user", "Install",
             used="Install… (Editor extension)", docs=VSCODE_DOCS + "command-line", writes=True),
        Call("code --uninstall-extension Continue.continue", "the extension removed", "Uninstall",
             used="Remove it from VS Code… (asked twice)", docs=VSCODE_DOCS + "command-line", writes=True),
        Call("code --list-extensions --show-versions", "the extensions installed", "Listing",
             docs=VSCODE_DOCS + "command-line"),
        Call(f"code --install-extension Continue.continue@{EXTENSION_VERSION}",
             "the same from the Marketplace by its id, VS Code fetching it", "Install",
             docs=VSCODE_DOCS + "command-line", writes=True),
    ),
    verified=VERIFIED,
)

NODE = Api(
    name="Node.js and npm",
    maker="the OpenJS Foundation (Node.js); GitHub, Inc. (npm)",
    about=("The runtime and the package manager the CLI is installed with: Node.js's archive for this system, "
           "downloaded from nodejs.org and checked against the sha256 pinned in the plugin, unpacked into the "
           "plugin's folder (never on your PATH), and its npm run once to install @continuedev/cli there, with none "
           "of your npm or Node.js settings: no .npmrc, no npm_config_* in any case, no NODE_*, no proxy variable "
           "and no OPENSSL_CONF reaches it."),
    kind="command",
    base="<the plugin's folder>/app/1.5.47/node: node, and npm by its npm-cli.js",
    version=f"Node.js {NODE_VERSION} (2026-03-24, a security release) with npm {NODE_NPM}",
    auth="none",
    limits="",
    costs="",
    links=(
        Link("Node.js's command line", NODE_CLI, "reference"),
        Link(f"Node.js {NODE_VERSION}: its archives and SHASUMS256.txt", NODE_DIST, "tool"),
        Link("npm's folders: --prefix and node_modules", NPM_DOCS + "configuring-npm/folders", "docs"),
        Link("npm install", NPM_DOCS + "commands/npm-install", "reference"),
        Link("npm's settings: npm_config_* variables", NPM_DOCS + "using-npm/config", "reference"),
    ),
    areas=(
        Area("Archives", "Node.js's archive for each system", NODE_DIST,
             covered="this system's downloaded and checked against its pinned sha256, unpacked into the plugin's "
                     "folder"),
        Area("npm install", "packages installed into a folder", NPM_DOCS + "commands/npm-install",
             covered="@continuedev/cli 1.5.47 into the install's own folder (--prefix), no scripts, no audit"),
        Area("npm's settings", "every setting as a variable npm_config_*, whatever its case",
             NPM_DOCS + "using-npm/config",
             covered="its cache, an empty user and global configuration and the registry, given for the install; "
                     "every npm_config_*, NODE_*, proxy variable and OPENSSL_CONF of yours left out"),
        Area("The npm registry", "the packages' documents and tarballs", NPM_PAGE,
             covered="asked by npm while it installs; each package checked against the sha512 the registry gives, "
                     "the CLI's also against the one pinned in the plugin"),
    ),
    calls=(
        Call(f"GET {NODE_DIST}node-v{NODE_VERSION}-<target>.zip | .tar.xz", "Node.js's archive for this system",
             "Archives", used="Install and Update, as a job, checked against the pinned sha256", docs=NODE_DIST),
        Call(f"npm install --prefix FOLDER --no-audit --no-fund --no-update-notifier --ignore-scripts "
             f"@continuedev/cli@{CLI_VERSION}", "the CLI and the packages it needs, into the install's folder",
             "npm install", used="Install and Update, as a job", docs=NPM_DOCS + "commands/npm-install",
             writes=True),
        Call(f"GET {REGISTRY}@continuedev/cli and its packages' tarballs", "what npm asks of the registry",
             "The npm registry", used="npm's own asks during Install and Update"),
    ),
    verified=VERIFIED,
)

APIS = (CN, CONFIG, VSCODE, NODE)
