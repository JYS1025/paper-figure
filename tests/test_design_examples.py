"""Recover quantitative meaning from the delivered examples without importing the generators."""
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT/'skills/paper-figure/examples'
OUT = ROOT/'output/design-examples'
TRACK = SRC/'tracking'
EMU = 9525  # per CSS pixel


def read_csv(file):
    with (TRACK/file).open(encoding='utf-8', newline='') as fp:
        return list(csv.DictReader(fp))


def svg_parts(name):
    tree = ET.parse(OUT/name)
    return {e.get('id'): e for e in tree.iter() if e.get('id')}


def num(element, attr):
    return float(element.get(attr))


def decode(parts, axis, coord):
    """Invert the scale from the actual extreme tick labels in the saved figure."""
    ticks = sorted((e for k, e in parts.items() if k.startswith(axis+'-tick-')), key=lambda e: num(e, 'x'))
    a, b = (float(t.text.replace('−', '-')) for t in (ticks[0], ticks[-1]))
    x, y = (num(t, 'x') for t in (ticks[0], ticks[-1]))
    return a + (coord-x)*(b-a)/(y-x)


class TrackingTest(unittest.TestCase):
    def test_bars_dots_labels_and_missing_values_follow_both_keys(self):
        parts = svg_parts('tracking-ablation.svg')
        variants = {r['id']: r for r in read_csv('variants.csv')}
        runs = {(r['id'], r['regime']): r for r in read_csv('runs.csv')}
        self.assertEqual(len(variants), 6)
        self.assertEqual(len(runs), 12)
        for v, row in variants.items():
            for col in ('stabilizer', 'association', 'smoothing'):
                item = parts[v+'-'+col]
                self.assertEqual(item.text.lower(), row[col])
                self.assertEqual(item.get('font-weight') == 'bold', row[col] != variants['S0'][col])
            y = num(parts[v+'-id'], 'y')
            self.assertLess(num(parts[v+'-steady-regime'], 'y'), y)
            self.assertGreater(num(parts[v+'-drift-regime'], 'y'), y)
        self.assertEqual(sum(k.endswith('-dot') for k in parts), 12)
        self.assertEqual(sum(k.endswith('-bar') for k in parts), 9)
        for (v, r), row in runs.items():
            with self.subTest(variant=v, regime=r):
                key = v+'-'+r+'-'
                dot = parts[key+'dot']
                cy = num(dot, 'cy')
                self.assertAlmostEqual(decode(parts, 'time', num(dot, 'cx')), float(row['latency_ms']), places=5)
                self.assertEqual(parts[key+'latency'].text, row['latency_ms'])
                for info in ('regime', 'latency', 'delta', 'rmse'):
                    self.assertAlmostEqual(num(parts[key+info], 'y')-cy, 3)
                self.assertEqual(parts[key+'rmse'].text, row['rmse_mm'] or '—')
                if not row['rmse_mm']:
                    self.assertNotIn(key+'bar', parts)
                    self.assertEqual(parts[key+'delta'].text, '—')
                    continue
                change = float(row['rmse_mm']) - float(runs['S0', r]['rmse_mm'])
                self.assertAlmostEqual(float(parts[key+'delta'].text.replace('−', '-')), change)
                if not change:
                    self.assertNotIn(key+'bar', parts)
                    continue
                bar = parts[key+'bar']
                self.assertAlmostEqual(num(bar, 'y') + num(bar, 'height')/2, cy)
                x = num(bar, 'x')
                for edge, expected in zip([x, x+num(bar, 'width')], sorted([0, change])):
                    self.assertAlmostEqual(decode(parts, 'delta', edge), expected, places=5)

    def test_row_order_independence_and_input_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp)
            for filename in ('variants.csv', 'runs.csv'):
                head, *rows = (TRACK/filename).read_text().splitlines()
                (data/filename).write_text('\n'.join([head, *reversed(rows)])+'\n')
            out = data/'reordered.svg'
            cmd = [sys.executable, '-B', str(TRACK/'draw_tracking.py'), str(out), '--data', tmp]
            subprocess.run(cmd, check=True)
            self.assertEqual(out.read_bytes(), (OUT/'tracking-ablation.svg').read_bytes())
            # Duplicate, missing, malformed, and missing baseline measurements.
            lines = (data/'runs.csv').read_text().splitlines()
            raw = '\n'.join(lines)
            for bad in (raw+'\n'+lines[2], '\n'.join(lines[:-1]), raw.replace('6.3', 'nan'),
                        raw.replace('S0,drift,2.15', 'S0,drift,')):
                with self.subTest(bad=bad[-30:]):
                    (data/'runs.csv').write_text(bad+'\n')
                    result = subprocess.run(cmd[:3]+[str(data/'bad.svg')]+cmd[4:], capture_output=True)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(b'ValueError', result.stderr)
                    self.assertFalse((data/'bad.svg').exists())


