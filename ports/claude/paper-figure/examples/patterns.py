#!/usr/bin/env python3
"""Original one-column studies of the design decisions in references/design-patterns.md.

python3 examples/patterns.py NEW_FOLDER [identity ...]
Python 3.9+, standard library only. Each function is independent of the other
studies. All data are synthetic. Each drawing unit is a point at 88.9 mm width.
"""
import argparse
from math import cos, radians, sin
from pathlib import Path
import xml.etree.ElementTree as ET

INK, TEXT, LINE, GRID = '#142F40', '#455E6D', '#8097A4', '#CCD8DD'
WHITE, PALE = '#FFFFFF', '#EFF4F6'
TEAL, MINT = '#006F68', '#D9EFEB'
RUST, SAND = '#AB4916', '#FBE8D6'
BLUE, ICE = '#255F97', '#DFECF9'
PLUM, LILAC = '#674682', '#EEE7F4'
WIDTH = 252


def fmt(x):
    return f'{x:.4f}'.rstrip('0').rstrip('.') if isinstance(x, float) else str(x)


def add(parent, tag, key=None, **attr):
    if key:
        attr['id'] = key
    return ET.SubElement(parent, tag, {k.replace('_', '-'): fmt(v) for k, v in attr.items() if v is not None})


def canvas(height, title, description):
    svg = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', width='88.9mm',
                     height=fmt(height*25.4/72)+'mm', viewBox=f'0 0 {WIDTH} {height}',
                     role='img', **{'aria-labelledby': 'title desc', 'font-family':
                                    'Arial, Helvetica, Liberation Sans, sans-serif'})
    add(svg, 'title', 'title').text = title
    add(svg, 'desc', 'desc').text = 'Synthetic example. ' + description
    rect(svg, 0, 0, WIDTH, height, WHITE, key='paper')
    return svg


def group(parent, key):
    return add(parent, 'g', key)


def label(parent, x, y, value, size=8.5, color=INK, align='middle', bold=False, key=None):
    add(parent, 'text', key, x=x, y=y, fill=color, font_size=size, text_anchor=align,
        font_weight='bold' if bold else None).text = str(value)


def rect(parent, x, y, w, h, fill, edge='none', sw=.65, key=None, dash=None):
    return add(parent, 'rect', key, x=x, y=y, width=w, height=h, fill=fill,
               stroke=edge, stroke_width=sw, stroke_dasharray=dash)


def dot(parent, x, y, radius, fill, edge='none', sw=.7, key=None):
    return add(parent, 'circle', key, cx=x, cy=y, r=radius, fill=fill, stroke=edge, stroke_width=sw)


def path(parent, pts, color=LINE, sw=.7, fill='none', closed=False, dash=None, key=None, **attrs):
    d = 'M'+'L'.join(fmt(x)+' '+fmt(y) for x, y in pts)+('Z' if closed else '')
    return add(parent, 'path', key, d=d, fill=fill, stroke=color, stroke_width=sw,
               stroke_linejoin='round', stroke_dasharray=dash, **attrs)


def arrows(svg):
    head = add(add(svg, 'defs'), 'marker', 'head', markerWidth=5, markerHeight=5,
               markerUnits='userSpaceOnUse', refX=5, refY=2.5, orient='auto')
    add(head, 'path', d='M0 0L5 2.5L0 5Z', fill=INK)


def module(parent, key, name, x, y, w, fill=WHITE, edge=LINE, state=None):
    g = group(parent, key)
    h = 32 if state else 20
    rect(g, x-w/2, y-h/2, w, h, fill, edge, 1.6 if state == "Update" else .65)
    label(g, x, y-2 if state else y+3, name, 9, bold=True)
    if state:
        label(g, x, y+9, state, 8, edge, bold=state == 'Update')
    return key, x, y, w/2, h/2


def join_node(parent, key, x, y, sign='+'):
    g = group(parent, key)
    dot(g, x, y, 8, SAND, RUST, .9)
    label(g, x, y+3.5, sign, 11, RUST, bold=True)
    return key, x, y, 8, 8


def connect(parent, src, dest, under=None):
    """A route may travel below the two modules. Explicit sites are checked in the saved SVG."""
    a, x, y, hw, hh = src
    b, u, v, tw, th = dest
    if under is None:
        pts, sides = [(x+hw, y), (u-tw, v)], ('right', 'left')
    else:
        pts, sides = [(x, y+hh), (x, under), (u, under), (u, v+th)], ('bottom', 'bottom')
    path(parent, pts, INK, 1, key=a+'-to-'+b, marker_end='url(#head)',
         data_from=a, data_to=b, data_from_side=sides[0], data_to_side=sides[1])


