# plugin-platform-continue

Continue for Liminal: Continue's command-line agent, cn, and its VS Code extension, both end of life, their final
builds installed into the plugin's own folder, configured against one instance of an inference plugin's, and opened in
a folder you give, with what Continue sends and does said before it is used.

The user's words (2026-11-16): "i also need 3 harness plugins for the platform :: OpenCode, Aider, and Continue";
"they will be classified as AI plugins"; "all three plugins need to allow installation and configuration of their
respective code"; "also remote connection to instances if possible"; and (2026-11-17) "all plugins are middleware",
"even for other plugins", "and then the app object code".

**Continue is end of life.** Its maker joined Cursor; its repository has been read-only since 2026-06-04 and its last
commit is of 2026-07-21. These are its final builds: `@continuedev/cli` 1.5.47 (2026-06-18) and the VS Code extension
`Continue.continue` 2.0.0 (2026-06-19). No fix, security fixes included, will come. The plugin says so in its line
under the title, as its problem, first in "Before you use it" and in every install's confirmation.

## What it is

A harness (`liminal_libs.machines.harness.Harness`, liminal-libs 1.62.0, on the AI base `machines/ai.py`), drawn under
the platform's AI plugins, Harnesses (`SECTION = "ai"`, `GROUP = "harness"`, `order = 522`, after OpenCode and Aider),
its icon Continue's own mark (`continuedev`, the hexagon of three folded chevrons, in the library's icons.js). It is
middleware between Continue and the rest of Liminal:

- **its standard interface** is the harness's, the same for the three harnesses, which the platform's object code asks:
  `present`, `status`, `refresh`, `install`, `uninstall` (AiPlugin's), `use`, `open`, `command`, `ask_models`
  (Harness's);
- **its own** are three hooks, each a change confirmed on its page: `extension_install(accept_licence=False,
  log=None)` (a job the page can cancel), `extension_remove(accept_removal=False)` and `editor_config(what)`;
- **it asks** the inference plugins through the platform, never by their objects: `serving` (what each serves) and
  `models_of` (Ask…), as `Harness.ASKS` declares; no plugin asks it anything (`SERVICE_HOOKS = ()`);
- **it keeps** one pair through the login, `LIMINAL_AI_CONTINUE_USE` (what Use… chose: `Harness.KEEPS`), and reads
  the key of a model server's instance by the variable its `serving` row names, only to start a window.

`READ_HOOKS` is `()`: its three hooks change VS Code or one file of the editor's; the harness's reads (`command`,
`ask_models`, `refresh`) stay its own. `INTERNAL_NOTES` says the rest for the Internal API tab (liminal-libs 1.63.0).

Who may ask them (0.1.1; the sweep after the independent review's finding PLT-H1, 2026-11-25): its own three hooks are
the plugin's `PAGE_ONLY_HOOKS` (liminal-libs 1.66.0's word). Another plugin's ask of one is refused, and
liminal-platform 0.34.0 refuses one over HTTP unless its login shows that you are at the page. Before, any program on
this PC could ask them with two headers and send the second confirmation itself: Continue's extension installed in
your VS Code or removed from it, a file written into `~/.continue/configs/`. The harness's changes are liminal-libs
1.99.0's to say (on `Harness`), and its reads are asked by anyone, as before. The platform's check rests on its
login's word that your browser is signed in, and a local login signs `secret` and `default` in with no password: it
does not stop a program on this PC that signs itself in.

It is valid wherever it can serve anything: not installed is a fact on its page with Install… beside it. On a musl
Linux, or a processor with no pinned build, it says why and offers no install.

## Install, update and uninstall

Install… is a job with its size, hosts and licence said first and the licence accepted in a second confirmation. It
asks no administrator. Into `<the platform's folder>/ai/continue` (on this PC `...\store\data\platform\ai\continue`):

1. Node.js 20.20.2's archive for this system from `nodejs.org/dist/v20.20.2/` (Windows: `node-v20.20.2-win-x64.zip`,
   30,283,903 bytes, or `-win-arm64.zip`; Linux: `node-v20.20.2-linux-x64.tar.xz`, 26,169,540 bytes, or
   `-linux-arm64.tar.xz`), checked against the size and sha256 pinned in `constants.py` (from that folder's
   `SHASUMS256.txt`), unpacked with its top folder left out into `app/1.5.47/node`: a copy of the plugin's own, never on
   your PATH, never yours. Not the maker's install scripts: they bring fnm and edit your shell profile and PATH.
2. Its npm runs once: `node <npm-cli.js> install --prefix app/1.5.47/cli --no-audit --no-fund --no-update-notifier
   --ignore-scripts @continuedev/cli@1.5.47`, windowless, its lines in the job's panel, 900 s at most, cancellable. npm
   is told by its own variables: its cache in `downloads/npm-cache` (removed afterwards), an empty user and global
   configuration (`config/npmrc`), and the public registry. None of the CLI's packages has an install script.
   No setting of yours reaches it (`NPM_DROP`, taken out of its environment whatever a name's case, for this one
   command alone): no `.npmrc` (the configuration files named are empty), no `npm_config_*` (npm reads them in any
   case: `NPM_CONFIG_GLOBAL` as `npm_config_global`), no `NODE_*` (`NODE_OPTIONS`, `NODE_TLS_REJECT_UNAUTHORIZED`,
   `NODE_EXTRA_CA_CERTS` and the rest), none of the proxy variables npm's agent reads in any case (`HTTPS_PROXY`,
   `HTTP_PROXY`, `PROXY`, `NO_PROXY`: `@npmcli/agent`'s `lib/proxy.js`) and no `OPENSSL_CONF`. Proxies and certificate
   authorities of your own are left out of this version, as the library's own downloads leave them: a network that
   needs a proxy cannot install it from here.
3. Before it is put in use, the CLI npm installed is looked at: its `package.json` says 1.5.47, the program its
   `bin.cn` names is there, and the sha512 npm's lock file records for it is the one pinned here (the registry's
   `dist.integrity`; it publishes no sha256). Another version, another sha512, or a lock that records none puts nothing
   in use.
