#!/usr/bin/env python3
"""Regenerate the editable tracking figure using Python 3.9+ and the two CSVs.

    python3 draw_tracking.py updated.svg
    python3 draw_tracking.py updated.svg --data other-directory

Keep the original column names, units and precision. Supply one steady and one
drift record per variant. An empty measurement is missing. Change column spacing
if you introduce long names, additional settings or a very different data range.
"""
import argparse
import csv
from decimal import Decimal as D
from math import ceil, floor, log10
from pathlib import Path
import re
import xml.etree.ElementTree as ET

REFERENCE = 'S0'
REGIMES = ('steady', 'drift')
SETTINGS = {'stabilizer': 91, 'association': 138, 'smoothing': 187}
FONT = 'Arial, Helvetica, Liberation Sans, sans-serif'
INK, SECONDARY, GUIDE, RULE = '#152D40', '#455764', '#D4DCE1', '#71828C'
LESS, MORE = '#00756E', '#B6541A'
WIDTH_MM = 178
W = WIDTH_MM * 72 / 25.4                     # One drawing unit is 1 pt.
TOP, ROW = 35, 28
DELTA_START, DELTA_END = 292, 367
TIME_START, TIME_END = 408, 467


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as file:
        return list(csv.DictReader(file))


def measurement(raw, digits):
    if not raw.strip():
        return None
    value = D(raw)
    if not value.is_finite() or value < 0 or value != value.quantize(D(1).scaleb(-digits)):
        raise ValueError(f'Expected a non-negative measurement with up to {digits} decimals, got {raw!r}')
    return value


def load(directory):
    variants, runs = {}, {}
    for row in read(directory / 'variants.csv'):
        key = row['id']
        if not re.fullmatch(r'S[0-9]+', key) or key in variants:
            raise ValueError(f'Invalid or repeated variant ID {key!r}')
        variants[key] = row
    for row in read(directory / 'runs.csv'):
        key = row['id'], row['regime']
        if key in runs or key[0] not in variants or key[1] not in REGIMES:
            raise ValueError(f'Unknown or repeated run {key}')
        runs[key] = (measurement(row['rmse_mm'], 2), measurement(row['latency_ms'], 1))
    missing = {(v, r) for v in variants for r in REGIMES} - runs.keys()
    if missing or REFERENCE not in variants:
        raise ValueError(f'Need a reference and all variant/regime rows. Missing rows {missing}')
    results = {}
    for (v, r), (rmse, time) in runs.items():
        ref = runs[REFERENCE, r][0]
        if ref is None:
            raise ValueError(f'Missing reference RMSE for {r}')
        results[v, r] = rmse, None if rmse is None else rmse - ref, time
    return variants, results


def axis(values, x1, x2, min_step):
    """Use 1, 2 or 5 times a power of ten for up to five ticks."""
    values = [float(v) for v in values if v is not None]
    if not values:
        raise ValueError('A plot requires at least one measured value.')
    lo, hi = min(values), max(values)
    base = 10 ** floor(log10(min_step))
    while True:
        for factor in (1, 2, 5):
            step = factor * base
            if step < min_step:
                continue
            a, b = floor(lo / step), ceil(hi / step)
            if b - a <= 4:
                b = max(b, a + 1)
                ticks = [i * step for i in range(a, b+1)]
                return ticks, lambda v: x1 + (float(v) - ticks[0]) * (x2-x1) / (ticks[-1]-ticks[0])
        base *= 10


def fmt(v):
    return f'{v:.5f}'.rstrip('0').rstrip('.') if isinstance(v, float) else str(v)


def add(parent, tag, name, **attrs):
    return ET.SubElement(parent, tag, id=name, **{k.replace('_','-'): fmt(v) for k,v in attrs.items()})


def text(group, name, x, y, content, size=8.7, bold=False, anchor='start', color=INK):
    add(group, 'text', name, x=x, y=y, fill=color, font_size=size,
        text_anchor=anchor, font_weight='bold' if bold else 'normal').text = content


def line(group, name, x1, y1, x2, y2, color=GUIDE, weight=.5):
    add(group, 'line', name, x1=x1, y1=y1, x2=x2, y2=y2, stroke=color, stroke_width=weight)