def identity():
    """Drive both permutations from the kept indices. A placeholder is a new object."""
    svg = canvas(122, 'Recovering positions after packing',
                 'Retain A, C, D and F. Original slots B and E receive new placeholders after packing.')
    ids = 'ABCDEF'
    kept = [0, 2, 3, 5]
    original = [90+i*28 for i in range(len(ids))]
    packed = {i: 118+28*j for j, i in enumerate(kept)}
    guides = group(svg, 'correspondence')
    for i in kept:
        path(guides, [(original[i], 26), (packed[i], 42), (packed[i], 62), (original[i], 78)],
             LINE, .7, key='trace-'+ids[i])
    for stage, y, xs in [('Input', 16, dict(enumerate(original))), ('Packed', 52, packed),
                         ('Restored', 88, dict(enumerate(original)))]:
        row = group(svg, stage.lower())
        label(row, 4, y+3, stage, 9, align='start', bold=True)
        for i, x in xs.items():
            keep = i in kept
            new = not keep and stage == 'Restored'
            cell = group(row, stage.lower()+'-'+('new-' if new else '')+ids[i])
            rect(cell, x-11, y-10, 22, 20, MINT if keep else SAND if new else PALE,
                 TEAL if keep else RUST if new else LINE, dash=None if keep else '3 2')
            label(cell, x, y+3, '+' if new else ids[i], 10,
                  TEAL if keep else RUST if new else TEXT, bold=True)
    label(svg, 4, 115, 'B and E are omitted.', color=TEXT, align='start')
    label(svg, 248, 115, '+  New placeholder', color=RUST, align='end', bold=True)
    return svg


def expand():
    svg = canvas(128, 'Three residual updates',
                 'The lower view opens one operation in the upper path. Dashed leaders carry no signal.')
    arrows(svg)
    overview = group(svg, 'overview')
    a = module(overview, 'input', 'Input', 28, 17, 46)
    b = module(overview, 'repeat', 'Update  × 3', 126, 17, 80, MINT, TEAL)
    c = module(overview, 'output', 'Output', 224, 17, 46)
    connect(overview, a, b)
    connect(overview, b, c)
    detail = group(svg, 'one-update')
    rect(detail, 5, 47, 242, 76, '#F2F9F7', TEAL, .75)
    for x, u in ((86, 5), (166, 247)):
        path(detail, [(x, 27), (u, 47)], TEAL, .65, dash='3 2')
    label(detail, 13, 60, 'One update', 9, TEAL, 'start', True)
    before = module(detail, 'in-state', 'State', 34, 82, 42)
    smooth = module(detail, 'filter', 'Filter', 91, 82, 41, ICE, BLUE)
    gain = module(detail, 'gain', 'Scale', 147, 82, 41, ICE, BLUE)
    plus = join_node(detail, 'sum', 187, 82)
    after = module(detail, 'updated', 'Next', 224, 82, 33)
    for src, dst in ((before, smooth), (smooth, gain), (gain, plus), (plus, after)):
        connect(detail, src, dst)
    connect(detail, before, plus, under=111)
    label(detail, 111, 107, 'Unchanged state', 8, TEXT)
    return svg


def variant():
    svg = canvas(119, 'Additive and multiplicative conditioning',
                 'Both variants transform the same input first. A second vector either shifts or scales the result.')
    arrows(svg)
    for i, (name, sign) in enumerate([('Shift', '+'), ('Scale', '×')]):
        row = group(svg, name.lower())
        y = 18+60*i
        label(row, 4, y+3, name, 9.5, align='start', bold=True)
        a = module(row, f'in{i}', 'Input', 65, y, 43)
        b = module(row, f'f{i}', 'Filter', 123, y, 44, ICE, BLUE)
        op = join_node(row, f'op{i}', 175, y, sign)
        result = module(row, f'out{i}', 'Output', 224, y, 46)
        for src, dst in ((a, b), (b, op), (op, result)):
            connect(row, src, dst)
        vec = module(row, f'control{i}', 'Condition', 115, y+27, 60, LILAC, PLUM)
        path(row, [(145, y+27), (175, y+27), (175, y+8)], INK, 1,
             key=f'control{i}-to-op{i}', marker_end='url(#head)', data_from=vec[0],
             data_to=op[0], data_from_side='right', data_to_side='bottom')
    path(svg, [(4, 59.5), (248, 59.5)], GRID)
    return svg


