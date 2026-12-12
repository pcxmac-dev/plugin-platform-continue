# Changelog

## 0.2.0 (2026-12-12)

- D61 requires a verified desktop admin for Continue actions, installer jobs, status, refresh, model queries,
  command previews and the separate `api_facts` read. Hosted deployments refuse these requests. The page-only
  restrictions and confirmations still apply. The standalone CLI cannot authorize itself with `--force`.
- Check programs, arguments, folders, profiles, model contexts and addresses at use, including restored choices
  and defaults. Child processes inherit only the library's allowed desktop variables.
- Fetch the pinned Node.js archive and VS Code extension through `egress.safe_fetch` with bounded streams and
  no redirects. The extension now comes directly from the Open VSX package host.
- Requires `liminal-libs>=1.121.1`. CI uses that release. No dependency was added.

## 0.1.1 (2026-11-25)

Its own changes are asked only from the page (`PAGE_ONLY_HOOKS`, liminal-libs 1.66.0's word): the independent review's
finding PLT-H1, the sweep of every plugin's hooks that followed it, and the review of that sweep (2026-11-25). The
user, 2026-11-25, chose "Plugin releases": each plugin says which of its hooks only its page asks.

- **What only the page asks**: `extension_install`, `extension_remove` and `editor_config`. Another plugin's ask of
  one is refused (403), and so is an ask that names no asker; liminal-platform 0.34.0 refuses one over HTTP (401)
  unless its login shows that you are at the page. A platform that holds no login asks them as before. The 401 rests
  on the login's word that your browser is signed in, and a local login signs `secret` and `default` in with no
  password, so a program on this PC can sign itself in and ask them still: a proof that a program cannot make is the
  login's and the platform's to give, not this plugin's.
- **Before**, the platform handed an ask of any program on this PC (`POST /api/machines/continue/ask` or `/job`, with
  a header anyone can send and a Host the client chooses, no sign-in) straight to the hook it named, and a second
  confirmation is an argument the asker sets. `extension_install` with `[true]` downloaded Continue's extension and
  had VS Code install it; `extension_remove` with `[true]` had VS Code remove it; `editor_config` with `["write"]`
  wrote Liminal's configuration into `~/.continue/configs/`, and with `["remove"]` deleted it.
- **The harness's changes** (`install`, `uninstall`, `use`, `open`) are liminal-libs 1.99.0's to say, on `Harness`:
  this plugin names its own three alone, and the names add up along the class line. On an older library those are
  asked by anyone still.
- **As before**: the harness's reads (`present`, `status`, `refresh`, `command`, `ask_models`) are asked by anyone;
  this plugin adds none. The library floor stays 1.62.0: a library before 1.66.0 does not read the word, and
  liminal-platform 0.34.0 reads it from the plugin itself.
- Tests: `tests/test_who_asks.py`, through the library's own App over the stand-in VS Code and Open VSX: each of the
  three refused to another plugin and to no one, nothing downloaded, VS Code's command not run, no file written; the
  same three asked from the page, each done; the harness's reads answered to a plugin. A hook taken out of
  `PAGE_ONLY_HOOKS` fails it. Skipped on a library before 1.66.0.

## 0.1.0 (2026-11-18)

The first release: Continue as a harness of the platform's AI plugins (liminal-libs 1.62.0's `Harness`), drawn under
AI plugins, Harnesses, after OpenCode and Aider (`order = 522`), its icon Continue's own mark (`continuedev`).

- **Install, update and uninstall** of Continue's final CLI, `@continuedev/cli` 1.5.47, into the plugin's own folder,
  as a job with its size, hosts and licences said first (Continue's end of life among them, and what npm brings for
  this platform) and the licence accepted a second time: Node.js 20.20.2's archive (a copy of the plugin's own, never
  on PATH), checked against its pinned sha256, then the CLI by that Node's npm, with none of your npm or Node.js
  settings in its environment (`npm_config_*` in any case, `NODE_*`, the proxy variables, `OPENSSL_CONF`), no scripts,
  no audit, and the CLI's sha512 compared with the pin from npm's lock file before it is put in use (a lock that
  records none puts nothing in use). Nothing on a musl Linux. A cn of yours on PATH is said and never run.
- **Use…, Open… and Command…** against an inference plugin's instance (asked through the platform's `serving`): a
  configuration of one model for each choice, in a file of its own named by its server and its text's sha256 (the key
  named, never written; the newest 16 kept), cn's state with its self-update off and its own hook settings in a
  global folder for each setting of Claude Code's hooks, so lines shown for one choice keep starting cn with it;
  `cn --config <file> --ask Fetch` with its global folder moved there, its metrics forbidden, its self-update stopped
  twice, its maker's API base a closed port of this machine, and the hosted providers' keys and every pair of
  Liminal's dropped. Options: Context, Tools, Claude Code's hooks (off by default: `disableAllHooks`) and Commit
  trailer (on, cn's own way; off: `CONTINUE_CLI_DISABLE_COMMIT_SIGNATURE`).
- **Before you use it**: its end of life; the version request cn sends to api.continue.dev with a hashed id of this
  machine at every start, which has no switch, and what `/update` still does; Claude Code's hooks; that its tools ask
  in their normal mode only; where it keeps what; the commit trailer and its switch; the programs it starts by itself;
  its Node.js; and, for the instance chosen, plain http, the model's tools and the context with both numbers, and what
  that server does past its context, when the one typed is larger than the server's.
- **The editor**: Continue for VS Code 2.0.0 installed from its package for this platform, downloaded from Open VSX and
  checked against its pinned sha256, by VS Code's own command (a job; removed the same way, asked twice), VS Code's
  own ask of its gallery afterwards said; Liminal's configuration for it in `~/.continue/configs/liminal.yaml`, marked
  as Liminal's, never over a file of another's, never with a key; Windows' `code` seen from WSL and VS Code's remote
  server refused in words.
- **Its API**: four cards (cn, config.yaml, Continue for VS Code, Node.js and npm), every link read on 2026-11-18, and
  `api_facts`. It declares what it shares for the Internal API tab (`READ_HOOKS`, `SERVICE_HOOKS`,
  `INTERNAL_NOTES`; `ASKS` and `KEEPS` the harness's).
- `python -m plugin_platform_continue status | command | install | uninstall | extension-install | extension-remove
  | editor write|remove`.

Needs liminal-libs>=1.62.0. Not yet confirmed by a real run: see the README.
