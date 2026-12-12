"""Continue's pins and every outside address the plugin names (the library names none: its .py files hold no host).

The figures were read from what each maker publishes about its release, never by downloading an archive
(scratchpad plans/figures/continue.md, read 2026-11-16; the review fix-figures.json, 2026-11-17): Node.js's
SHASUMS256.txt and a HEAD of each archive, the npm registry's document of @continuedev/cli 1.5.47, and the sha256 that
Open VSX and the Visual Studio Marketplace both publish for each package of the VS Code extension 2.0.0 (equal on all
eight). A pin moves only with a release of this plugin, and Continue's are final: it is end of life.
"""
from __future__ import annotations

NAME = "continue"
TITLE = "Continue"

# -- the command-line agent: @continuedev/cli 1.5.47, its final build --------------------------------------------------
CLI = "@continuedev/cli"
CLI_VERSION = "1.5.47"  # the newest of 332 versions on npm, and its last: no 2.0.0 of the CLI exists
CLI_PUBLISHED = "2026-06-18"
CLI_COMMIT = "d3f60ba9dd3fb5bfd3c91d6fbb41ce1aa768db45"  # 1.5.47 was built from it (gitHead, npm's provenance): no tag
CLI_TARBALL = "cli-1.5.47.tgz"
CLI_TARBALL_SIZE = 17_945_195  # bytes: the registry sends no length on a HEAD; read with a one-byte range
# its sha512, as the registry's dist.integrity says it (it publishes no sha256): npm checks it on its way in, and the
# plugin compares the one npm's lock file records with it before the install is put in use
CLI_INTEGRITY = "sha512-gtpewV3RoIOD9dyTtKIBi1SY0VOHRu3Ehe7C/mmnswm+j34MPyrcQhQaWj/m+jdfGO4fNIKdrgGIlLso1ULDFw=="
CLI_UNPACKED = 64_823_055  # bytes in 454 files (dist.unpackedSize, dist.fileCount)
CLI_PACKAGES = 10  # the packages its four dependency ranges (fzf, fdir, find-up, js-yaml) bring today
CLI_DIR = ("cli", "node_modules", "@continuedev", "cli")  # where npm puts it under the install's folder (--prefix)
REGISTRY = "https://registry.npmjs.org/"  # npm's registry, named to npm so no setting of yours moves it
NPM_FLAGS = ("--no-audit", "--no-fund", "--no-update-notifier", "--ignore-scripts")  # none of its packages has one
NPM_S = 900.0  # seconds npm is given at the most
# What npm and the Node.js it runs on read from the environment as a setting, taken out of the install's npm whatever
# a name's case (npm's own four come over it): npm's settings (npm_config_*: its config page says their case does not
# count, NPM_CONFIG_GLOBAL as npm_config_global), Node.js's own variables (NODE_OPTIONS, NODE_TLS_REJECT_UNAUTHORIZED,
# NODE_EXTRA_CA_CERTS and the rest), the proxy variables npm's agent reads in any case (@npmcli/agent's lib/proxy.js:
# https_proxy, http_proxy, proxy, no_proxy) and the OpenSSL configuration Node.js loads at its start. Proxies and
# certificate authorities of your own are left out of this version, as the library's own downloads leave them
NPM_DROP = ("npm_config_*", "NODE_*", "HTTPS_PROXY", "HTTP_PROXY", "PROXY", "NO_PROXY", "OPENSSL_CONF")
PIN = CLI_VERSION  # the install's folder: app/1.5.47

# -- Node.js, the CLI's own copy: 20.20.2, the newest of its line and a security release -------------------------------
NODE_VERSION = "20.20.2"
NODE_PUBLISHED = "2026-03-24"
NODE_NPM = "10.8.2"
NODE_END = "2026-04-30"  # Node.js 20's end of life, by its maker's schedule
NODE_FLOOR = "20.20.1"  # what the maker's scripts, its .nvmrc and the extension's manifest ask for at least
NODE_DIST = "https://nodejs.org/dist/v20.20.2/"
# (system, machine): (the archive's name, its size in bytes, its sha256), from that folder's SHASUMS256.txt and a HEAD
# of each; Linux's .tar.xz, the smaller of its two (unpacked by Python's own lzma)
NODE_ARCHIVES = {
    ("windows", "x64"): ("node-v20.20.2-win-x64.zip", 30_283_903,
                         "dc3700fdd57a63eedb8fd7e3c7baaa32e6a740a1b904167ff4204bc68ed8bf77"),
    ("windows", "arm64"): ("node-v20.20.2-win-arm64.zip", 26_863_758,
                           "d5c5b1d56f7f9469830eb1f57efeec0a6a9078c0a9e88cd5b4b4b48f46c22069"),
    ("linux", "x64"): ("node-v20.20.2-linux-x64.tar.xz", 26_169_540,
                       "df770b2a6f130ed8627c9782c988fda9669fa23898329a61a871e32f965e007d"),
    ("linux", "arm64"): ("node-v20.20.2-linux-arm64.tar.xz", 25_271_160,
                         "73093db209e4e9e09dd7d15a47aeaab1b74833830df03efa5f942a1122c5fa71"),
}
# where Node's packaging puts node and npm in its archive (vcbuild.bat, Makefile, tools/install.py at v20.20.2's line),
# after its one top folder is left out: under the install's folder
NODE_PROGRAM = {"windows": ("node", "node.exe"), "linux": ("node", "bin", "node")}
NPM_CLI = {"windows": ("node", "node_modules", "npm", "bin", "npm-cli.js"),
           "linux": ("node", "lib", "node_modules", "npm", "bin", "npm-cli.js")}