class NeighborhoodTest(unittest.TestCase):
    def svg(self):
        parts = svg_parts('neighborhoods.svg')
        circles = {}
        for key, node in parts.items():
            e = node.find('{*}ellipse')
            if e is None:
                continue
            self.assertEqual(e.get('rx'), e.get('ry'))
            circles[key] = (num(e, 'cx'), num(e, 'cy'), num(e, 'rx'), e.get('fill'))
        self.assertEqual(''.join(parts['scale'].itertext()), '5 m')
        xs = [float(x) for x in re.findall(r'[ML]([\d.]+)', parts['scaleBar'].get('d'))]
        return circles, (max(xs)-min(xs))/5

    def pptx(self):
        with zipfile.ZipFile(OUT/'neighborhoods.pptx') as package:
            doc = ET.fromstring(package.read('ppt/slides/slide1.xml'))
            self.assertFalse(any(name.startswith('ppt/media/') for name in package.namelist()))
        self.assertFalse(doc.findall('.//{*}pic'))
        groups = doc.findall('.//{*}grpSp/{*}grpSpPr/{*}xfrm')
        self.assertEqual(len(groups), 9)
        for group in groups:
            self.assertEqual(group.find('{*}off').attrib, group.find('{*}chOff').attrib)
            self.assertEqual(group.find('{*}ext').attrib, group.find('{*}chExt').attrib)
            self.assertFalse(any(int(group.get(k, '0')) for k in ('rot', 'flipH', 'flipV')))
        shapes = {s.find('{*}nvSpPr/{*}cNvPr').get('name'): s for s in doc.findall('.//{*}sp')}
        circles = {}
        for key, shape in shapes.items():
            props = shape.find('{*}spPr')
            if props.find('{*}prstGeom[@prst="ellipse"]') is None:
                continue
            off, ext = props.find('{*}xfrm/{*}off'), props.find('{*}xfrm/{*}ext')
            self.assertEqual(ext.get('cx'), ext.get('cy'))
            r = num(ext, 'cx') / (2*EMU)
            fill = props.find('{*}solidFill/{*}srgbClr').get('val')
            circles[key] = (num(off, 'x')/EMU+r, num(off, 'y')/EMU+r, r, '#'+fill)
        self.assertEqual(''.join(e.text for e in shapes['scale'].findall('.//{*}t')), '5 m')
        props = shapes['scaleBar'].find('{*}spPr')
        path = props.find('{*}custGeom/{*}pathLst/{*}path')
        xs = [num(pt, 'x') for pt in path.findall('.//{*}pt')]
        width = num(props.find('{*}xfrm/{*}ext'), 'cx')/EMU * (max(xs)-min(xs))/num(path, 'w')
        return circles, width/5

    def check_drawing(self, circles, scale, inputs):
        self.assertAlmostEqual(scale, 16)
        samples = inputs['samples']
        self.assertEqual(len(samples), 26)
        self.assertNotEqual(circles['selectedSymbol'][3], circles['otherSymbol'][3])
        for mode in ('fixed', 'nearest'):
            origin_x, origin_y = circles[mode+'QueryA'][:2]
            wanted = set()
            for key, xy in inputs['queries'].items():
                distances = sorted((math.dist(pt, xy), k) for k, pt in samples.items())
                radius = inputs['radiusM'] if mode == 'fixed' else distances[inputs['count']-1][0]
                seen = {k for d, k in distances if d <= radius}
                self.assertEqual(seen, set(inputs['expected'][mode][key]))
                wanted.update(seen)
                qx, qy = circles[mode+'Query'+key][:2]
                fx, fy, fr, color = circles[mode+'Field'+key]
                self.assertAlmostEqual((qx-origin_x)/scale, xy[0], places=4)
                self.assertAlmostEqual((origin_y-qy)/scale, xy[1], places=4)
                self.assertAlmostEqual(qx, fx, places=3)
                self.assertAlmostEqual(qy, fy, places=3)
                self.assertAlmostEqual(fr/scale, radius, places=4)
                for d, k in distances:
                    # An excluded sample must clear the outline with its full marker.
                    if k not in seen:
                        self.assertGreater((d-radius)*scale, circles[mode+'_'+k][2]+1.65)
            for k, (x, y) in samples.items():
                cx, cy, r, fill = circles[mode+'_'+k]
                self.assertAlmostEqual((cx-origin_x)/scale, x, places=4)
                self.assertAlmostEqual((origin_y-cy)/scale, y, places=4)
                symbol = circles['selectedSymbol' if k in wanted else 'otherSymbol']
                self.assertAlmostEqual(r, symbol[2], places=3)
                self.assertEqual(fill, symbol[3])

    def test_recover_all_coordinates_selections_and_physical_scale(self):
        inputs = json.loads((SRC/'neighborhoods.json').read_text())
        for read in (self.svg, self.pptx):
            with self.subTest(format=read.__name__):
                circles, scale = read()
                self.check_drawing(circles, scale, inputs)
                x, y, r, fill = circles['nearest_p07']
                circles['nearest_p07'] = x+1, y, r, fill
                with self.assertRaises(AssertionError):
                    self.check_drawing(circles, scale, inputs)

    def test_checks_belong_to_saved_masters(self):
        rows = json.loads((OUT/'checks.json').read_text())
        self.assertEqual({r['file'] for r in rows}, {'tracking-ablation.svg', 'neighborhoods.svg', 'neighborhoods.pptx'})
        for row in rows:
            self.assertEqual(hashlib.sha256((OUT/row['file']).read_bytes()).hexdigest(), row['sha256'])
            self.assertTrue(row['checksPassed'])
            self.assertFalse(row['warnings'])


