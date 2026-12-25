#!/usr/bin/env python3
"""Build editable type and color proofs for an unequal-sample-size example.

Run python3 examples/type_color.py NEW_FOLDER from the skill directory.
No fonts, PDF crops or external assets are embedded. A 252 pt viewBox maps
directly to the 88.9 mm print width. All data below are synthetic.
"""
import argparse
import base64
import json
from pathlib import Path
from statistics import mean
import xml.etree.ElementTree as ET

from patterns import add, canvas, group, path, rect

HERE = Path(__file__).resolve().parent
OBS = {'A': [1, 1, 2, 2, 3, 3], 'B': [4, 6], 'C': [8]}


def contrast(a, b):
    def luminance(color):
        channels = [int(color[i:i+2], 16)/255 for i in (1, 3, 5)]
        linear = [x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in channels]
        return sum(v*w for v, w in zip(linear, (.2126, .7152, .0722)))
    low, high = sorted([luminance(a), luminance(b)])
    return (high+.05)/(low+.05)


def draw(config, palette, face):
    inks = config['inks']
    fills = {site: sample['rgb'] for site, sample in zip(OBS,
             config['observations'][config['palettes'][palette]['source']]['colors'])}
    if len(fills) != len(OBS) or any(contrast(inks['text'], c) < 4.5 or
                                     contrast(inks['outline'], c) < 3
                                     for c in [inks['paper'], *fills.values()]):
        raise ValueError('Review the label or outline against its actual fill')
    svg = canvas(155, 'Pooled and site-balanced means',
                 'Each cell is an observation. The two bars show weights proportional to sample '
                 'count or equal per site. Each segment is labeled with its site.')
    svg.set('font-family', config['faces'][face]['family'])
    svg.find("rect[@id='paper']").set('fill', inks['paper'])

    def text(g, name, value, x, y, role, align='middle'):
        size, weight = config['roles'][role]
        add(g, 'text', name, x=x, y=y, text_anchor=align, data_role=role,
            fill=inks['text'], font_size=size, font_weight=weight).text = value

    def header(g, letter, title, numeric, y):
        text(g, letter+'-panel', letter, 3, y, 'panel', 'start')
        text(g, letter+'-heading', title, 18, y, 'heading', 'start')
        text(g, letter+'-numeric', numeric, 249, y, 'heading', 'end')
        path(g, [(3, y+5), (249, y+5)], inks['outline'], .7)

    def cell(g, name, site, x, y, w, value):
        block = rect(g, x, y-7, w, 14, fills[site], inks['outline'], .55, key=name)
        block.set('data-site', site)
        text(g, name+'-label', value, x+w/2, y+3, 'key' if value==site else 'cell')

    upper = group(svg, 'observations')
    header(upper, 'a', 'Observations by site', 'Mean', 11)
    for j, (site, values) in enumerate(OBS.items()):
        g = group(upper, 'site-'+site)
        y = 29 + 19*j
        text(g, site+'-name', 'Site '+site, 3, y+3, 'row', 'start')
        for k, v in enumerate(values):
            cell(g, site+'-'+str(k), site, 63+k*22.5, y, 19.5, str(v))
        path(g, [(63+22.5*len(values)+1, y), (213, y)], inks['guide'], .5, dash='1.5 2')
        text(g, site+'-mean', f'{mean(values):.2f}', 249, y+3, 'result', 'end')

    lower = group(svg, 'relative-weights')
    header(lower, 'b', 'Relative weights', 'Estimate', 94)
    for j, (key, title) in enumerate([('pooled', 'Per sample'), ('balanced', 'Per site')]):
        g = group(lower, key)
        y = 114 + 24*j
        text(g, key+'-name', title, 3, y+3, 'row', 'start')
        counts = {s: len(v) if j == 0 else 1 for s, v in OBS.items()}
        weights = {s: n/sum(counts.values()) for s, n in counts.items()}
        x = 63.
        for site, fraction in weights.items():
            width = 135*fraction
            cell(g, key+'-'+site, site, x, y, width, site)
            x += width
        value = sum(weights[s]*mean(OBS[s]) for s in OBS)
        text(g, key+'-estimate', f'{value:.2f}', 249, y+3, 'result', 'end')
    ET.indent(svg, space='  ')
    return ET.tostring(svg, encoding='utf-8', xml_declaration=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    dest = parser.parse_args().out
    config = json.loads((HERE/'type-color.json').read_text(encoding='utf-8'))
    if config['widthMM'] != 88.9:
        raise ValueError('Recompute the physical size and viewBox together')
    proofs = {f'{p}-{f}': draw(config, p, f) for p in config['palettes'] for f in config['faces']}
    template = (HERE/'type-color.template').read_text(encoding='utf-8')
    images = {k: 'data:image/svg+xml;base64,'+base64.b64encode(v).decode('ascii') for k, v in proofs.items()}
    payload = json.dumps({'spec': config, 'images': images}, ensure_ascii=False,
                         separators=(',', ':')).replace('<', '\\u003c')
    if template.count('<!--PROOFS-->') != 1:
        raise ValueError('Missing data slot')
    dest.mkdir(parents=True, exist_ok=False)
    for key, raw in proofs.items():
        (dest/(key+'.svg')).write_bytes(raw)
    (dest/'index.html').write_bytes(template.replace('<!--PROOFS-->', payload).encode('utf-8'))


if __name__ == '__main__':
    main()
