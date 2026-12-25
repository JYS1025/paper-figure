#!/usr/bin/env python3
"""Sync shared files to both portable editions. Preserve the independently maintained host adapters."""
import argparse
import json
from pathlib import Path
from skill_package import skill_files, validate_references

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'skills/paper-figure'
CLAUDE = ROOT / 'ports/claude/paper-figure'
PLUGIN = ROOT / 'ports/antigravity'
ANTI = PLUGIN / 'plugin/skills/paper-figure'
CODEX_ONLY = {
    'agents/openai.yaml', 'references/codex-environment.md', 'scripts/codex-runtime.sh', 'scripts/powerpoint.mjs', 'scripts/runtime.mjs', 'assets/SOURCES.md',
    'examples/build-examples.mjs', 'examples/build-feedback-examples.mjs', 'examples/build-rich-examples.mjs',
}
PORTABLE = {
    'assets/SOURCES.md', 'examples/engine-smoke.mjs', 'scripts/powerpoint.mjs', 'scripts/preflight.mjs',
    'scripts/runtime.mjs', 'requirements.txt',
}


def expected_files():
    for file in skill_files(SOURCE):
        name = file.relative_to(SOURCE).as_posix()
        if name in CODEX_ONLY:
            continue
        for dest, host in [(CLAUDE, 'claude'), (ANTI, 'antigravity')]:
            data = file.read_bytes()
            if name in ('SKILL.md', 'references/authoring.md'):
                data = data.replace(b'codex-environment.md', f'{host}-environment.md'.encode())
            if name == 'SKILL.md' and dest == ANTI:
                data += b'\n' + (PLUGIN/'image-mode.md').read_bytes()
            yield dest/name, data
    for name in sorted(PORTABLE):
        data = (CLAUDE/name).read_bytes()
        if name == 'scripts/runtime.mjs':
            data = data.replace(b'claude-environment.md', b'antigravity-environment.md')
        yield ANTI/name, data
    pkg = json.loads((CLAUDE/'package.json').read_text(encoding='utf8'))
    pkg.update(name='paper-figure-antigravity', description='Editable research figures in SVG and PowerPoint for Antigravity')
    yield ANTI/'package.json', (json.dumps(pkg, indent=2)+'\n').encode()
    yield ANTI/'references/image-options.md', (PLUGIN/'image-options-intro.md').read_bytes()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Detect drift without modifying the working tree')
    args = parser.parse_args()
    changed = []
    for dest, data in expected_files():
        if dest.is_file() and dest.read_bytes() == data:
            continue
        changed.append(dest.relative_to(ROOT))
        if not args.check:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
    if args.check and changed:
        raise SystemExit('Portable skill drift:\n'+'\n'.join(map(str, changed)))
    for root in (SOURCE, CLAUDE, ANTI):
        validate_references(root, skill_files(root))
    print(f'Shared skill files in sync. Updated {len(changed)} files.')


if __name__ == '__main__':
    main()
