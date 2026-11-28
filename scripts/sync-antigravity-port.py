#!/usr/bin/env python3
"""Build Antigravity's host-specific guidance around the shared portable engine."""
import json
from pathlib import Path
from skill_package import skill_files

ROOT = Path(__file__).resolve().parents[1]
source = ROOT / 'ports/claude/paper-figure'
target = ROOT / 'ports/antigravity/plugin/skills/paper-figure'
host_mode = (ROOT / 'ports/antigravity/image-mode.md').read_text(encoding='utf8').strip()
host_options = (ROOT / 'ports/antigravity/image-options-intro.md').read_text(encoding='utf8')


def replace_required(text, old, new, label):
    if old not in text:
        raise ValueError(f'Missing expected sync anchor ({label}): {old!r}')
    return text.replace(old, new)


expected = set()
for file in skill_files(source):
    relative = file.relative_to(source)
    if str(relative) == 'references/claude-environment.md':
        relative = Path('references/antigravity-environment.md')
    dest = target / relative
    expected.add(dest.resolve())
    dest.parent.mkdir(parents=True, exist_ok=True)
    if file.suffix in ('.md', '.py', '.mjs', '.json', '.txt', '.html', '.svg') or file.name == 'LICENSE':
        text = file.read_text(encoding='utf8').replace('claude-environment.md', 'antigravity-environment.md')
        if relative == Path('SKILL.md'):
            text = replace_required(text, '(Claude)', '(Antigravity)', 'SKILL title')
            text = replace_required(text, 'Claude environment and image-tool setup', 'Antigravity environment and image-tool setup', 'SKILL env link')
            text = replace_required(
                text,
                'This package works with Claude Code and Claude environments that expose code execution and file output.',
                'This package targets Antigravity (CLI, App 2.0, and IDE) with shell execution, file output and image inspection. It does not install a custom skill into the Gemini web app.',
                'SKILL host scope',
            )
            start = text.index('## Choose the image mode')
            end = text.index('## Reference routing', start)
            text = text[:start] + '## Choose the image mode\n\n' + host_mode + '\n\n' + text[end:]
            text = replace_required(
                text,
                '**Explicitly selected image-provider mode only:**',
                '**Built-in or explicitly selected image-provider mode:**',
                'SKILL draft step',
            )
        elif relative == Path('package.json'):
            data = json.loads(text)
            data.update(name='paper-figure-antigravity', description='Portable editable paper-figure engine for Antigravity (CLI, App & IDE)')
            text = json.dumps(data, indent=2) + '\n'
        elif relative == Path('references/antigravity-environment.md'):
            text = replace_required(text, '# Claude environment and image tools', '# Antigravity environment and image tools', 'env title')
            text = replace_required(
                text,
                'Default to direct native authoring without provider onboarding.',
                'Default to the session’s available built-in image capability without provider onboarding.',
                'env default route',
            )
            text = replace_required(
                text,
                '2. Reuse an existing explicit image-provider choice; otherwise follow the default image workflow.',
                '2. Reuse an existing explicit image-provider choice; otherwise use the current session’s built-in image capability—either the direct `generate_image` tool (Antigravity CLI) or the built-in `image-generator` subagent via `invoke_subagent` (Antigravity App/IDE)—with host authentication. A local dependency check cannot establish native tool or subagent access.',
                'env host check',
            )
            text = replace_required(
                text,
                '## Apply the selected mode\n',
                '## Apply the selected mode\n\nFor the default built-in path, save and inspect the full composition draft before native authoring (for example using `read_file` on the saved image), retain the actual prompt and transfer decisions, and compare it with the saved-PPTX render. If the host tool or subagent fails, explain that failure and discuss retry/supplied-image/direct-native paths as appropriate; do not introduce an unrequested API integration.\n',
                'env selected mode',
            )
            start = text.index('Claude API skill containers may prohibit')
            end = text.index('\n## Evidence', start)
            text = text[:start] + (
                'Install the containing plugin according to your Antigravity surface:\n'
                '- **Antigravity CLI (`agy`)**: run `agy plugin install /path/to/plugin`; its bundled skill is staged under `~/.gemini/antigravity-cli/plugins/paper-figure/skills/paper-figure/`. Use `agy plugin list`, or `/plugin` and `/skills` in the TUI, to inspect discovery and invoke `/paper-figure`.\n'
                '- **Antigravity App 2.0 / IDE**: copy the plugin directory (`plugin.json`, `assets/`, `skills/`) to `~/.gemini/config/plugins/paper-figure/` (user-wide) or `.agents/plugins/paper-figure/` (project-scoped). It loads automatically on the next turn and can be toggled in Customizations.\n'
                '- **Workspace precedence**: Antigravity reads workspace `.agents/skills/` (shared with Codex) ahead of user-level plugins. Avoid loading the Codex edition there in an Antigravity project because it requires Codex’s runtime; check the loaded entry point whenever both editions exist.\n'
                '- **Legacy / enterprise Gemini CLI**: Gemini CLI does not read `plugin.json`; copy `skills/paper-figure/` directly into your Gemini CLI skills directory if needed.\n'
                '\nThis package targets Antigravity (CLI, App & IDE), not the Gemini web app.\n'
            ) + text[end:]
            text = replace_required(text, 'a Claude-host run', 'an Antigravity agent run', 'env run scope')
            end = text.index('Installation guidance and capability limits were checked')
            text = text[:end] + 'Host guidance: [Antigravity plugins](https://www.antigravity.google/docs/plugins?tab=cli) and [Agent Skills](https://www.antigravity.google/docs/skills). Follow your Antigravity surface’s actual activation and execution permissions.\n'
        elif relative == Path('references/image-options.md'):
            text = host_options
        elif relative == Path('references/image-first.md'):
            text = replace_required(
                text,
                'when the user explicitly selects an available image provider',
                'when using the built-in Antigravity image capability or an explicitly selected image provider',
                'image-first intro',
            )
            text = replace_required(
                text,
                '2. Use the actual provider explicitly selected by the user',
                '2. Use the current session’s built-in image capability (`generate_image` in Antigravity CLI or the `image-generator` subagent in Antigravity App/IDE) by default, or the actual provider explicitly selected by the user',
                'image-first step 2',
            )
        text = text.replace('or assume Claude Code includes cloud document tools.', 'or assume an Antigravity login includes cloud document tools.')
        text = text.replace('Claude setup', 'host setup').replace('Claude environment setup', 'portable environment setup')
        text = text.replace('Do not assume Claude has a built-in bitmap-generation tool.', 'Resolve the current session’s actual image-generation tool or subagent.')
        dest.write_text(text, encoding='utf8')
    else:
        dest.write_bytes(file.read_bytes())

pruned = 0
for existing in sorted(target.rglob('*'), reverse=True):
    if any(p in {'node_modules', '__pycache__', '.venv', 'venv'} for p in existing.relative_to(target).parts):
        continue
    if existing.is_file() and existing.resolve() not in expected:
        existing.unlink()
        pruned += 1
    elif existing.is_dir() and not any(existing.iterdir()):
        existing.rmdir()

print(f'Synchronized {len(skill_files(target))} Antigravity skill files (pruned {pruned} stale files).')