def scope():
    svg = canvas(115, 'Trainable weights and active signal paths',
                 'The stem is always fixed. Only the head is updated during fitting. Both run at inference.')
    arrows(svg)
    for i, (stage, state) in enumerate([('Fit', 'Update'), ('Use', 'Fixed')]):
        row = group(svg, stage.lower())
        y = 23+46*i
        label(row, 4, y+3, stage, 9, align='start', bold=True)
        a = module(row, f'input{i}', 'Data', 46, y, 34)
        b = module(row, f'stem{i}', 'Stem', 100, y, 47, PALE, TEXT, 'Fixed')
        c = module(row, f'head{i}', 'Head', 162, y, 49, SAND if not i else PALE,
                   RUST if not i else TEXT, state)
        d = module(row, f'out{i}', 'Score', 224, y, 44)
        for src, dst in ((a, b), (b, c), (c, d)):
            connect(row, src, dst)
    path(svg, [(4, 94), (248, 94)], GRID)
    label(svg, 126, 108, 'Both paths run. Fitting updates only the head.', 8.5, TEXT)
    return svg


def translate():
    svg = canvas(133, 'From event times to counts',
                 'Half-open two millisecond bins contain 1, 1, 3 and 1 events. C is one of three in the third bin.')
    events = dict(A=.6, B=2.5, C=4.2, D=4.9, E=5.65, F=7.2)
    x = lambda t: 52+24*t
    baseline, unit = 108, 17
    rect(svg, x(4), 4, x(6)-x(4), baseline-4, '#FDF4EB', key='selected-interval')
    for t in range(0, 9, 2):
        path(svg, [(x(t), 4), (x(t), baseline+3)], GRID, .7)
        label(svg, x(t), 122, t)
    ticks = group(svg, 'spikes')
    bars = group(svg, 'binned')
    label(ticks, 4, 29, 'Events', 9, align='start', bold=True)
    label(bars, 4, 83, 'Count', 9, align='start', bold=True)
    label(svg, 4, 122, 't (ms)', align='start')
    path(ticks, [(x(0), 37), (x(8), 37)], LINE)
    for k, t in events.items():
        color = RUST if k == 'C' else BLUE
        path(ticks, [(x(t), 20), (x(t), 37)], color, 3.2 if k == 'C' else 1.7, key=k+'-spike')
        label(ticks, x(t), 15, k, 8.5, color, bold=True)
    for left in range(0, 8, 2):
        center = x(left+1)
        members = [k for k, t in events.items() if left <= t < left+2]
        bar = group(bars, f'bin-{left}-{left+2}')
        for i, k in enumerate(members):
            top = baseline-(i+1)*unit
            rect(bar, center-21, top, 42, unit, RUST if k == 'C' else BLUE, WHITE, .8, k+'-unit')
            label(bar, center, top+11.5, k, 8.5, WHITE, bold=True)
        label(bar, center, baseline-len(members)*unit-4, len(members), 9, bold=True)
    path(bars, [(x(0), baseline), (x(8), baseline)], INK)
    return svg


def geometry():
    svg = canvas(130, 'Two local stencils',
                 'The square and cross share a five-by-five lattice and a center. Counts include the center.')
    for i, (title, edge, fill) in enumerate([('Square', TEAL, MINT), ('Cross', PLUM, LILAC)]):
        cx, cy, step = 64+124*i, 65, 17
        xy = lambda x, y: (cx+step*x, cy+step*y)
        field = group(svg, title.lower())
        label(field, cx, 13, title, 9.5, bold=True)
        for j in range(-2, 3):
            path(field, [xy(j, -2), xy(j, 2)], GRID, .5)
            path(field, [xy(-2, j), xy(2, j)], GRID, .5)
        square = [(-3, -3), (3, -3), (3, 3), (-3, 3)]
        cross = [(-1, -3), (1, -3), (1, -1), (3, -1), (3, 1), (1, 1),
                 (1, 3), (-1, 3), (-1, 1), (-3, 1), (-3, -1), (-1, -1)]
        path(field, [xy(x/2, y/2) for x, y in (square if not i else cross)], edge, .9, fill, True)
        selected = 0
        for x in range(-2, 3):
            for y in range(-2, 3):
                used = (max(abs(x), abs(y)) if i == 0 else abs(x)+abs(y)) <= 1
                selected += used
                xx, yy = xy(x, y)
                key = f's{i}-c{x+2}-r{y+2}'
                if x == y == 0:
                    rect(field, xx-3.7, yy-3.7, 7.4, 7.4, INK, key=key)
                else:
                    dot(field, xx, yy, 3.2 if used else 2.4, edge if used else WHITE, edge if used else LINE, key=key)
        label(field, cx, 120, f'{selected} sites incl. center', 8.5, TEXT)
    return svg