class OneColumnTest(unittest.TestCase):
    assets = SRC.parent/'assets/design-patterns'

    def parts(self, name):
        tree = ET.parse(self.assets/(name+'.svg'))
        return {e.get('id'): e for e in tree.iter() if e.get('id')}

    def test_portable_static_studies_are_reproducible(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp)/'new'
            subprocess.run([sys.executable, '-I', str(SRC/'patterns.py'), str(out)], check=True)
            files = {p.name for p in out.glob('*.svg')}
            self.assertEqual(files, {p.name for p in self.assets.glob('*.svg')})
            self.assertEqual(len(files), 16)
            for file in files:
                with self.subTest(file=file):
                    self.assertEqual((out/file).read_bytes(), (self.assets/file).read_bytes())
                    root = ET.parse(out/file).getroot()
                    self.assertEqual(root.get('width'), '88.9mm')
                    self.assertFalse(root.findall('.//{*}image'))
                    self.assertTrue(root.find('{*}desc').text.startswith('Synthetic example.'))
                    names = [e.get('id') for e in root.iter() if e.get('id')]
                    self.assertEqual(len(names), len(set(names)))
                    self.assertGreaterEqual(len(root.findall('.//{*}g')), 2)
                    labels = root.findall('.//{*}text')
                    self.assertTrue(labels)
                    self.assertGreaterEqual(min(num(e, 'font-size') for e in labels), 8)

    def test_line_profiles_only_change_stroke_paint_and_arrowhead_ink(self):
        profiles = json.loads((SRC/'line-styles.json').read_text())
        self.assertEqual(set(profiles), {'weight', 'tone', 'frame'})
        clean = []
        for name, sheet in profiles.items():
            doc = ET.parse(self.assets.parent/'line-styles'/(name+'.svg'))
            roles = set()
            for item in doc.iter():
                if item.get('data-pen'):
                    role = item.get('data-pen')
                    roles.add(role)
                    self.assertEqual(item.attrib.pop('stroke'), sheet['roles'][role]['rgb'])
                    self.assertEqual(float(item.attrib.pop('stroke-width')), sheet['roles'][role]['pt'])
                if item.get('data-paint'):
                    self.assertEqual(item.attrib.pop('fill'), sheet['roles'][item.get('data-paint')]['rgb'])
            self.assertEqual(roles, {'module', 'flow', 'frame', 'grid'})
            clean.append(ET.tostring(doc.getroot()))
        self.assertEqual(len(set(clean)), 1)

    def test_crop_and_landmark_share_the_scale_bar_transform(self):
        parts = self.parts('detail')
        def bar_width(key):
            x1, x2 = map(float, re.findall(r'[ML]([\d.]+)', parts[key+'-scale'].get('d')))
            return x2-x1
        k = bar_width('detail')/bar_width('field')
        self.assertEqual(k, 2)
        region = parts['crop'].find('{*}rect')
        frame = parts['detail'].find('{*}rect')
        points = [key for key in parts if key.startswith('detail-p')]
        self.assertEqual(len(points), 7)
        for key in points:
            parent = parts[key.replace('detail-', 'field-')]
            for dim in ('x', 'y'):
                expected = k*(num(parent, 'c'+dim)-num(region, dim))
                self.assertAlmostEqual(num(parts[key], 'c'+dim)-num(frame, dim), expected)
            self.assertAlmostEqual(num(parts[key], 'r'), k*num(parent, 'r'))

    def test_position_must_not_be_used_as_the_transition_key(self):
        parts = self.parts('matrix')
        counts = {k[-2:]: int(v.find('{*}text').text) for k, v in parts.items() if k.startswith('count-')}
        self.assertEqual((counts['AC'], counts['CA']), (7, 1))
        for key in 'ABC':
            self.assertEqual(sum(n for ab, n in counts.items() if ab[0] == key), int(parts['out-'+key].text))
            self.assertEqual(sum(n for ab, n in counts.items() if ab[1] == key), int(parts['in-'+key].text))

    def test_summary_supports_only_three_wins_including_the_displayed_run(self):
        parts = self.parts('claim')
        wins = []
        for i in range(1, 7):
            row = parts[f'run{i}-pair']
            a = num(row.find('{*}circle'), 'cx')
            square = row.findall('{*}rect')[-1]
            b = num(square, 'x')+num(square, 'width')/2
            if b < a:
                wins.append(i)
        self.assertEqual(wins, [3, 4, 6])


if __name__ == '__main__':
    unittest.main()