def draw(variants, results):
    bottom = TOP + len(variants)*ROW
    height = bottom + 17
    svg = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', width=f'{WIDTH_MM}mm',
                     height=f'{height*25.4/72:.6f}mm', viewBox=f'0 0 {fmt(W)} {height}',
                     **{'font-family': FONT, 'role':'img', 'aria-labelledby':'title description'})
    ET.SubElement(svg, 'title', id='title').text = 'Tracker ablation under steady conditions and drift'
    ET.SubElement(svg, 'desc', id='description').text = (
        'Synthetic data. Each variant has two rows. Bars show the signed difference in localization '
        'RMSE from S0 in the same regime. Dots show absolute latency. Lower values are better. '
        'Bold settings differ from S0. A dash marks an unavailable value.')
    delta_ticks, dx = axis([d for _, d, _ in results.values()], DELTA_START, DELTA_END, .5)
    time_ticks, tx = axis([t for _, _, t in results.values()], TIME_START, TIME_END, 2)
    ids = sorted(variants, key=lambda key: int(key[1:]))
    guides = add(svg, 'g', 'guides')
    add(guides, 'rect', 'reference-band', x=3, y=TOP+ROW*ids.index(REFERENCE), width=W-6, height=ROW, fill='#EEF2F5')
    for i in range(len(ids)+1):
        edge = i in (0, len(ids))
        y = TOP + i*ROW
        line(guides, f'rule-{i}', 3, y, W-3, y, RULE if edge else GUIDE, .75 if edge else .5)

    heads = add(svg, 'g', 'headings')
    for key, title, left, right in [('setup','Tracker configuration and regime',3,246),
                                    ('rmse','Localization RMSE (mm)',254,394),
                                    ('latency','Latency (ms)',402,W-3)]:
        text(heads, f'{key}-heading', left+3, 13, title, 10.3, True)
        line(heads, f'{key}-rule', left, 18, right, 18, INK, .85)
    text(heads, 'variant-label', 6, 30, 'Variant', 8.3, True)
    for key, x in {**SETTINGS, 'regime':228}.items():
        text(heads, f'{key}-label', x, 30, key.capitalize(), 8.3, True, 'middle')
    for key, x, title in [('rmse',277,'Value'), ('delta',392,'Δ'), ('time',498,'Value')]:
        text(heads, f'{key}-label', x, 30, title, 8.3, True, 'end')
    for key, ticks, project in [('delta',delta_ticks,dx), ('time',time_ticks,tx)]:
        for i, tick in enumerate(ticks):
            zero = key == 'delta' and tick == 0
            label = (f'{tick:+g}' if key == 'delta' and tick else f'{tick:g}').replace('-', '−')
            text(heads, f'{key}-tick-{i}', project(tick), 30, label, 8, zero, 'middle', INK if zero else SECONDARY)
            line(guides, f'{key}-grid-{i}', project(tick), TOP, project(tick), bottom,
                 RULE if zero else GUIDE, .8 if zero else .5)

    for i, v in enumerate(ids):
        row = add(svg, 'g', f'variant-{v}')
        setup = add(row, 'g', f'{v}-setup')
        cy = TOP + (i+.5)*ROW
        text(setup, f'{v}-id', 6, cy+3, v, 8.8, True)
        text(setup, f'{v}-name', 21, cy+3, variants[v]['name'])
        for key, x in SETTINGS.items():
            changed = variants[v][key] != variants[REFERENCE][key]
            text(setup, f'{v}-{key}', x, cy+3, variants[v][key].capitalize(),
                 8.7, changed, 'middle', INK if changed else SECONDARY)
        for j, regime in enumerate(REGIMES):
            key = f'{v}-{regime}'
            run = add(row, 'g', key)
            y = cy + (-5.65 if j == 0 else 5.65)
            rmse, delta, time = results[v, regime]
            text(run, key+'-regime', 228, y+3, regime.capitalize(), 8.5, False, 'middle', SECONDARY)
            text(run, key+'-rmse', 277, y+3, '—' if rmse is None else f'{rmse:.2f}', anchor='end')
            signed = '—' if delta is None else ('0.00' if delta==0 else f'{delta:+.2f}'.replace('-', '−'))
            text(run, key+'-delta', 392, y+3, signed, anchor='end')
            if delta is not None and delta != 0:
                x, z = dx(delta), dx(0)
                add(run, 'rect', key+'-bar', x=min(x,z), y=y-2.8, width=abs(z-x), height=5.6,
                    fill=LESS if delta < 0 else MORE)
            text(run, key+'-latency', 498, y+3, '—' if time is None else f'{time:.1f}', anchor='end')
            if time is not None:
                add(run, 'circle', key+'-dot', cx=tx(time), cy=y, r=2.65, fill=INK)

    notes = add(svg, 'g', 'reading-key')
    text(notes, 'changed-settings', 5, bottom+12, 'Bold settings differ from S0.', 8.2, color=SECONDARY)
    text(notes, 'subtraction', 125, bottom+12, 'Δ = variant RMSE − S0 RMSE in the same regime. Lower is better.', 8.2, color=SECONDARY)
    text(notes, 'missing', W-5, bottom+12, 'Dashes mark missing values.', 8.2, anchor='end', color=SECONDARY)
    ET.indent(svg, space='  ')
    return ET.ElementTree(svg)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--data', type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    figure = draw(*load(args.data))
    with args.output.open('xb') as out:
        figure.write(out, encoding='utf-8', xml_declaration=True)