def planes():
    svg = canvas(149, 'One lateral location in two horizontal sections',
                 'At fixed x and y the marked location lies in two parallel slices separated vertically by 10 m.')
    def project(u, v, z):
        return (10+21*u+15*v, 110+5*u-10*v-5.8*z)
    for u, v in ((0, 0), (0, 3), (5, 3), (5, 0)):
        path(svg, [project(u, v, 0), project(u, v, 10)], LINE, .7, dash='2 2')
    for z, ink, fill in ((0, BLUE, ICE), (10, TEAL, MINT)):
        plane = group(svg, f'z{z}')
        p = lambda u, v: project(u, v, z)
        path(plane, [p(0, 0), p(5, 0), p(5, 3), p(0, 3)], ink, .9, fill, True)
        for u in range(1, 5):
            path(plane, [p(u, 0), p(u, 3)], WHITE, .85)
        for v in range(1, 3):
            path(plane, [p(0, v), p(5, v)], WHITE, .85)
        x, y = p(5, 3)
        path(plane, [(x, y), (x+21, y)], ink, .75)
        label(plane, x+26, y+3, f'z = {z} m', 9.5, ink, 'start', True)
    guide = group(svg, 'same-xy')
    upper, lower = (project(3, 1, z) for z in (10, 0))
    path(guide, [upper, lower], RUST, 1.1, dash='3 1.6')
    for z, (x, y) in ((0, lower), (10, upper)):
        dot(guide, x, y, 3.5, RUST, WHITE, key=f'point-{z}')
        label(guide, x+6, y+3, 'P', 9, RUST, 'start', True)
    label(guide, 186, 78, 'Same x, y', 8.5, RUST, 'start')
    return svg


def detail():
    svg = canvas(130, 'Registered field of view and enlarged detail',
                 'The same landmark and a ten micrometre bar are mapped by the same transform in each view.')
    points = [(7, 9, 2), (27, 12, 3), (55, 14, 2.6), (84, 9, 2), (10, 27, 3), (20, 29, 2),
              (39, 28, 2), (50, 32, 3), (64, 25, 2.3), (74, 38, 2), (90, 29, 2.5), (18, 45, 3),
              (41, 48, 2.2), (55, 48, 2.8), (68, 47, 2), (86, 53, 3.5), (25, 65, 2), (50, 72, 2.8),
              (74, 65, 2), (7, 60, 2.2)]
    roi = (30, 20, 50, 40)
    def view(key, left, bounds, name):
        x0, y0, w, h = bounds
        k = 100/w
        scene = group(svg, key)
        label(scene, left+50, 13, name, 9.5, bold=True)
        rect(scene, left, 22, 100, h*k, PALE, LINE)
        for i, (x, y, r) in enumerate(points):
            if x0 <= x < x0+w and y0 <= y < y0+h:
                assert x0+r < x < x0+w-r and y0+r < y < y0+h-r
                cx, cy = left+(x-x0)*k, 22+(y-y0)*k
                dot(scene, cx, cy, k*r, TEAL if i != 13 else RUST, key=key+f'-p{i}')
                if i == 13:
                    dot(scene, cx, cy, k*(r+1.8), 'none', RUST, .85)
        path(scene, [(left, 114), (left+10*k, 114)], INK, 1.8, key=key+'-scale')
        label(scene, left+10*k+5, 117, '10 µm', 8.5, align='start')
    view('field', 5, (0, 0, 100, 80), 'Survey')
    view('detail', 147, roi, '2× detail')
    frame = group(svg, 'crop')
    rect(frame, 5+roi[0], 22+roi[1], roi[2], roi[3], 'none', RUST, 1)
    for offset in (0, roi[3]):
        path(frame, [(5+roi[0]+roi[2], 22+roi[1]+offset), (147, 22+2*offset)], RUST, .75)
    return svg


