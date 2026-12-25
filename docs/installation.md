# Install Paper Figure

Use a local checkout or the ZIP files from the desired revision to test unreleased changes. Remote commands follow the published branch. The CLI and plugin installation records below predate version 2.

Codex and Claude use the [skills CLI](https://github.com/vercel-labs/skills), requiring Node.js **22.20+** and Git. Antigravity uses its plugin bundle (`agy plugin install` for Antigravity CLI, or copying the plugin folder for Antigravity App 2.0 / IDE). The commands fetch files from GitHub without a manual ZIP download.

## Public installation

[Paper Figure](https://github.com/JYS1025/paper-figure) is a public repository. The installation commands below work without a GitHub account, access token or GitHub CLI. Install Git and the prerequisites for your chosen edition first. Your agent’s own account and runtime requirements still apply.

## Choose an edition

### Codex and Claude Code

Run from the project where you want to use the skill:

```sh
# Codex
npx --yes skills@1.7.0 add https://github.com/JYS1025/paper-figure/tree/main/skills/paper-figure --agent codex --copy

# Claude Code
npx --yes skills@1.7.0 add https://github.com/JYS1025/paper-figure/tree/main/ports/claude/paper-figure --agent claude-code --copy
```

`skills@1.7.0` is the installer version, not a Paper Figure release. The exact subdirectory and `--copy` matter: both editions are called `paper-figure`, but their authoring engines differ. A shared canonical symlink can replace the other edition. A repository-root install does not select the correct engine for each agent.

By default, Codex installs in `.agents/skills/paper-figure` and Claude in `.claude/skills/paper-figure`. Add `--global` for `~/.agents/skills/paper-figure` or `~/.claude/skills/paper-figure`. The `--yes` immediately after `npx` accepts downloading the CLI; a second `--yes` at the end skips the skill installation confirmation. The installer supports `DISABLE_TELEMETRY=1` or `DO_NOT_TRACK=1`.

See the official [Codex skill locations](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) and [Claude skill locations](https://code.claude.com/docs/en/skills#where-skills-live).

### Antigravity (CLI, App 2.0 & IDE)

Google announced the [transition from Gemini CLI to Antigravity CLI](https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/) in May 2026. The Google host targeted by this project is **Antigravity** (both **Antigravity CLI (`agy`)** and **Antigravity App 2.0 / IDE**). Antigravity’s built-in image capability (`generate_image` in CLI, or the built-in `image-generator` subagent in App/IDE) is the default when available.

Clone the repository once (or reuse an existing checkout):

```sh
git clone https://github.com/JYS1025/paper-figure.git paper-figure
```

**Antigravity CLI (`agy`)** — install [Antigravity CLI](https://antigravity.google/docs/cli/install), then:

```sh
agy plugin install ./paper-figure/ports/antigravity/plugin
agy plugin list
```

This uses the documented [local plugin installation](https://www.antigravity.google/docs/plugins?tab=cli) and stages the bundle under `~/.gemini/antigravity-cli/plugins/paper-figure/`. In a new session, inspect `/plugin` or `/skills`, then invoke `/paper-figure`.

**Antigravity App 2.0 / IDE** — copy the plugin directory (`plugin.json`, `README.md`, `LICENSE`, `assets/logo.svg`, and `skills/paper-figure/`) to either your user plugins folder or a specific workspace:

```sh
# User-wide (all workspaces)
mkdir -p ~/.gemini/config/plugins
cp -R ./paper-figure/ports/antigravity/plugin ~/.gemini/config/plugins/paper-figure

# Project-scoped (single workspace)
mkdir -p .agents/plugins
cp -R ./paper-figure/ports/antigravity/plugin .agents/plugins/paper-figure
```

The plugin activates automatically on the next turn and appears on the Customizations page with its icon and suggested prompts.

**Legacy / enterprise Gemini CLI:** Gemini CLI does not load `plugin.json`; if you need to use the portable skill there, copy `ports/antigravity/plugin/skills/paper-figure/` directly into your Gemini CLI skills directory. (This package does not install a custom skill into the Gemini web app.)

**Workspace precedence note:** Antigravity discovers workspace `.agents/skills/` ahead of user-level plugins, and Codex shares `.agents/skills/`. If a project already has the Codex edition of `paper-figure` at `.agents/skills/paper-figure/`, check the loaded skill path and avoid loading the Codex edition in Antigravity because it requires Codex's runtime. The repository's existing `.agents/skills` link is for Codex development.

## Verify and update

Confirm the installed entry point matches your edition. Invoke `paper-figure` in Codex, `/paper-figure` in Claude Code or Antigravity CLI, or ask Antigravity App / IDE directly. Start a new session (or next turn in App/IDE) if it is not visible.

For **Codex/Claude**, back up edits made inside the installed skill, then rerun its exact edition-specific `add` command with the same scope and `--copy`. This replaces the copy. Avoid name-only bulk updates when different editions share the skill name.

For **Antigravity**, back up changes made inside the installed plugin, update your checkout, then reinstall:

```sh
git -C paper-figure pull --ff-only

# Antigravity CLI
agy plugin uninstall paper-figure
agy plugin install ./paper-figure/ports/antigravity/plugin

# Antigravity App 2.0 / IDE (user-wide install)
rm -rf ~/.gemini/config/plugins/paper-figure
cp -R ./paper-figure/ports/antigravity/plugin ~/.gemini/config/plugins/paper-figure
```

The commands follow `main`. For a repeatable Codex/Claude install, replace `main` in the source URL with a commit SHA or tag. For Antigravity, check out the desired revision before installing the local plugin.

The earlier [installation verification record](cli-install-validation.json) checks remote installation of Codex and Claude into an isolated project. The [portable-mode validation record](portable-image-validation.json) separately records Antigravity manifest/skill validation, packaged-engine execution and optional image-client tests. These checks do not establish an end-to-end agent figure run.

## Runtime and image setup

All three editions start from the scientific source and code. Direct SVG can be authored with no PowerPoint dependency. Only a requested [image workflow](claude-image-generation.md) calls for image tools. No image credentials are checked during ordinary use. Installation places files and leaves runtime dependencies to the host.

| Goal | Tools |
|---|---|
| Build an SVG using the examples | Recent Node.js LTS. `node examples/chirp.mjs OUT` or `node examples/coarsening.mjs OUT svg` |
| Inspect SVG | Python 3.10+ with `lxml`. Run `python3 scripts/svg.py FILE.svg` |
| Preview SVG | Python with `lxml` and Pillow plus Node with `sharp`. Use `NODE_PATH` for a shared installation |
| Build PPTX | Codex host with Presentations and Artifact Tool, or PptxGenJS in either portable edition. Both use Python with `lxml` and Pillow |
| Review PPTX | LibreOffice with Poppler, plus `pdfplumber` for measured text. A compatible saved-file renderer can supply an independent preview |

In a portable skill directory, `node scripts/preflight.mjs --svg` checks the local SVG proof tools and `node scripts/preflight.mjs` checks slide authoring. When packages are missing, use available host packages first. For allowed local installs, see the [Claude environment](../ports/claude/paper-figure/references/claude-environment.md) or [Antigravity environment](../ports/antigravity/plugin/skills/paper-figure/references/antigravity-environment.md). For Codex, see [runtime and finalization](../skills/paper-figure/references/codex-environment.md). Confirm capabilities in the actual host before reporting success.

## ZIP installation

[Codex](../output/paper-figure-skill.zip) and [Claude](../output/paper-figure-claude-skill.zip) ZIPs contain `paper-figure/SKILL.md`. Extract into the selected skill directory. In claude.ai, upload the Claude ZIP in an environment that supports custom skills, code execution and file creation.

The [Antigravity plugin ZIP](../output/paper-figure-antigravity-plugin.zip) contains `paper-figure/plugin.json`, `paper-figure/README.md`, `paper-figure/LICENSE`, `paper-figure/assets/logo.svg`, and `paper-figure/skills/paper-figure/`. Extract it and either install via CLI or copy into the App/IDE plugins folder:

```sh
# Antigravity CLI
agy plugin install /path/to/extracted/paper-figure

# Antigravity App 2.0 / IDE (user-wide)
mkdir -p ~/.gemini/config/plugins
cp -R /path/to/extracted/paper-figure ~/.gemini/config/plugins/paper-figure
```

## Troubleshooting

| Symptom | Next step |
|---|---|
| Repository not found or authentication failed | Open the [public repository](https://github.com/JYS1025/paper-figure) and check the source URL, network/proxy settings and Git URL rewrites. Public read access does not require a token. |
| Clone times out | Check network/proxy settings; use an existing checkout when available. |
| Wrong authoring engine | Check the loaded entry-point path. Install the edition-specific directory; check for an existing `.agents/skills/paper-figure` collision in Antigravity. |
| Old edits disappear after update | Restore your backup; installation replaces the selected copy. |
| Skill is missing in claude.ai | Local CLI installation does not upload a cloud account skill; use the Claude ZIP. |
| Host image tool is unavailable | Continue direct drawing. If the imagery itself was requested, identify any missing asset and keep that scope explicit. |

For an existing checkout, Codex/Claude also accept local source paths:

```sh
npx --yes skills@1.7.0 add /path/to/paper-figure/skills/paper-figure --agent codex --copy
npx --yes skills@1.7.0 add /path/to/paper-figure/ports/claude/paper-figure --agent claude-code --copy
```