HOSTS = ("nodejs.org", "registry.npmjs.org")  # what the CLI's install is downloaded from

# -- the VS Code extension: Continue.continue 2.0.0, its final build ---------------------------------------------------
EXTENSION = "Continue.continue"
EXTENSION_VERSION = "2.0.0"
EXTENSION_PUBLISHED = "2026-06-19"
EXTENSION_PRERELEASE = "2.1.0"  # the Marketplace's pre-release channel: never installed from here
EXTENSION_LICENCE = "Apache-2.0 (Continue Dev, Inc.)."
# The package host previously reached through the Open VSX redirect. Fetch the pinned file in one request.
OPEN_VSX = "https://openvsx.eclipsecontent.org/Continue/continue/"
VSIX_HOSTS = ("openvsx.eclipsecontent.org",)
# its package for each VS Code platform: (size in bytes, sha256), as Open VSX's downloadSizes and .sha256 files say
# and the Marketplace's VsixSha256 agrees (darwin's are left out: no macOS here)
VSIX = {
    "win32-x64": (74_469_463, "d681aca70f24e1a3b9adea8d9bbe4d24d954ae74f71c7b648ed589e53dc8354b"),
    "win32-arm64": (102_800_622, "d32b0bdce99476a8226213fbbf72fdc47a6638c1b33d7f6e9e75ca808f1f2e75"),
    "linux-x64": (79_836_678, "e06893353f943dd4ed87d5438474d77ea850e6033abdf2c0694e42cb754c4c22"),
    "linux-arm64": (114_160_572, "42780285aaeb8e20caad8ed1816b4acc82718d76b3b91be9b8755403192759f0"),
    "linux-armhf": (114_160_570, "87e4138ccf0a99ac44508786d67b467b6f29779ea7cb92ec4416bef6ff13fd67"),
    "alpine-x64": (79_836_678, "3f80b4833ac94f3b628559efa211949869273981713ee77df17cac6e2e7f4ba8"),
}
CODE_S = 600.0  # seconds VS Code's command is given at the most


def vsix_url(target: str) -> str:
    """The extension's package for `target` (win32-x64) on Open VSX."""
    return f"{OPEN_VSX}{target}/{EXTENSION_VERSION}/Continue.continue-{EXTENSION_VERSION}@{target}.vsix"


def vsix_name(target: str) -> str:
    """The name the package is kept under while it is installed (no @: VS Code's command is a batch file on
    Windows)."""
    return f"continue-{EXTENSION_VERSION}-{target}.vsix"


# -- what cn asks by itself (said on the page, never asked from here) --------------------------------------------------
VERSION_HOST = "api.continue.dev"
VERSION_REQUEST = "https://api.continue.dev/cn/info"  # cn's version request, with ?id=<a SHA-256 of the machine's id>
# CONTINUE_API_BASE, the base of cn's other calls to its maker (a default configuration, a secret's name it cannot find,
# its serve mode): an address of this machine that nothing answers (port 9, discard), built from its parts
CLOSED_BASE = "http" + "://" + "127.0.0.1" + ":9/"

# -- what reaches cn ---------------------------------------------------------------------------------------------------
SECRET = "LIMINAL_SERVER_KEY"  # the one variable a model server's key is handed over in; config.yaml names it
# The hosted providers' and the tools' own variables, taken out of cn's environment (what the plugin sets comes over
# them); the base drops every pair of Liminal's and LIMINAL_* besides (AiPlugin.dropped)
DROP = ("ANTHROPIC_*", "OPENAI_*", "AZURE_OPENAI_*", "OPENROUTER_*", "GEMINI_*", "GOOGLE_API_KEY",
        "GOOGLE_GENERATIVE_AI_API_KEY", "MISTRAL_*", "GROQ_*", "DEEPSEEK_*", "XAI_*", "COHERE_*", "TOGETHER_*",
        "FIREWORKS_*", "PERPLEXITY_*", "HF_TOKEN", "OLLAMA_*", "LM_STUDIO_*", "HOSTED_VLLM_*", "LITELLM_*", "OTEL_*",
        "OPENCODE_*", "AIDER_*", "CONTINUE_*")
KEEP_ALIVE = 300  # seconds an Ollama model is kept loaded after the editor's last request (Continue's own: 1800)
CONTEXT_MIN, CONTEXT_MAX = 2048, 2_000_000
# cn's switch for the trailer it asks the model to add to every commit message it writes (systemMessage.ts:222-229 at
# the commit 1.5.47 was built from: any value turns it off); set from Use…'s Commit trailer, since CONTINUE_* is dropped
SIGNATURE = "CONTINUE_CLI_DISABLE_COMMIT_SIGNATURE"

# -- where cn's files are kept, under the plugin's folder --------------------------------------------------------------
CN_DIR = ("config", "continue")
# a configuration for each choice under Use…, named by its server and the start of its text's sha256, so the lines
# shown for one choice always start cn with that one; the newest CONFIGS_KEPT are kept
CONFIGS = "configs"
CONFIGS_KEPT = 16
# cn's global folder (CONTINUE_GLOBAL_DIR), one for each setting of Claude Code's hooks: its settings.json, which cn
# reads them by, is then never rewritten from off to on under lines shown while they were off
GLOBAL, GLOBAL_HOOKS = "global", "global-hooks"

# -- the hosts of the pages its cards link (apis.py): each a maker's or a project's own --------------------------------
MAKERS = ("docs.continue.dev", "github.com", "www.npmjs.com", "marketplace.visualstudio.com", "open-vsx.org",
          "code.visualstudio.com", "nodejs.org", "docs.npmjs.com")