def grid():
    svg = canvas(137, 'Two crossed factors and unpaired repeats',
                 'Angle is controlled only at left. The long 45 degree case is unobserved. At right, angles vary freely.')
    def sample(panel, key, x, y, length, deg):
        dx, dy = .5*length*cos(radians(deg)), -.5*length*sin(radians(deg))
        path(panel, [(x-dx, y-dy), (x+dx, y+dy)], BLUE, 2.3, key=key, stroke_linecap='round')
    cross = group(svg, 'crossed')
    label(cross, 61, 13, 'Crossed factors', 9.5, bold=True)
    for j, x in enumerate((50, 94)):
        label(cross, x, 30, ('Short', 'Long')[j], color=TEXT)
        for i, y in enumerate((52, 90)):
            if not j:
                label(cross, 22, y+3, f'{i*45}°', align='end')
            rect(cross, x-20, y-17, 40, 34, PALE)
            if (i, j) == (1, 1):
                label(cross, x, y+3, '—', 10, TEXT)
            else:
                sample(cross, f'angle{i}-size{j}', x, y, (15, 28)[j], 45*i)
    label(cross, 61, 126, '—  Unobserved', color=TEXT)
    path(svg, [(125, 4), (125, 132)], GRID)
    repeat = group(svg, 'unpaired')
    label(repeat, 188, 13, 'Independent repeats', 9.5, bold=True)
    for j, x in enumerate((159, 218)):
        label(repeat, x, 30, ('Short', 'Long')[j], color=TEXT)
        rect(repeat, x-25, 35, 50, 72, PALE)
        samples = [(48, 32), (71, 87), (94, -8)] if j == 0 else [(54, 71), (89, -26)]
        for k, (y, angle) in enumerate(samples):
            sample(repeat, f'group{j}-repeat{k}', x, y, (15, 28)[j], angle)
        label(repeat, x, 126, f'n = {len(samples)}', color=TEXT)
    return svg


def event():
    svg = canvas(141, 'Two events on one force trace',
                 'Events are attached to samples at 1.25 and 3.5 seconds. Labels can move independently of the samples.')
    force = [0, 0, .1, 0, .1, 1.4, 3.9, 4.8, 4.4, 4, 4.2, 4.4, 4, 3.6, 2.4, .4, .1, 0, .1, 0, 0]
    x = lambda t: 24+43*t
    y = lambda v: 109-14*v
    axes = group(svg, 'axes')
    label(axes, 4, 12, 'Force (N)', 9, align='start', bold=True)
    for v in (0, 2, 4):
        label(axes, 16, y(v)+3, v, color=TEXT, align='end')
        path(axes, [(x(0), y(v)), (x(5), y(v))], GRID if v else LINE, .55)
    for t in range(6):
        path(axes, [(x(t), y(0)), (x(t), y(0)+3)], LINE, .65)
        label(axes, x(t), 123, t)
    label(axes, 131, 137, 'Time (s)', bold=True)
    line = group(svg, 'measured-samples')
    path(line, [(x(i/4), y(v)) for i, v in enumerate(force)], TEAL, 1.4, key='force')
    for key, sample, left in [('Contact', 5, 57), ('Release', 14, 199)]:
        g = group(svg, key.lower())
        t, v = sample/4, force[sample]
        px, py = x(t), y(v)
        path(g, [(left+14, 36), (px, 36), (px, py)], RUST, .8, key=key+'-leader')
        dot(g, px, py, 3.3, RUST, WHITE, .9)
        label(g, left, 19, key, 9, RUST, 'start', True)
        label(g, left, 30, f'{t:.2f} s', 8.5, TEXT, 'start')
    return svg


