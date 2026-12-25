#!/usr/bin/env python3
"""Verify archive contents and execute each edition in a fresh folder with the selected local runtime."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

from skill_package import skill_files, validate_references

ROOT = Path(__file__).resolve().parents[1]
EDITIONS = {'codex': ROOT/'docs/validation/codex-package.json',
            'claude': ROOT/'ports/claude/port-manifest.json',
            'antigravity': ROOT/'ports/antigravity/port-manifest.json'}
EXAMPLES = ('coarsening', 'token-encoding', 'chirp', 'neighborhoods', 'tracking-ablation', 'style-proof')
DUAL = ('coarsening', 'token-encoding', 'neighborhoods', 'style-proof')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify_contents(work, edition, manifest):
    plugin = edition == 'antigravity'
    live = ROOT/manifest['port']
    package = ROOT/manifest['zip']
    if sha(package.read_bytes()) != manifest['zipSha256']:
        raise ValueError(f'Stale archive hash for {package}')
    with zipfile.ZipFile(package) as z:
        expected = {'paper-figure/'+part: value for part, value in manifest['packageFileHashes'].items()}
        if sorted(expected) != sorted(z.namelist()):
            raise ValueError(f'Unexpected archive members in {edition}')
        for key, digest in expected.items():
            path = Path(key)
            if path.is_absolute() or '..' in path.parts or '\\' in key or sha(z.read(key)) != digest:
                raise ValueError(f'Unexpected archive entry {key}')
        z.extractall(work)
    root = work/'paper-figure'
    skill = root/'skills/paper-figure' if plugin else root
    local = {p.relative_to(live).as_posix(): sha(p.read_bytes()) for p in skill_files(live)}
    source = ROOT/manifest['source']
    canonical = {p.relative_to(source).as_posix(): sha(p.read_bytes()) for p in skill_files(source)}
    if canonical != manifest['canonicalFileHashes']:
        raise ValueError('Shared skill manifest is stale')
    if local != manifest['portFileHashes']:
        raise ValueError(f'{edition} package is out of date')
    for rel, digest in manifest['packageFileHashes'].items():
        path = (ROOT/'ports/antigravity/plugin' if plugin else live)/rel
        if sha(path.read_bytes()) != digest:
            raise ValueError(f'Package differs from {rel}')
    validate_references(skill, skill_files(skill))
    return skill


def verify(env, work, edition, full):
    def run(*cmd):
        proc = subprocess.run(cmd, cwd=work, capture_output=True, text=True, env=env, timeout=120)
        if proc.returncode:
            raise RuntimeError(f'{cmd[1]} failed\n{proc.stdout[-950:]}\n{proc.stderr[-1750:]}')
        return proc.stdout

    manifest = json.loads(EDITIONS[edition].read_text(encoding='utf8'))
    skill = verify_contents(work, edition, manifest)
    python = env['FIGURE_PYTHON']
    node = env['FIGURE_NODE']
    result = {'archive': manifest['zip'], 'sha256': manifest['zipSha256'], 'files': manifest['zipFiles'], 'proofs': []}
    if full and edition != 'codex':
        run(node, skill/'scripts/preflight.mjs', '--svg')
        run(node, skill/'scripts/preflight.mjs')
    for name in EXAMPLES:
        target = work/'build'/name
        if name == 'style-proof':
            command = skill/'scripts/styles.mjs'
            browser = (skill/'assets/style-books.html').read_text(encoding='utf8')
            data = json.loads(browser.split('<script id="data" type="application/json">')[1].split('</script>')[0])
            if data != json.loads((skill/'assets/style-books.json').read_text(encoding='utf8')):
                raise ValueError('Offline style choices differ from the package')
            expected = {'kilosort4-f5'}
            found = run(node, command, 'list', 'Nature Methods', '--rule', 'join').splitlines()[1:]
            if {row.split()[0] for row in found} != expected:
                raise ValueError('Venue scope leaked or a case was lost')
            run(node, command, 'save', 'vggt-f2', '@overview', '--palette', 'sage-lavender', '--font', 'arial')
            saved = json.loads(run(node, command, 'show', '@overview'))
            if saved['palette']['colors']['sage']['fill'] != '#E3EFEB' or saved['evidence']['venue'] != 'CVPR':
                raise ValueError('Style receipt lost the chosen book or venue')
            run(node, skill/'examples/style-proof.mjs', '@overview', target, 'both' if full else 'svg')
            contract = target/'style-proof.contract.json'
            result['styleBooks'] = {k: len(data[k]) for k in ('venues', 'papers', 'presets', 'palettes', 'fonts', 'lines', 'scales')}
        elif name == 'tracking-ablation':
            folder = skill/'examples/tracking'
            target.mkdir(parents=True)
            run(python, folder/'draw_tracking.py', target/(name+'.svg'))
            contract = folder/'fixture.contract.json'
        else:
            args = [node, skill/f'examples/{name}.mjs', target]
            if name in DUAL:
                args.append('both' if full else 'svg')
            run(*args)
            contract = target/(name+'.contract.json')
        for ext in (['svg','pptx'] if full and name in DUAL else ['svg']):
            file = target/(name+'.'+ext)
            before = sha(file.read_bytes())
            if full:
                out = target/ext
                run(python, skill/'scripts/render.py', file, out, '--contract', contract)
                proof = json.loads((out/'render.json').read_text(encoding='utf8'))
                if proof['warnings'] or not proof['checksPassed'] or proof['sourceSha256'] != before:
                    raise ValueError(f"{edition} {name}.{ext} needs review: {proof['warnings']}")
                for stem in ('publication', 'slide', 'grayscale'):
                    if not (out/(stem+'-1.png')).is_file():
                        raise ValueError('Missing visual proof')
                inspect = json.loads((out/'inspect.json').read_text(encoding='utf8'))
                if ext=='pptx':
                    actual = json.loads((out/'printed-text.json').read_text(encoding='utf8'))
                    if not actual['available'] or not actual['pages']:
                        raise ValueError('Full verification requires PDF text measurements')
            else:
                inspect = json.loads(run(python, skill/'scripts/svg.py', file, '--contract', contract))
            if not inspect['passed'] or sha(file.read_bytes()) != before:
                raise ValueError(f'{edition} {file.name} failed integrity or semantic inspection')
            result['proofs'].append({'file': file.name, 'counts': inspect['slides'][0]['counts'],
                                     'checksPassed': True, 'rendered': full})
    for group, program, assets, total in (
            ('studies', 'patterns.py', 'design-patterns', 16),
            ('lineStyles', 'line_styles.py', 'line-styles', 3),
            ('typeColor', 'type_color.py', 'type-color', 9)):
        studies = work/'build'/assets
        run(python, skill/'examples'/program, studies)
        if (group == 'typeColor' and
                (studies/'index.html').read_bytes() != (skill/'assets'/assets/'index.html').read_bytes()):
            raise ValueError(f'{edition} differs from the type and color comparison')
        expected = {p.name for p in (skill/'assets'/assets).glob('*.svg')}
        if len(expected) != total or expected != {p.name for p in studies.glob('*.svg')}:
            raise ValueError(f'{edition} has an incomplete set of {assets}')
        result[group] = {}
        for name in sorted(expected):
            doc = studies/name
            original = skill/'assets'/assets/name
            if doc.read_bytes() != original.read_bytes():
                raise ValueError(f'{edition} derived drawing differs from {original.name}')
            if full:
                folder = studies/doc.stem
                run(python, skill/'scripts/render.py', doc, folder, '--pub-width-mm', '88.9')
                proof = json.loads((folder/'render.json').read_text(encoding='utf8'))
                if proof['warnings'] or not proof['checksPassed'] or proof['sourceSha256'] != sha(doc.read_bytes()):
                    raise ValueError(f'{edition} rendering failed for {doc.name}')
                inspect = json.loads((folder/'inspect.json').read_text(encoding='utf8'))
            else:
                inspect = json.loads(run(python, skill/'scripts/svg.py', doc, '--pub-width-mm', '88.9'))
            if not inspect['passed'] or inspect['warnings'] or not inspect['slides'][0]['counts']['text']:
                raise ValueError(f'{edition} failed check on {doc.name}')
            result[group][doc.stem] = {'sha256': sha(doc.read_bytes()), 'rendered': full}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full', action='store_true', help='Include both slide engines, renders and measured typography')
    parser.add_argument('--output', type=Path, help='New JSON report path')
    args = parser.parse_args()
    env = {**os.environ, 'FIGURE_NODE': os.environ.get('FIGURE_NODE') or shutil.which('node') or 'node',
           'FIGURE_PYTHON': sys.executable, 'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONNOUSERSITE': '1'}
    env.pop('PYTHONPATH', None)
    results = {}
    for edition in EDITIONS:
        with tempfile.TemporaryDirectory(prefix='paper figure '+edition+' ') as directory:
            results[edition] = verify(env, Path(directory), edition, args.full)
        print(edition, len(results[edition]['proofs']), 'masters and',
              len(results[edition]['studies']), 'studies,', len(results[edition]['lineStyles']), 'line styles and',
              len(results[edition]['typeColor']), 'color and type proofs verified')
    if args.output:
        with args.output.open('x', encoding='utf8') as f:
            json.dump(results, f, indent=2)
            f.write('\n')


if __name__ == '__main__':
    main()
