#!/usr/bin/env python3
"""Apply alternative line treatments to the same original set encoder.

Run python3 examples/line_styles.py NEW_DIR from the skill root. The measurements
in line-styles.json are properties of individual paths. The assignment to roles
in this illustration is ours. Widths are points on a 252 pt canvas at 88.9 mm.
"""
import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from patterns import WHITE, MINT, SAND, ICE, LILAC, TEXT, arrows, canvas, connect, group, label, path, rect


def drawing():
    svg = canvas(83, 'Project three samples and average their embeddings',
                 'Project every row of a three by four input to two features, then average over the three rows.')
    arrows(svg)
    svg.find('.//marker/path').set('data-paint', 'flow')
    frame = group(svg, 'encoder')
    rect(frame, 52, 4, 154, 75, '#F9FAFB', key='enclosure').set('data-pen', 'frame')
    label(frame, 129, 17, 'Set encoder', 9.5, bold=True)

    def grid(parent, key, x, columns, colors, name=None):
        w, h = 9*columns, 9*len(colors)
        y = 43-h/2
        g = group(parent, key)
        rect(g, x, y, w, h, WHITE)
        for j, color in enumerate(colors):
            rect(g, x, y+9*j, w, 9, color, key=key+f'-row-{j}')
        # One path per boundary avoids overprinting the same line twice.
        rect(g, x, y, w, h, 'none').set('data-pen', 'grid')
        for i in range(1, columns):
            path(g, [(x+9*i, y), (x+9*i, y+h)]).set('data-pen', 'grid')
        for j in range(1, len(colors)):
            path(g, [(x, y+9*j), (x+w, y+9*j)]).set('data-pen', 'grid')
        if name:
            label(g, x+w/2, 17, name, 9, bold=True)
        label(g, x+w/2, 71, f'{len(colors)} × {columns}', color=TEXT)
        return key, x+w/2, 43, w/2, h/2

    def operator(key, x, w, name, detail):
        g = group(frame, key)
        rect(g, x, 29.5, w, 27, WHITE).set('data-pen', 'module')
        label(g, x+w/2, 41, name, 9, bold=True)
        label(g, x+w/2, 51, detail, 8, TEXT)
        return key, x+w/2, 43, w/2, 13.5

    rows = [MINT, ICE, SAND]
    stages = [grid(svg, 'samples', 5, 4, rows, 'Input'),
              operator('projection', 64, 46, 'Project', 'each row'),
              grid(frame, 'embeddings', 125, 2, rows),
              operator('pooling', 158, 37, 'Mean', 'of rows'),
              grid(svg, 'result', 221, 2, [LILAC], 'Output')]
    route = group(svg, 'signals')
    for a, b in zip(stages, stages[1:]):
        connect(route, a, b)
    for line in route:
        line.set('data-pen', 'flow')
    return svg


def apply(svg, roles):
    """Use data-pen on strokes and data-paint on arrowhead fills."""
    for part in svg.iter():
        if part.get('data-pen'):
            pen = roles[part.get('data-pen')]
            part.set('stroke', pen['rgb'])
            part.set('stroke-width', str(pen['pt']))
        if part.get('data-paint'):
            part.set('fill', roles[part.get('data-paint')]['rgb'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    opt = parser.parse_args()
    profiles = json.loads(Path(__file__).with_name('line-styles.json').read_text(encoding='utf-8'))
    opt.out.mkdir(parents=True, exist_ok=False)
    for key in ('weight', 'tone', 'frame'):
        svg = drawing()
        apply(svg, profiles[key]['roles'])
        ET.indent(svg, space='  ')
        with (opt.out/(key+'.svg')).open('xb') as fp:
            ET.ElementTree(svg).write(fp, encoding='utf-8', xml_declaration=True)


if __name__ == '__main__':
    main()