def delta():
    svg = canvas(142, 'Score changes and absolute time',
                 'Scores are percentages. Changes are percentage points relative to Ref. Time is absolute in ms.')
    data = [('Ref', 83, 10), ('A', 81, 8), ('B', 84, 9), ('C', 86, 12)]
    x = lambda d: 99+12*d
    time = lambda t: 181+(t-7)*10
    axes = group(svg, 'headers')
    for xx, txt in ((5, 'Run'), (99, 'Δ score (pp)'), (211, 'Time (ms)')):
        label(axes, xx, 12, txt, 9, align='start' if xx == 5 else 'middle', bold=True)
    for q in (-4, 0, 4):
        label(axes, x(q), 27, {0: '0', -4: '−4', 4: '+4'}[q], color=TEXT)
        path(axes, [(x(q), 31), (x(q), 120 if not q else 34)], INK if not q else GRID, .8 if not q else .55)
    for t in (7, 10, 13):
        label(axes, time(t), 27, t, color=TEXT)
        path(axes, [(time(t), 31), (time(t), 34)], LINE, .55)
    for i, (name, score, ms) in enumerate(data):
        row = group(svg, 'run-'+name)
        y = 42+i*22
        label(row, 5, y+3, name, align='start', bold=True)
        delta_score = score-data[0][1]
        positive = delta_score >= 0
        color = TEAL if positive else RUST
        if delta_score:
            rect(row, min(x(0), x(delta_score)), y-4, abs(x(delta_score)-x(0)), 8, color, key='change-'+name)
        label(row, x(delta_score)+(4 if positive else -4), y+3,
              f'{delta_score:+d}'.replace('-', '−') if delta_score else '0', 8.5,
              color if delta_score else TEXT, 'start' if positive else 'end', True)
        dot(row, time(ms), y, 3.4, BLUE, WHITE, key='time-'+name)
        label(row, time(ms)+6, y+3, ms, 8.5, BLUE, 'start')
    label(svg, 5, 135, f'Δ = score − reference score ({data[0][1]}%).', color=TEXT, align='start')
    return svg


