# Licence requirements: plugin-platform-continue

What the licences of this repository, and of what it uses, ask of anyone who copies, ships or runs it.

## This repository's code

Everything in this repository that is not listed under the next heading is Liminal's own code, released under the
BSD Zero Clause License (0BSD, SPDX `0BSD`). The full text is in [LICENSE](LICENSE). In short: use it for anything,
copy it, change it, ship it or sell it, with or without credit. There are no conditions, and there is no warranty.

The copyright holder (the Liminal authors, pcxmac-dev) may release future versions under a stricter licence if that
is ever needed. Every version already released stays 0BSD: what you have under 0BSD, you keep under 0BSD.

Outside contributions are accepted only under 0BSD, on terms that keep that freedom: by sending one, you release it
under 0BSD and agree that the copyright holder may release later versions, your contribution included, under a
stricter licence.

## Third-party parts in this repository

None. The files under `tests/data/` are Liminal's own (the config the plugin writes).

## Dependencies (installed, not included)

- **liminal-libs** (`liminal-libs>=1.62.0`): Liminal's own library (pcxmac-dev/liminal-libs). It is 0BSD under the same
  decision (D21) as this repository. Its own bundled parts and dependencies are listed in its LICENSE.md.
- **pytest** (the `dev` extra, for the tests only; not needed to run the plugin): MIT.

These are installed by pip beside this package. None of them is included in this repository. They are notice-only: if
you redistribute one, keep its licence notice with it.

## Software and services it drives

- **Continue CLI** (`cn`, `@continuedev/cli` 1.5.47, Continue Dev, Inc.): Apache-2.0. Continue is end of life: no
  security fixes will come.
- What npm brings with it (resolved on the day of the install): MIT (eight packages), BSD-3-Clause (fzf), Python-2.0
  (argparse), as the npm registry named them on 2026-11-16.
- **sharp**'s image library for your platform: Apache-2.0, with **libvips** inside it under LGPL-3.0-or-later. libvips
  is loaded by the Node.js process, not by Liminal; the LGPL binds whoever distributes it.
- **Node.js** 20.20.2 (the OpenJS Foundation), a copy of its own for cn: MIT plus the licences of what it bundles; its
  **npm** 10.8.2 is Artistic-2.0.
- **Continue for VS Code** (the VSIX 2.0.0, from Open VSX): Apache-2.0.
- **Visual Studio Code**'s `code` command, used to install and remove the extension: Microsoft's VS Code build is under
  the Microsoft Software License Terms (proprietary); Code - OSS and VSCodium are MIT. VS Code itself then asks the
  Visual Studio Marketplace about the extension, under its own terms.
- Not a licence matter, but said on the plugin's page: cn sends a SHA-256 of the machine id to Continue's version host
  at every start.

The model it talks to is served by a model-server plugin (Ollama, llama.cpp, vLLM, LMDeploy). Model weights carry their
own licences, and some (Llama, Gemma, older Qwen releases) restrict use: see that plugin's LICENSE.md and the model's
own card.

None of this is shipped by Liminal. You install it, or the plugin installs it on your machine when you ask, and you
accept its licence or terms. Liminal runs it as a separate program or talks to it through its API; nothing of it is
copied into this repository or linked into its code. So its licence puts no requirement on this repository's code. It
binds whoever installs, runs or redistributes that software.

Liminal's master licence summary: https://github.com/pcxmac-dev/liminal/blob/main/LICENSES.md
