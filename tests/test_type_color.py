"""Check the measured-style proofs independently from the drawing program."""
import base64
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

SKILL = Path(__file__).resolve().parents[1]/'skills/paper-figure'
ASSETS = SKILL/'assets/type-color'
SOURCE = SKILL/'examples'
SPEC = json.loads((SOURCE/'type-color.json').read_text(encoding='utf-8'))
PLATES = sorted(ASSETS.glob('*.svg'))


class TypeColorProofTest(unittest.TestCase):
    def test_only_fill_and_face_change(self):
        same = set()
        self.assertEqual({p.stem for p in PLATES}, {p+'-'+t for p in SPEC['palettes'] for t in SPEC['faces']})
        for plate in PLATES:
            palette, font = plate.stem.split('-')
            svg = ET.parse(plate).getroot()
            self.assertEqual(svg.get('width'), '88.9mm')
            self.assertEqual(svg.attrib.pop('font-family'), SPEC['faces'][font]['family'])
            colors = SPEC['observations'][SPEC['palettes'][palette]['source']]['colors']
            self.assertEqual(len(svg.findall('.//{*}rect[@data-site]')), 15)
            for item in svg.findall('.//{*}rect[@data-site]'):
                self.assertEqual(item.attrib.pop('fill'), colors['ABC'.index(item.get('data-site'))]['rgb'])
            for text in svg.findall('.//{*}text'):
                self.assertEqual([float(text.get('font-size')), int(text.get('font-weight'))],
                                 SPEC['roles'][text.get('data-role')])
            same.add(ET.tostring(svg))
        self.assertEqual(len(same), 1)

    def test_observations_segment_widths_and_estimates(self):
        for plate in PLATES:
            svg = ET.parse(plate).getroot()
            groups = {e.get('id'): e for e in svg.iter()}
            values = {}
            for site in 'ABC':
                cells = groups['site-'+site].findall('{*}rect')
                v = [int(groups[cell.get('id')+'-label'].text) for cell in cells]
                values[site] = v
                self.assertEqual(float(groups[site+'-mean'].text), sum(v)/len(v))
            self.assertEqual(values, {'A': [1, 1, 2, 2, 3, 3], 'B': [4, 6], 'C': [8]})
            for key in ['pooled', 'balanced']:
                cells = groups[key].findall('{*}rect')
                total = sum(float(c.get('width')) for c in cells)
                end = float(cells[0].get('x'))
                result = 0.
                for cell, site in zip(cells, 'ABC'):
                    self.assertEqual(groups[cell.get('id')+'-label'].text, site)
                    self.assertAlmostEqual(float(cell.get('x')), end)
                    width = float(cell.get('width'))
                    end += width
                    self.assertAlmostEqual(width/total, len(values[site])/9 if key == 'pooled' else 1/3)
                    result += width/total * float(groups[site+'-mean'].text)
                self.assertEqual(groups[key+'-estimate'].text, f'{result:.2f}')

    def test_offline_images_are_the_editable_masters(self):
        page = (ASSETS/'index.html').read_text(encoding='utf-8')
        data = json.loads(page.split('<script type="application/json" id="data">')[1].split('</script>')[0])
        self.assertEqual(SPEC, data['spec'])
        self.assertEqual(len(data['images']), 9)
        for plate in PLATES:
            fmt, b64 = data['images'][plate.stem].split(',')
            self.assertEqual(fmt, 'data:image/svg+xml;base64')
            self.assertEqual(base64.b64decode(b64, validate=True), plate.read_bytes())
        if shutil.which('node'):
            subprocess.run(['node', '--check'], input=page.split('<script>')[-1].split('</script>')[0],
                           check=True, text=True)

    def test_rebuild_and_fail_on_low_contrast(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for f in ['type_color.py', 'type-color.json', 'type-color.template', 'patterns.py']:
                shutil.copyfile(SOURCE/f, root/f)
            command = [sys.executable, '-B', str(root/'type_color.py')]
            subprocess.run(command+[str(root/'proof')], check=True)
            for plate in [*PLATES, ASSETS/'index.html']:
                self.assertEqual(plate.read_bytes(), (root/'proof'/plate.name).read_bytes())
            for ink in ('outline', 'text'):
                spec = json.loads((SOURCE/'type-color.json').read_text(encoding='utf8'))
                spec['inks'][ink] = spec['observations']['mamba-f3']['colors'][0]['rgb']
                (root/'type-color.json').write_text(json.dumps(spec), encoding='utf8')
                result = subprocess.run(command+[str(root/ink)], capture_output=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(b'actual fill', result.stderr)
                self.assertFalse((root/ink).exists())


if __name__ == '__main__':
    unittest.main()