def facets():
    svg = canvas(155, 'One time axis with local value scales',
                 'Both strips share time. At four seconds the voltage is 3 V and current is 40 mA.')
    x = lambda t: 36+25*t
    series = [('Voltage (V)', 6, [2, 2, 4, 4, 3, 4, 5, 3, 3], BLUE),
              ('Current (mA)', 80, [60, 40, 20, 30, 40, 35, 20, 50, 60], TEAL)]
    for i, (name, top, values, ink) in enumerate(series):
        g = group(svg, 'voltage' if not i else 'current')
        base = 58+i*65
        y = lambda q: base-38*q/top
        label(g, 4, base-46, name, 9, ink, 'start', True)
        for q in (0, top//2, top):
            path(g, [(x(0), y(q)), (x(8), y(q))], LINE if not q else GRID, .6)
            label(g, 26, y(q)+3, q, color=TEXT, align='end')
        path(g, [(x(4), y(0)), (x(4), y(top))], LINE, .75, dash='2 2')
        path(g, [(x(t), y(q)) for t, q in enumerate(values)], ink, 1.4, key=f'trace-{i}')
        dot(g, x(4), y(values[4]), 3.2, ink, WHITE, .9)
        label(g, x(4), base-46, f'{values[4]} '+('V', 'mA')[i], 8.5, ink, bold=True)
    axis = group(svg, 'shared-time')
    for t in range(0, 9, 2):
        path(axis, [(x(t), 123), (x(t), 126)], LINE)
        label(axis, x(t), 136, t, bold=t == 4)
    label(axis, 136, 150, 'Time (s)', bold=True)
    return svg


def join():
    svg = canvas(133, 'Interventions and results by ID',
                 'The chart has an additional reference. A missing result for B keeps its own slot.')
    settings = {'A': 'No filter', 'B': 'No gate', 'C': 'No offset', 'D': 'No delay'}
    scores = dict(C=9, Ref=7, D=6, A=5, B=None)
    setup = group(svg, 'interventions')
    label(setup, 5, 13, 'ID', 9, align='start', bold=True)
    label(setup, 29, 13, 'Change', 9, align='start', bold=True)
    for i, (k, v) in enumerate(settings.items()):
        y = 33+20*i
        row = group(setup, 'config-'+k)
        if k == 'C':
            rect(row, 3, y-11, 82, 18, MINT)
        label(row, 6, y+1, k, 9, TEAL if k == 'C' else INK, 'start', True)
        label(row, 29, y+1, v, 8.5, align='start')
    path(svg, [(91, 4), (91, 111)], GRID)
    graph = group(svg, 'outcomes')
    label(graph, 98, 13, 'Hits in 10 trials', 9, align='start', bold=True)
    y = lambda n: 95-7*n
    for n in (0, 5, 10):
        path(graph, [(118, y(n)), (248, y(n))], GRID if n else LINE, .6)
        label(graph, 111, y(n)+3, n, color=TEXT, align='end')
    for i, k in enumerate(['Ref', *settings]):
        col = group(graph, 'result-'+k)
        x, score = 131+26*i, scores[k]
        color = TEAL if k == 'C' else TEXT
        label(col, x, 108, k if score is not None else k+'*', color=color, bold=True)
        if score is None:
            continue
        path(col, [(x, y(0)), (x, y(score))], color, 1)
        dot(col, x, y(score), 3.2, color, WHITE, key='hits-'+k)
        if k == 'C':
            dot(col, x, y(score), 4.8, 'none', color, .95)
    label(svg, 5, 126, 'Ref = unchanged.  * Result unavailable.', color=TEXT, align='start')
    return svg


def matrix():
    svg = canvas(159, 'Directed transition counts',
                 'Rows are sources, columns are destinations. A to C is 7. C to A is 1. Margins show sums.')
    names = 'ABC'
    source, target = 'ABC', 'CAB'
    values = ((0, 2, 7), (3, 0, 2), (1, 4, 0))
    n = {(a, b): values[i][j] for i, a in enumerate(names) for j, b in enumerate(names)}
    x, y = lambda b: 86+39*target.index(b), lambda a: 52+24*source.index(a)
    axes = group(svg, 'dimensions')
    label(axes, 125, 12, 'Destination', 9, bold=True)
    label(axes, 5, 30, 'Source', 9, align='start', bold=True)
    label(axes, 220, 30, 'Out', color=TEXT, bold=True)
    label(axes, 5, 131, 'In', color=TEXT, align='start', bold=True)
    for b in target:
        label(axes, x(b), 30, b, 9, RUST if b == 'C' else INK, bold=True)
    for a in source:
        label(axes, 43, y(a)+3, a, 9, RUST if a == 'A' else INK, bold=True)
        row = group(svg, 'from-'+a)
        for b in target:
            v = n[a, b]
            cell = group(row, 'count-'+a+b)
            focus = a == 'A' and b == 'C'
            fill = [PALE, '#DDEBF6', '#C0DAEF', '#8DBDDE', '#35749E', '#295F86', '#185179', '#164879'][v]
            rect(cell, x(b)-18, y(a)-11, 36, 22, fill, RUST if focus else 'none', 1.3)
            if focus:
                rect(cell, x(b)-16.95, y(a)-9.95, 33.9, 19.9, 'none', WHITE, .8)
            label(cell, x(b), y(a)+3, v, 9.5, WHITE if v >= 4 else INK, bold=True)
    sums = group(svg, 'margins')
    path(sums, [(192, 19), (192, 113)], GRID)
    path(sums, [(5, 117), (183, 117)], GRID)
    for a in source:
        label(sums, 220, y(a)+3, sum(n[a, b] for b in target), color=TEXT, key='out-'+a)
    for b in target:
        label(sums, x(b), 131, sum(n[a, b] for a in source), color=TEXT, key='in-'+b)
    label(svg, 5, 151, f"{n['A', 'C']} transitions from A to C", 8.5, RUST, 'start', True)
    label(svg, 247, 151, 'Darker = more', 8.5, TEXT, 'end')
    return svg


def maps():
    svg = canvas(147, 'Common regions, separate scales',
                 'Six synthetic districts. At the marked district the height is 46 m and the standard deviation is 1 m.')
    knots = [[(5, 9), (36, 1), (66, 6), (106, 2)],
             [(0, 40), (43, 31), (73, 41), (103, 36)],
             [(12, 65), (31, 69), (67, 62), (112, 65)]]
    fields = [('Height (m)', [11, 46, 63, 34, 71, 57], 20, ['#DFEFEB', '#98D0C5', '#297F76', '#034C47']),
              ('Std. deviation (m)', [5, 1, 4, 3, 2, 7], 2, ['#EFEBF7', '#C8B2DE', '#8660A1', '#4B2869'])]
    for i, (name, values, step, palette) in enumerate(fields):
        left = 7+i*126
        g = group(svg, 'sd' if i else 'height')
        label(g, left+56, 13, name, 9.5, bold=True)
        p = lambda r, c: (left+knots[r][c][0], 23+knots[r][c][1])
        for k, v in enumerate(values):
            r, c = divmod(k, 3)
            verts = [p(r, c), p(r, c+1), p(r+1, c+1), p(r+1, c)]
            x, y = (sum(coords)/4 for coords in zip(*verts))
            idx = v//step
            cell = group(g, f'field{i}-district{k}')
            path(cell, verts, WHITE, 1.15, palette[idx], True)
            if k == 1:
                dot(cell, x, y, 10, 'none', WHITE if idx >= 2 else INK, 1)
            label(cell, x, y+3, v, 9, WHITE if idx >= 2 else INK, bold=True)
        for j, color in enumerate(palette):
            rect(g, left+5+j*25, 103, 25, 7, color)
        for j in range(5):
            label(g, left+5+j*25, 121, j*step, 8, TEXT)
    label(svg, 126, 140, 'Circles identify the same district.', 8.5, TEXT)
    return svg


def claim():
    svg = canvas(161, 'Illustrative trajectory and all final errors',
                 'The example run ends at 7 mm for A and 3 mm for B. Across all six trials, each has three lower errors.')
    runs = [(2, 5), (4, 6), (5, 3), (7, 3), (4, 5), (5, 4)]
    example = 4
    profiles = [[8, 7.5, 6.5, 6, 6.5], [8, 6, 6, 5, 3.5]]
    colors = [BLUE, RUST]
    def symbol(g, i, x, y):
        if i:
            rect(g, x-2.9, y-2.9, 5.8, 5.8, RUST, WHITE, .65)
        else:
            dot(g, x, y, 3.2, BLUE, WHITE)
    key = group(svg, 'methods')
    label(key, 4, 12, 'Error (mm)', 9.5, align='start', bold=True)
    for i in (0, 1):
        symbol(key, i, 171+i*42, 9)
        label(key, 178+i*42, 12, 'AB'[i], 9, colors[i], 'start', True)
    path(svg, [(4, 19), (248, 19)], GRID)
    single, summary = group(svg, f'run-{example}'), group(svg, 'all-runs')
    label(single, 58, 32, f'Trial {example}', 9, bold=True)
    label(summary, 188, 32, 'Final error', 9, bold=True)
    x1, x2 = lambda t: 18+t*16.5, lambda q: 152+11*q
    y1, y2 = lambda q: 118-9*q, lambda trial: 52+(trial-1)*12.5
    for q in (0, 4, 8):
        path(single, [(x1(0), y1(q)), (x1(5), y1(q))], GRID, .65)
        label(single, 11, y1(q)+3, q, 8, TEXT, 'end')
        path(summary, [(x2(q), 46), (x2(q), 122)], GRID, .65)
        label(summary, x2(q), 44, q, 8, TEXT)
    for t in (0, 5):
        label(single, x1(t), 130, t, 8, TEXT)
    label(single, 59, 130, 'Time (s)', 8, TEXT)
    for i, values in enumerate(profiles):
        series = values+[runs[example-1][i]]
        points = [(x1(t), y1(v)) for t, v in enumerate(series)]
        path(single, points, colors[i], 1.25, dash='3 1.6' if i else None, key=f'trace-{i}')
        symbol(single, i, *points[-1])
        label(single, x1(5)+6, points[-1][1]+3, series[-1], 8.5, colors[i], 'start', True)
    for trial, (a, b) in enumerate(runs, 1):
        row = group(summary, f'run{trial}-pair')
        y = y2(trial)
        if trial == example:
            rect(row, 123, y-5.7, 124, 11.4, '#E9F2F4')
        label(row, 137, y+3, f'T{trial}', 8, align='middle', bold=trial == example)
        path(row, [(x2(a), y), (x2(b), y)], LINE, .85)
        symbol(row, 0, x2(a), y)
        symbol(row, 1, x2(b), y)
    wins = sum(b < a for a, b in runs)
    path(svg, [(4, 138), (248, 138)], GRID)
    label(svg, 126, 153, f'B has lower final error in {wins} of {len(runs)} trials.', 9, bold=True)
    return svg


STUDIES = {fn.__name__: fn for fn in (identity, expand, variant, scope, translate, geometry, planes, detail,
                                        grid, event, delta, facets, join, matrix, maps, claim)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    parser.add_argument('names', nargs='*', help='Optional pattern IDs. Default is all 16.')
    args = parser.parse_args()
    names = args.names or list(STUDIES)
    if not set(names) <= STUDIES.keys() or len(set(names)) != len(names):
        parser.error('Supply distinct names from '+', '.join(STUDIES))
    args.out.mkdir(parents=True, exist_ok=False)
    for name in names:
        svg = STUDIES[name]()
        ET.indent(svg, space='  ')
        with (args.out/(name+'.svg')).open('xb') as f:
            ET.ElementTree(svg).write(f, encoding='utf-8', xml_declaration=True)


if __name__ == '__main__':
    main()
