#!/usr/bin/env python3
"""Read-only inspection for static, self-contained SVG. Regular SVG needs no scene schema."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import sys

from lxml import etree as ET
import contract as assertions

SVG = 'http://www.w3.org/2000/svg'
UNITS = {'': 1, 'px': 1, 'pt': 96/72, 'pc': 16, 'in': 96, 'mm': 96/25.4, 'cm': 96/2.54}
NUMBER = r'[+-]?(?:\d+\.?\d*|\.\d+)(?:[Ee][+-]?\d+)?'
URL = re.compile(r'''url\s*\(\s*['"]?#([^'")\s]+)['"]?\s*\)''', re.I)
ACTIVE = {'script', 'foreignobject', 'animate', 'animatemotion', 'animatetransform', 'animatecolor', 'set', 'discard'}
NON_DRAWING = {'title', 'desc', 'metadata', 'defs', 'style', 'pattern', 'marker', 'symbol', 'mask', 'clipPath'}


def tag(node):
    return ET.QName(node).localname


def length(s):
    m = re.fullmatch(fr'\s*({NUMBER})([a-z]*)\s*', s or '')
    if m and m[2] in UNITS:
        return float(m[1])*UNITS[m[2]]
    return None


def dimensions(root):
    view = root.get('viewBox')
    w, h = (length(root.get(k)) for k in ('width', 'height'))
    if view is None:
        if not w or not h:
            raise ValueError('Supply a viewBox or absolute width and height')
        box = [0, 0, w, h]
    else:
        box = list(map(float, re.split(r'[\s,]+', view.strip())))
        if len(box) != 4 or not all(map(math.isfinite, box)) or min(box[2:]) <= 0:
            raise ValueError('Invalid SVG viewBox')
    if w is None:
        w = box[2] if h is None else h*box[2]/box[3]
    if h is None:
        h = w*box[3]/box[2]
    return box, [assertions.positive(w, 'width'), assertions.positive(h, 'height')]


def parse(data):
    parser = ET.XMLParser(resolve_entities=False, load_dtd=False, no_network=True, remove_comments=True)
    root = ET.fromstring(data, parser)
    if root.tag != '{'+SVG+'}svg':
        raise ValueError('Expected an SVG document with the SVG namespace')
    if root.getroottree().docinfo.doctype or root.xpath('//processing-instruction()'):
        raise ValueError('Use a static SVG without a DOCTYPE or processing instructions')
    return root


def properties(node):
    attrs = dict(node.attrib)
    for part in node.get('style', '').split(';'):
        k, _, value = part.partition(':')
        if k.strip():
            attrs[k.strip()] = value.strip()
    return attrs


def inherited(node, key, fallback=None):
    while node is not None:
        value = properties(node).get(key)
        if value is not None and value != 'inherit':
            return value
        node = node.getparent()
    return fallback


def references(root):
    """Reject active content and references outside the saved drawing before rendering."""
    ids, refs, errors = {}, [], []
    for n in root.iter():
        k, name = tag(n), n.get('id')
        if k.lower() in ACTIVE:
            errors.append(f'active or embedded document element: {k}')
        if name is not None:
            if not name or re.search(r'\s', name) or name in ids:
                errors.append(f'invalid or duplicate id: {name!r}')
            ids[name] = n
        css = [n.text or ''] if k == 'style' else []
        for prop, value in n.attrib.items():
            local = ET.QName(prop).localname.lower()
            if local.startswith('on') or local in ('src', 'base'):
                errors.append(f'unsupported attribute {prop} on {name or k}')
            if local == 'href':
                if value.startswith('#'):
                    refs.append(value[1:])
                elif k not in ('image', 'feImage') or not re.fullmatch(
                    r'data:image/(?:png|jpeg|webp);base64,[a-zA-Z0-9+/=\s]+', value, re.I
                ):
                    errors.append(f'non-local or unsupported reference on {name or k}')
            elif local in ('style', 'fill', 'stroke', 'clip-path', 'filter', 'mask', 'cursor', 'color-profile') or local.startswith('marker'):
                css.append(value)
        for chunk in css:
            chunk = re.sub(r'/\*.*?\*/', '', chunk, flags=re.S)
            refs.extend(URL.findall(chunk))
            if re.search(r'url\s*\(|@import|\\|expression\s*\(', URL.sub('', chunk), re.I):
                errors.append(f'unsupported CSS or non-local URL on {name or k}')
    errors += [f'unresolved local reference: #{ref}' for ref in sorted(set(refs)-ids.keys())]
    return ids, errors


def visible(n):
    return (all(tag(el) not in NON_DRAWING and properties(el).get('display') != 'none'
                and properties(el).get('opacity') not in ('0', '0.0', '0%') for el in (n, *n.iterancestors()))
            and inherited(n, 'visibility') not in ('hidden', 'collapse'))


def content(n):
    if tag(n) == 'text':
        rows = [c for c in n if c.get('data-line') is not None]
        return '\n'.join(''.join(c.itertext()) for c in rows) if rows else ''.join(n.itertext())
    if tag(n) in ('g', 'svg'):
        return '\n'.join(content(t) for t in n.iter('{'+SVG+'}text') if visible(t))
    return ''


def text_sizes(node, scale, threshold, script_threshold, warnings, sizes, scaled=False):
    """Measure absolute simple sizes and inherited spans. Report where CSS/layout needs review."""
    if node.get('transform') and not re.fullmatch(r'(?:\s*(?:translate|rotate)\([^)]*\)\s*)+', node.get('transform')):
        scaled = True
    if tag(node) in ('text', 'tspan', 'textPath') and visible(node):
        sample = (node.text or '') + ''.join(c.tail or '' for c in node)
        if sample.strip():
            size = length(inherited(node, 'font-size'))
            if scaled or size is None:
                warnings.add('Some text uses transforms, CSS or relative sizes. Measure in the final render.')
            else:
                pt = round(size*scale, 2)
                sizes.append(pt)
                script = node.get('data-script') == 'true' or inherited(node, 'baseline-shift') in ('sub', 'super')
                if pt < (script_threshold if script else threshold):
                    warnings.add(f'small printed text ({pt:g}pt): {sample.strip()[:32]}')
    for child in node:
        text_sizes(child, scale, threshold, script_threshold, warnings, sizes, scaled or tag(child) == 'svg')

def map_point(n, point):
    """Evaluate simple editor transforms in user coordinates. Skip nested viewports and CSS."""
    x, y = point
    for parent in (n, *n.iterancestors()):
        if tag(parent) == 'svg' and parent.getparent() is not None:
            return None
        if 'transform' in parent.get('style', ''):
            return None
        transform = parent.get('transform', '').strip()
        if not transform:
            continue
        match = re.fullmatch(r'(translate|matrix|scale)\s*\(([^)]*)\)', transform)
        if not match:
            return None
        values = [float(v) for v in re.split(r'[,\s]+', match[2].strip())]
        if match[1] == 'translate' and len(values) in (1, 2):
            x += values[0]
            y += values[1] if len(values) == 2 else 0
        elif match[1] == 'scale' and len(values) in (1, 2):
            x, y = x*values[0], y*values[-1]
        elif match[1] == 'matrix' and len(values) == 6:
            a, b, c, d, e, f = values
            x, y = a*x+c*y+e, b*x+d*y+f
        else:
            return None
    return x, y


def site(n, side):
    if tag(n) == 'g':
        n = next((child for child in n if tag(child) in ('rect', 'circle', 'ellipse')), None)
    if n is None:
        return None
    d = math.sqrt(.5)
    ports = {'left': (-1, 0), 'right': (1, 0), 'top': (0, -1), 'bottom': (0, 1),
             'topLeft': (-d, -d), 'topRight': (d, -d), 'bottomLeft': (-d, d), 'bottomRight': (d, d)}
    if side not in ports:
        return None
    dx, dy = ports[side]
    if tag(n) == 'rect':
        rx, ry = float(n.get('width'))/2, float(n.get('height'))/2
        cx, cy = float(n.get('x', 0))+rx, float(n.get('y', 0))+ry
    elif tag(n) in ('ellipse', 'circle'):
        rx, ry = (float(n.get(k, n.get('r'))) for k in ('rx', 'ry'))
        cx, cy = float(n.get('cx', 0)), float(n.get('cy', 0))
    else:
        return None
    return map_point(n, (cx+dx*rx, cy+dy*ry))


def check_sites(n, ids, errors, warnings):
    """Compare the saved coordinates, independently of declared endpoint identities."""
    offsets = {}
    if not any(n.get('data-'+k+'-side') for k in ('from', 'to')):
        return offsets
    try:
        if tag(n) == 'path' and re.fullmatch(fr'M\s*{NUMBER}[,\s]+{NUMBER}(?:\s*L\s*{NUMBER}[,\s]+{NUMBER})+', n.get('d', '')):
            coords = list(map(float, re.findall(NUMBER, n.get('d'))))
        elif tag(n) == 'line':
            coords = [float(n.get(k, '0')) for k in ('x1', 'y1', 'x2', 'y2')]
        else:
            raise ValueError
        for key, p in [('from', coords[:2]), ('to', coords[-2:])]:
            target = site(ids[n.get('data-'+key)], n.get('data-'+key+'-side'))
            point = map_point(n, p)
            if point is None or target is None:
                warnings.add(f"{n.get('id')}: verify {key} attachment visually")
                continue
            delta = math.dist(target, point)
            if not math.isfinite(delta) or delta > .5:
                errors.append(f"{n.get('id')}: {key} endpoint offset from {n.get('data-'+key)}")
            offsets[key] = round(delta, 5) if math.isfinite(delta) else None
    except (ValueError, TypeError, OverflowError):
        warnings.add(f"{n.get('id')}: check transformed or custom edge visually")
    return offsets


def inspect(file, contract=None, pub_width_mm=None):
    data = Path(file).read_bytes()
    root = parse(data)
    box, size = dimensions(root)
    ids, errors = references(root)
    warnings, edges, records, groups, pictures, sizes = set(), [], [], {}, [], []
    constraints = contract or {}
    mm = pub_width_mm if pub_width_mm is not None else constraints.get('publicationWidthMm', size[0]*25.4/96)
    assertions.positive(mm, 'publicationWidthMm')
    text_count = 0
    if abs((size[0]/size[1])/(box[2]/box[3])-1) > .001:
        warnings.add('Viewport and viewBox aspect ratios differ. Check margins and printed sizes.')
    if any(tag(n) == 'style' for n in root.iter()):
        warnings.add('Stylesheet rules require rendered review. Attribute checks do not resolve the CSS cascade.')
    text_sizes(root, mm*72/25.4/box[2], constraints.get('minBodyPt', 7.5), constraints.get('minScriptPt', 6), warnings, sizes)
    for n in root.iter():
        k, name = tag(n), n.get('id')
        if k in ('image', 'feImage'):
            pictures.append(name or '<unnamed>')
        if not visible(n):
            continue
        if k == 'text' and content(n).strip():
            text_count += 1
        if k == 'g' and name and not n.get('data-shape'):
            groups[name] = [c.get('id') for c in n if tag(c) not in NON_DRAWING]
        if name:
            shape = n[0] if n.get('data-shape') and len(n) and tag(n[0]) != 'text' else n
            records.append({'name': name, 'text': content(n), 'kind': k, 'fill': inherited(shape, 'fill')})
        a, b = n.get('data-from'), n.get('data-to')
        if a is None and b is None:
            if 'marker-end' in properties(n) or 'marker-start' in properties(n):
                warnings.add('Unlabelled arrows need manual endpoint review. Add data-from and data-to for assertions.')
            continue
        if (k not in ('path', 'line', 'polyline') or not name
                or any(v not in ids or not visible(ids[v]) for v in (a, b))):
            errors.append(f'invalid or dangling edge: {name or k}')
            continue
        start, end = (inherited(n, 'marker-'+p, 'none') for p in ('start', 'end'))
        for marker in (start, end):
            m = URL.fullmatch(marker)
            if marker != 'none' and (not m or m[1] not in ids or tag(ids[m[1]]) != 'marker'):
                errors.append(f'invalid edge marker: {name}')
        if inherited(n, 'stroke', 'none') == 'none' or length(inherited(n, 'stroke-width', '1')) == 0:
            errors.append(f'invisible edge stroke: {name}')
        edges.append({'name': name, 'from': a, 'to': b, 'reverse': start != 'none',
                      'directed': end != 'none' and start == 'none',
                      'endpointOffsets': check_sites(n, ids, errors, warnings),
                      'dashed': inherited(n, 'stroke-dasharray', 'none') != 'none'})
    if not text_count:
        warnings.add('No visible editable text found. Inspect any outlined or rasterized labels.')
    if contract is not None:
        slides = constraints.get('slides', [])
        if len(slides) != 1:
            errors.append('Expected a one-panel-set contract with one entry in slides')
        else:
            errors.extend(assertions.check(slides[0], records, edges, groups, pictures))
    counts = dict(text=text_count, groups=len(groups), images=len(pictures), edges=len(edges))
    typo = {'publicationWidthMm': mm, 'printedPtRange': [min(sizes), max(sizes)] if sizes else None}
    return {'file': str(Path(file).resolve()), 'sha256': hashlib.sha256(data).hexdigest(), 'viewBox': box,
            'sizePx': size, 'slides': [{'objects': records, 'edges': edges, 'counts': counts, 'typography': typo}],
            'warnings': sorted(warnings), 'errors': errors, 'passed': not errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('--contract')
    parser.add_argument('--pub-width-mm', type=float)
    parser.add_argument('--output')
    args = parser.parse_args()
    contract = json.loads(Path(args.contract).read_text(encoding='utf8')) if args.contract else None
    report = inspect(args.source, contract, args.pub_width_mm)
    result = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        with open(args.output, 'x', encoding='utf8') as f:
            f.write(result)
    else:
        print(result)
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ET.XMLSyntaxError, OSError, ValueError, KeyError) as exc:
        sys.exit(str(exc))
