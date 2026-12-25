#!/usr/bin/env python3
"""Inspect and render the saved SVG or PPTX. One new directory holds diagnostics and proofs."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from lxml import etree as ET
from PIL import Image

import contract as assertions
import flow_audit
import pptx
import print_audit
import svg


def write(path, data):
    with path.open('x', encoding='utf8') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def render_svg(args, source, out, width, expected_hash):
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected_hash:
        raise ValueError('Source changed after inspection')
    env = os.environ.copy()
    command = [args.node, str(Path(__file__).with_name('render-svg.mjs')), str(width), str(out/'slide-1.png')]
    result = subprocess.run(command, input=data, capture_output=True, timeout=90, env=env)
    if result.returncode:
        raise ValueError(result.stderr.decode(errors='replace'))
    return result.stdout.decode().strip()


def render_powerpoint(args, source, out, width, report, mm):
    if not (args.soffice or args.soffice_wrapper) or not args.pdftoppm:
        raise ValueError('LibreOffice and pdftoppm are needed. See references/authoring.md.')
    command = [sys.executable, str(Path(args.soffice_wrapper).resolve())] if args.soffice_wrapper else [args.soffice]
    if args.soffice_wrapper and not Path(args.soffice_wrapper).is_file():
        raise ValueError('Host wrapper does not exist')
    with tempfile.TemporaryDirectory(prefix='figure-render-', dir=out) as td:
        env = os.environ.copy()
        env['XDG_CACHE_HOME'] = td
        proc = subprocess.run([*command, '-env:UserInstallation='+Path(td).as_uri(), '--headless', '--convert-to',
                               'pdf', '--outdir', str(out), str(source)], capture_output=True, text=True, env=env, timeout=90)
        (out/'renderer.log').write_text(proc.stdout+proc.stderr, encoding='utf8')
        pdf = out/(source.stem+'.pdf')
        if proc.returncode or not pdf.exists():
            raise ValueError('LibreOffice conversion failed. See renderer.log.')
        subprocess.run([args.pdftoppm, '-png', '-scale-to-x', str(width), '-scale-to-y', '-1',
                        str(pdf), str(out/'slide')], check=True, timeout=90)
    measured = print_audit.measure(pdf, report, mm)
    write(out/'printed-text.json', measured)
    return {'renderer': 'LibreOffice → PDF → Poppler', 'rendererCommand': command, 'pdftoppm': args.pdftoppm,
            'measuredText': measured['available'], 'warnings': measured['warnings']}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source')
    p.add_argument('output_dir')
    p.add_argument('--contract', help='Optional independent assertions for the saved figure')
    p.add_argument('--pub-width-mm', type=float, help='Target manuscript width. Overrides the contract.')
    p.add_argument('--dpi', type=int, default=288, help='Detail proof density at publication width')
    p.add_argument('--node', default=os.environ.get('FIGURE_NODE', 'node'))
    p.add_argument('--soffice', default=os.environ.get('FIGURE_SOFFICE') or shutil.which('soffice') or shutil.which('libreoffice'))
    p.add_argument('--pdftoppm', default=os.environ.get('FIGURE_PDFTOPPM') or shutil.which('pdftoppm'))
    p.add_argument('--soffice-wrapper', default=os.environ.get('FIGURE_SOFFICE_WRAPPER'), help='Optional Python host wrapper')
    args = p.parse_args()
    source, out = Path(args.source).resolve(), Path(args.output_dir).resolve()
    spec = json.loads(Path(args.contract).read_text(encoding='utf8')) if args.contract else None
    kind = source.suffix.lower()
    if kind not in ('.pptx', '.svg'):
        p.error('Expected .svg or .pptx')
    module = svg if kind == '.svg' else pptx
    report = module.inspect(source, spec, args.pub_width_mm)
    canvas = report['sizePx']
    mm = args.pub_width_mm if args.pub_width_mm is not None else (spec or {}).get('publicationWidthMm', canvas[0]*25.4/96)
    assertions.positive(mm, 'publicationWidthMm')
    if args.dpi < 96:
        p.error('Choose --dpi of at least 96')
    preview_width = max(1, round(mm*96/25.4))
    detail_width = max(1, round(mm*args.dpi/25.4), math.ceil(canvas[0]))
    if detail_width**2*canvas[1]/canvas[0] > 80_000_000:
        p.error('Preview exceeds 80 megapixels. Check dimensions or reduce --dpi.')
    out.mkdir(parents=True, exist_ok=False)
    write(out/'inspect.json', report)
    errors, warnings = list(report['errors']), list(report['warnings'])
    if kind == '.pptx':
        validation = pptx.validate(source)
        write(out/'validate.json', validation)
        if not validation['passed']:
            errors.append('OOXML validation failed. See validate.json.')
        flow = flow_audit.audit(source)
        write(out/'flow.json', flow)
        for row in flow['connectors']:
            for reason in row['reviewReasons']:
                (errors if 'endpoint_offset' in reason else warnings).append(f"{row['name']}: {reason}")
        info = render_powerpoint(args, source, out, detail_width, report, mm)
        warnings.extend(info.pop('warnings'))
    else:
        if errors:
            raise ValueError('SVG inspection failed. See inspect.json.\n'+'\n'.join(errors[:12]))
        info = {'renderer': render_svg(args, source, out, detail_width, report['sha256'])}
    if hashlib.sha256(source.read_bytes()).hexdigest() != report['sha256']:
        raise ValueError('Source changed during rendering. Reinspect the saved file.')
    pngs = list(out.glob('slide-*.png'))
    if len(pngs) != len(report['slides']):
        raise ValueError('Unexpected rendered page count')
    for i in range(1, len(pngs)+1):
        matches = [f for f in pngs if re.fullmatch(rf'slide-0*{i}\.png', f.name)]
        if len(matches) != 1:
            raise ValueError('Missing rendered slide')
        with Image.open(matches[0]) as im:
            height = max(1, round(preview_width*canvas[1]/canvas[0]))
            preview = im.resize((preview_width, height), Image.Resampling.LANCZOS)
            preview.save(out/f'publication-{i}.png', dpi=(96, 96))
            preview.convert('L').save(out/f'grayscale-{i}.png', dpi=(96, 96))
    info.update({'sourceSha256': report['sha256'], 'canvasMm': [round(v*25.4/96, 3) for v in canvas],
                 'publicationWidthMm': mm, 'publicationPreviewDpi': 96, 'publicationWidthPx': preview_width,
                 'detailWidthPx': detail_width, 'contractChecked': spec is not None,
                 'physicalSizeNote': 'Screen pixels alone do not establish physical size. Check a calibrated display or print.',
                 'checksPassed': not errors, 'errors': errors, 'warnings': warnings})
    write(out/'render.json', info)
    print(f"{out}\n{info['renderer']} | {mm:g} mm | {len(errors)} errors | {len(warnings)} review flags")
    for issue in (errors+warnings)[:12]:
        print(issue)
    return int(bool(errors))


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, KeyError, OSError, ET.XMLSyntaxError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