4. `app/CURRENT` names `1.5.47` (written whole), any older folder of `app/` is removed (one still in use is said and
   left for the next install), the archive is removed.

What is checked against a pin: Node.js's archive (sha256) and the CLI itself (sha512, after npm checked it). What is
not: the packages npm resolves for the CLI on the day from its four dependency ranges (fzf, fdir, find-up, js-yaml: ten
packages today; `js-yaml` `^4.1.1` gives 4.3.2, published after Continue's end) and sharp's image library for this
platform (Windows x64: one package; Linux glibc x64 and arm64: two; Windows arm64: none). npm checks each against the
sha512 the registry gives for it; this plugin pins none of them (a lock file of its own would: not in this version).

The licence said first and accepted next (`page.licence`) is Continue's (Apache-2.0), Node.js's (MIT and what it
bundles) and that of what npm brings with the CLI for this platform, as the registry names them for the versions the
ranges gave on 2026-11-16: eight packages under MIT, `fzf` under BSD-3-Clause, `argparse` under Python-2.0, and sharp's
image library: on Windows x64 `@img/sharp-win32-x64` (Apache-2.0 and LGPL-3.0-or-later, the libvips inside it), on
Linux x64 and arm64 `@img/sharp-linux-*` (Apache-2.0) and `@img/sharp-libvips-linux-*` (LGPL-3.0-or-later).

Update is Install while `CURRENT` is not the pin; the pin moves only with a release of this plugin, and Continue's are
final. Uninstall is asked twice, refused while a window it opened is open, and removes `app/` and `downloads/`; it
leaves `config/continue` (cn's sessions, logs and development data), the VS Code extension and Liminal's editor
configuration (each has its own Remove…). Your own `~/.continue` is never read or written by the CLI started here.

**A cn of yours** (`cn` on your PATH, npm's or the maker's script's) is said on the page and never run, read,
configured, replaced or removed from here; it updates itself through npm unless its `autoUpdateCli` is false. **cn is
never run to look**: every start of it sends (below), so its version is read from its `package.json`.

## Use…, Open… and Command…

Use… chooses one instance of an inference plugin's (what `serving` says, through the platform), a model, and four
options: **Context** (the tokens the model really has on that server; left empty, the server's word: the model's
listed context, else the instance's setting); **Tools** (auto: the server's word, yes where it says nothing; yes; no:
whether `capabilities: [tool_use]` is written); **Claude Code's hooks** (off, the default; on); **Commit trailer**
(on, cn's own way: it asks the model to end each commit message it writes with "Generated with Continue" and a
`Co-Authored-By: Continue` trailer; off: `CONTINUE_CLI_DISABLE_COMMIT_SIGNATURE=1` for it). A local instance that is
stopped is refused by Open… (not by Command…); one whose context nobody says is refused until Context is given.

For each start, Open… or Command…, the plugin writes under `config/continue` in its own folder (each file whole, a
part file renamed):

- the configuration of that choice, `configs/<plugin>-<instance>-<the first 12 hex digits of its text's sha256>.yaml`:
  one model and nothing else (no rules, MCP servers, docs or data destinations): Ollama as `provider: ollama` at its
  own base (cn adds `/v1` itself), llama.cpp's server, vLLM and any other as `provider: openai` at the instance's `/v1`
  address; roles chat, edit, apply; `contextLength` always written (cn takes 200,000 without it; it is cn's own budget
  and never reaches the server); `keepAlive: 300` for Ollama (read by the editor alone). The key is never in it:
  `apiKey: "${{ secrets.LIMINAL_SERVER_KEY }}"` names the variable, only when a key is kept (cn would send a missing
  secret's name to its maker's API base); `"none"` for an OpenAI-compatible server without one. Every scalar is a
  JSON string, which YAML reads as its own double-quoted one. Another server, model, context, tools or key is another
  file, and the same choice the same one, written again; the newest 16 are kept, an older one of the plugin's is
  removed (a line that names it then fails to start cn: it never starts it with another configuration);
- in cn's global folder for that setting of Claude Code's hooks, `global` (off) or `global-hooks` (on):
  `index/globalContext.json` with `"autoUpdateCli": false`, what else it holds kept (one that does not parse is
  written anew: cn deletes such a file and its self-update is on again), and `settings.json`, cn's own hook settings:
  `"disableAllHooks": true` in `global`, left out in `global-hooks`, what else each holds kept.

So the lines Command… shows (and Open… where it shows lines) keep meaning the choice they were shown for: a later
Use…, Open… or Command… writes other files, never changes theirs. What Command… writes is what its own lines name; the
one thing it removes is a configuration of the plugin's older than the newest 16.

Then `node <cli>/dist/cn.js --config <that file> --ask Fetch` is started in your folder with:

- `CONTINUE_GLOBAL_DIR` = `config/continue/global` (or `global-hooks`): its sessions, logs, development data,
  `permissions.yaml` and state live in the plugin's folder, not in your `~/.continue` (each of the two keeps its own);
- `CONTINUE_METRICS_ENABLED` = `0`: its OpenTelemetry metrics forbidden (and every `OTEL_*` dropped);
- `CONTINUE_CLI_AUTO_UPDATED` = `true`: its self-update (`npm i -g` with the npm on your PATH) stopped without
  depending on a file it may delete;
- `CONTINUE_API_BASE` = `http://127.0.0.1:9/`: the base of its other calls to its maker (a default configuration, a
  secret's name it cannot find, serve mode) is a closed port of this machine, which a folder's `.env` cannot change;
- `CONTINUE_CLI_DISABLE_COMMIT_SIGNATURE` = `1`, only when Commit trailer is off (one of yours is dropped with every
  `CONTINUE_*` name, so Use… is where it is set);
- `LIMINAL_SERVER_KEY` = the instance's key, when one is kept: handed over here alone, never on the command line, in a
  file, a log or an answer.

Dropped from its environment: every pair of Liminal's and every `LIMINAL_*` name (the base), and the hosted providers'
and the tools' own variables (`DROP`: `ANTHROPIC_*`, `OPENAI_*`, `GEMINI_*`, `OLLAMA_*`, `OTEL_*`, `CONTINUE_*` and the
rest). What it does not name reaches it as in your own terminal (a `GITHUB_TOKEN`, cloud credentials), and a kept key
sits in its environment, where a command its agent runs can read it.

Open… on Windows with a desktop opens a console window of its own (CREATE_NEW_CONSOLE, held by `python -m
liminal_libs.console hold` so you can read how it ended; closing it ends cn). Anywhere else (Linux, a WSL
distribution, a platform without a desktop) and on Command… the answer is the lines to paste into a terminal of yours
(PowerShell's or sh's): they unset what is dropped, set the variables, change to the folder and start cn, the key as
the placeholder `<the key kept for it>` for you to type.

## Before you use it

The page says, in a table of its own and (shorter) in Open…'s confirmation:

- **End of life**, as above.
- **What cn sends at every start, with no switch**: cn asks `api.continue.dev/cn/info` for its newest version and
  sends an id with it, a SHA-256 of this machine's MachineGuid (Linux: of its machine-id). The address is a literal in
  cn's own source (`extensions/cli/src/version.ts`, lines 38-44, called when the module loads at line 65, at the
  commit `d3f60ba9dd3fb5bfd3c91d6fbb41ce1aa768db45` that 1.5.47 was built from; read from that source, not run):
  `CONTINUE_API_BASE` does not move it, and only blocking that host stops it. Nothing else goes to its maker from what
  is started here (metrics forbidden, the automatic self-update off twice, its configuration given, its API base
  closed). Its `/update` command is yours to run: Run update there installs the newest cn with the `npm` on your PATH
  and your own npm settings, into that npm's global folder, never into this plugin's copy, and then starts this copy
  again (`UpdateService.performUpdate`, `npm i -g @continuedev/cli`, at the same commit).
- **Claude Code's hooks**: cn runs the hooks of `~/.claude/settings.json` and of the folder's `.claude` and `.continue`
  settings files beside its own, without asking. Off by default from here (its own settings file says
  `disableAllHooks`, which switches off every one of them); on under Use…. It still loads the folder's `.claude/skills`
  and reads its `AGENTS.md` (else `AGENT.md`, `CLAUDE.md`, `CODEX.md`).
- **It acts as you**: its tools run with your rights. In its normal mode Edit, MultiEdit, Write and Bash ask each time
  (on Windows Bash is `powershell.exe -ExecutionPolicy Bypass`), and Fetch asks too (`--ask Fetch`: out of the box it
  fetches any address without asking). Shift+Tab switches to plan mode, where Bash and Fetch run without asking, and to
  auto mode, where every tool does: those modes override every flag. "Continue + don't ask again" is kept in the
  `permissions.yaml` of its global folder for the choice made.
- **Its own folder** (one for each setting of Claude Code's hooks), and that cn reads the opened folder's `.env` into
  its environment for every variable not set already.
- **Commits**: cn asks the model to end each commit message it writes with "Generated with Continue" and a
  `Co-Authored-By: Continue <noreply@continue.dev>` trailer (`systemMessage.ts`, lines 222-229, at that commit), unless
  `CONTINUE_CLI_DISABLE_COMMIT_SIGNATURE` is set: Commit trailer under Use… sets it; one of your own is not read from
  here, since every `CONTINUE_*` name is dropped.
- **The editors**: VS Code's final extension from the Editor extension table; JetBrains left out (its last build,
  1.0.67, predates the telemetry removal and its maker points to cn instead).
- **Programs it starts by itself**: REG.exe (Windows) or sh (Linux) for the machine's id at every start, `git`,
  `git-ai --version`, `rg --version`, and `npm --version` under `/info`.
- **Node.js**: 20.20.2, the newest of its line and a security release, though Node.js 20 reached its end of life on
  2026-04-30.
- For the instance chosen: **plain http** to another machine (prompts and code can be read on the way); **the model's
  tools** when its server does not list it as calling them; **the context** cn keeps (yours or the server's word) and,
  when the one you typed is larger than the server's, both numbers and what that server does once cn sends more than
  it holds, read in each server's source at its plugin's pin: Ollama leaves out the oldest messages without a word
  (0.40.16, `server/prompt.go`, `chatPrompt`), vLLM refuses each request with an error (0.33.0,
  `entrypoints/serve/utils/api_utils.py`, `get_max_tokens`), and so does llama.cpp's server (b12359,
  `tools/server/server-context.cpp`); **a cn of yours** when one is on your PATH.

## The editor

The Editor extension table (below the model servers) shows VS Code's command, Continue's extension and Liminal's
configuration for the editor, looked at by their files alone, again at most every 30 s while the page is shown and on
Read again: `code` on PATH; a folder `continue.continue-<version>[-<platform>]` with its `package.json` in VS Code's
extensions folder (`VSCODE_EXTENSIONS`, else `~/.vscode/extensions`), one VS Code marked obsolete left out;
`~/.continue/configs/liminal.yaml`. Its buttons:

- **Install Continue for VS Code…** (a job, the licence asked a second time): its package for this VS Code's platform
  (`win32-x64` 74,469,463 bytes, `win32-arm64`, `linux-x64` 79,836,678, `linux-arm64`, `linux-armhf`, `alpine-x64` on a
  musl x64 Linux) downloaded from Open VSX (`open-vsx.org/api/Continue/continue/<target>/2.0.0/file/...`, sent on to
  `openvsx.eclipsecontent.org`), checked against the sha256 pinned here (the same both Open VSX and the Visual Studio
  Marketplace publish for it), then `code --install-extension <the file> --force`. VS Code itself then asks its
  gallery (the Visual Studio Marketplace, for Microsoft's VS Code) for the extension's details, as it does after any
  install from a file (its `InstallExtensionInProfileTask` calls `updateMetadata`, which asks the gallery and ignores
  a failure: microsoft/vscode's source, read 2026-11-18); the confirmation and the card say so. VS Code does not update
  an extension installed from a file by itself (its own page says so). Refused: no `code` here; under Linux a `code` on
  another system's drive (Windows' own, seen from WSL) or VS Code's remote server under `~/.vscode-server` (the
  extension runs on the Windows window's side: install it from the Windows platform); 2.0.0 there already; no package
  pinned for this platform; on Windows, a path that holds a character cmd.exe reads as its own (`code.cmd` is a batch
  file).
- **Remove it from VS Code…** (asked twice): `code --uninstall-extension Continue.continue`. Your `~/.continue` stays.
- **Write Liminal's configuration…**: `~/.continue/configs/liminal.yaml`, the text of cn's configuration named
  "Liminal: <server> <model>", which the extension (1.2.22 and newer) offers in its configuration picker; cn never reads
  that folder. It is the one file the plugin writes among Continue's own: the editor takes no switch and reads no
  environment. Its first line says it is Liminal's. Refused: nothing chosen; a server with a key (the editor reads none
  from the environment, and this plugin writes none into a file); `~/.continue` on another system's drive; a
  `liminal.yaml` there whose first line does not say it is Liminal's (left as it is).
- **Remove Liminal's configuration…**: that file deleted, nothing else under `~/.continue` touched; refused for a file
  that is not there or not Liminal's.

## Its API

Four cards (`apis.py`, every address read on 2026-11-18): **Continue CLI (cn)** (its quickstart, configuration, TUI,
tool permissions and headless pages; the repository, the CLI as 1.5.47 was built from it and its `version.ts`; its npm
page), **Continue config.yaml** (the reference, model roles, the Ollama, llama.cpp and OpenAI-compatible provider pages,
rules), **Continue for VS Code** (the maker's install page, VS Code's command-line and Extension Marketplace pages, its
Marketplace and Open VSX listings) and **Node.js and npm** (Node's command-line page of v20.20.2, its release folder,
npm 10's folders, install and config pages). Each says its parts and calls, which the plugin uses and which it does not
(`cn -p`, `cn serve`, `cn --version`, the self-update, `code --list-extensions`). `api_facts` says what is installed,
what it is started against and what VS Code holds, asking nothing.

## From the command line

```
python -m plugin_platform_continue status | command [FOLDER] | install [--force] | uninstall [--force]
    | extension-install [--force] | extension-remove [--force] | editor write|remove
```

The same hooks as the page; `--force` accepts what the page asks a second time. The model servers are those the
installed inference plugins hold, asked directly as the platform would ask them (`Lent`). On Linux the login keeps a
pair only until the platform restarts (liminal-libs' `EnvironmentLogin`): the page says so.

## Decisions taken in this build, and departures from the plans

The plans are `A-harness.md` 4.0 and 4.3 with `A-revisions.md` and the review of the figures (`fix-figures.json`,
findings 24 to 29 and 35), which bind them:

- **Node.js 20.20.2, not 20.20.1** (findings 27, 35): 20.20.2 (2026-03-24) is a security release of the same line with
  the same npm 10.8.2, and the maker's floor (20.20.1, its scripts, `.nvmrc` and the extension's manifest) admits it.
  Linux takes the `.tar.xz`, the smaller archive.
- **The VS Code extension is installed from its pinned package** (finding 28, its first way): downloaded from Open VSX
  and checked against its sha256 here, then `code --install-extension <file> --force`, in place of the plan's
  `code --install-extension Continue.continue@2.0.0 --force` (VS Code fetching it unpinned). VS Code then leaves it
  as it is: no update by itself. Open VSX rather than the Marketplace because its download address names the version
  and the platform alone, where the Marketplace's asset address carries a build number of its own; the file is the
  same on both (equal sha256 on all eight packages).
- **npm's tree is resolved on the day** (finding 28): npm checks the registry's sha512 of each package; the CLI's own
  sha512 is compared with the pin from npm's lock file before the install is put in use. No lock file of the plugin's
  own in this version. The parts say "the packages npm resolves for it on the day", not "its four dependencies".
- **Claude Code's hooks are a choice under Use…, off by default** (finding 24): the plan said they had no switch; cn's
  source has one (`disableAllHooks` in its global folder's `settings.json`, which the plugin owns). Off is the
  tightening A.12 asks for (a cloned repository's `.claude/settings.json` would run commands without asking); on is
  yours to choose.
- **The version request is said as sent, and `CONTINUE_API_BASE` still points at a closed port** (finding 26,
  A-revisions M8): the request's address is a literal, so the variable cannot switch it off and the page does not say
  it does; the variable closes cn's other calls to its maker and keeps a folder's `.env` from setting them.
- **`CONTINUE_CLI_AUTO_UPDATED`** is set beside `autoUpdateCli` false (finding 29).
- **Fetch's words** are those of finding 25: it asks in cn's normal mode, and Shift+Tab leaves that mode.
- **`npm_config_registry`** is named to npm (not in the plan): with your npm configuration left out, the registry is
  the public one whatever your environment says.
- **A server that says no context is refused** until Context is given (H 4.0), and `contextLength` is always written
  (finding 35: cn otherwise takes 200,000).
- **The Tools option and "The model's tools" row** (OpenCode's in H 4.1) are taken for Continue too: cn's agent acts
  through tools.
- **The refusals of a folder on another system's drive and of a stopped instance** are the base's (A-revisions S1),
  not the plugin's own.
- **`READ_HOOKS = ()` and `SERVICE_HOOKS = ()`** are declared; `ASKS` and `KEEPS` are the harness's.
- `VERIFIED` is 2026-11-18, the day the links were read again (the plan named 2026-11-16).

After the build's review (2026-11-18), before it landed:

- **npm is run without any setting of yours** (`NPM_DROP`, above): every `npm_config_*` in any case, `NODE_*`, the
  proxy variables and `OPENSSL_CONF` used to reach it, so TLS checks could be off, another registry or global mode in
  use, or code loaded into npm. The drop is the install's npm alone (`dropped()`, while that command runs): cn, VS
  Code's command and the rest keep the base's drop.
- **A lock that records no sha512 puts nothing in use**: the CLI used to be put in use with a line saying its sha512
  was not compared, against the install's words; now `Package.checked` always holds.
- **A configuration file for each choice and a global folder for each setting of Claude Code's hooks**: lines kept
  from Command… (or shown by Open… on Linux) used to start cn against whatever a later start wrote into the one
  `config.yaml`, with the key typed for their own server and the hooks of a later choice. The newest 16 configurations
  are kept. A setting of the hooks keeps its own sessions, logs and permissions: the cost of lines that cannot change
  meaning.
- **Commit trailer under Use…**: cn's switch for the trailer, `CONTINUE_CLI_DISABLE_COMMIT_SIGNATURE`, is offered as
  an option, since the `CONTINUE_*` drop takes away a setting of your own; on, cn's own way, by default.
- **Words**: the licence names what npm brings for this platform (libvips under LGPL-3.0-or-later among them); the
  context row says what each server does past its context (Ollama cuts, vLLM and llama.cpp's server refuse); the
  self-update words name `/update`; the extension's words name VS Code's own ask of its gallery; the folders are
  written with this system's separators.

## Not yet confirmed by a real run

Nothing was installed, downloaded or started while this plugin was built. What only a real run shows, for the user's
own clicks on their platform after it lands:

1. Node.js 20.20.2's archives hold `node.exe` and `node_modules/npm/bin/npm-cli.js` (Windows) or `bin/node` and
   `lib/node_modules/npm/bin/npm-cli.js` (Linux) under one top folder: read from Node's packaging scripts, never from
   an archive.
2. npm 10.8.2 run as `node npm-cli.js install --prefix <folder> ...` by these variables installs into
   `<folder>/node_modules/@continuedev/cli`, writes `<folder>/package-lock.json` with the CLI's `integrity` (if it does
   not, the install puts nothing in use, in words), and takes `--no-update-notifier`; that it runs as it should with
   none of your npm or Node.js settings in its environment (on a network that needs no proxy); that `--ignore-scripts`
   costs nothing (no package states an install script); how long it takes, and the size on disk (the registry's
   figures sum to about 86 MB on Windows x64, 83 MB on Linux x64).
3. cn 1.5.47 starts from `node <cli>/dist/cn.js` with `--config <a path>` (no first-run question, no default
   configuration asked), takes `--ask Fetch`, honours `CONTINUE_GLOBAL_DIR`, `CONTINUE_METRICS_ENABLED=0`,
   `CONTINUE_CLI_AUTO_UPDATED` and `autoUpdateCli` false, resolves `${{ secrets.LIMINAL_SERVER_KEY }}` from its
   environment, and starts with `CONTINUE_API_BASE` at a closed port without trouble (read from its source, not run).
4. `disableAllHooks` in `CONTINUE_GLOBAL_DIR/settings.json` switches off every hook, those of `~/.claude/settings.json`
   included (read from `hookConfig.ts`); a `--config` file that is not there (one of the oldest, removed) ends cn's
   start with an error rather than another configuration (read from `configLoader.ts`: a path given is read as it
   is); `CONTINUE_CLI_DISABLE_COMMIT_SIGNATURE=1` leaves the trailer's request out of the model's instructions.
5. cn's interface in the console window `liminal_libs.console hold` opens on Windows, and in a terminal of yours from
   the pasted lines; its answers against each of llama.cpp's server, Ollama and vLLM through `provider: ollama` and
   `provider: openai` as written; that cn's request to `api.continue.dev` still gets an answer, and what it names.
6. `code --install-extension <the file> --force` installs the package without a question (it comes from a file, not
   signed by the Marketplace's way), VS Code leaves it un-updated, and `code --uninstall-extension Continue.continue`
   removes it; the extension's folder is named `continue.continue-2.0.0-<platform>`; Open VSX still sends the download
   on to `openvsx.eclipsecontent.org`; what VS Code's own ask of its gallery after the install sends and gets (the
   version of VS Code here may differ from the source read).
7. The extension offers `~/.continue/configs/liminal.yaml` in its configuration picker, and speaks Ollama's own API at
   its base with `contextLength` as `num_ctx`.
8. On Windows on arm64 under an x64 Python, the archives chosen by Python's word for the processor (x64) run there.

## Tests

`python -m pytest -q` (the library 1.62.0 on the path). Nothing in them starts a process, opens a socket or reaches the
network: a guard as the library's own (`tests/conftest.py`) fails a test that does; PATH, the platform, the login, http,
npm, VS Code's command, a window's process and the clock are stand-ins; Node's archive and the extension's package are
small ones made by the tests, pinned for that run. `test_contract.py` (the class contract, its icon, hooks and
declarations, no name imported and left unused), `test_apis.py` (the cards and the calls seen), `test_install.py`
(npm's environment with every setting of yours left out, a lock without the CLI's sha512, the licence for each
platform), `test_launch.py` (golden texts in `tests/data/`; lines shown for one server keep starting cn with it, the
newest configurations kept), `test_page.py`, `test_editor.py`, `test_main.py`, `test_readme.py`.
