"""Regression tests for v1.3.0 engine, OOXML, routing, packaging, and runtime fixes."""
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from PIL import Image
from test_preservation_guards import EDITIONS, SAMPLE, module

ROOT = Path(__file__).resolve().parents[1]
PORTABLE = {
    'Claude': ROOT / 'ports/claude/paper-figure',
    'Antigravity': ROOT / 'ports/antigravity/plugin/skills/paper-figure',
}


def find_node_env():
    env = os.environ.copy()
    env['FIGURE_PYTHON'] = sys.executable
    node = env.get('FIGURE_NODE') or shutil.which('node')
    build_nm = ROOT / '.build/node_modules'
    if build_nm.exists() and 'NODE_PATH' not in env:
        env['NODE_PATH'] = str(build_nm)
    return node, env


class SharedScriptFixes:
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.P = module(self.edition / 'scripts/pptx.py', 'ref_pptx_' + self.__class__.__name__)
        self.F = module(self.edition / 'scripts/flow_audit.py', 'ref_flow_' + self.__class__.__name__)

    def test_inspect_handles_connector_without_ln(self):
        parts = self.P.load(SAMPLE)
        root = self.P.xml(parts['ppt/slides/slide1.xml'])
        conn = next(s for s in self.P.shapes(root) if s.tag == self.P.q('p:cxnSp'))
        ln = conn.find('p:spPr/a:ln', self.P.NS)
        ln.getparent().remove(ln)
        parts['ppt/slides/slide1.xml'] = self.P.serial(root)
        target = self.dir / 'no-ln.pptx'
        self.P.save(parts, target)
        report = self.P.inspect(target)
        edge = next(e for e in report['slides'][0]['edges'] if e['name'] == self.P.name(conn))
        self.assertFalse(edge['directed'])

    def test_text_preserves_soft_breaks_and_tabs(self):
        el = self.P.xml(
            b'<p:sp xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
            b'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            b'<p:txBody><a:p><a:r><a:t>Hello</a:t></a:r><a:br/><a:r><a:t>World</a:t></a:r>'
            b'<a:tab/><a:r><a:t>1</a:t></a:r></a:p></p:txBody></p:sp>'
        )
        self.assertEqual(self.P.text(el), 'Hello\nWorld\t1')

    def test_patch_rejects_boolean_width_and_move(self):
        insp = self.P.inspect(SAMPLE)
        edge = next(o for o in insp['slides'][0]['objects'] if o['kind'] == 'cxnSp')
        box = next(o for o in insp['slides'][0]['objects'] if o['name'] == 'encoder')
        bad_style = {'sourceSha256': insp['sha256'], 'operations': [{
            'slide': 1, 'id': edge['id'], 'name': edge['name'], 'fingerprint': edge['fingerprint'],
            'action': 'style_connector', 'widthPx': True, 'arrowWidth': 'med', 'arrowLength': 'med',
        }]}
        with self.assertRaises(ValueError):
            self.P.patch(SAMPLE, self.dir / 'bool-style.pptx', bad_style)
        for bad_dx, bad_dy in ((True, 0), (0, False), ('10', 0)):
            bad_move = {'sourceSha256': insp['sha256'], 'operations': [{
                'slide': 1, 'id': box['id'], 'name': box['name'], 'fingerprint': box['fingerprint'],
                'action': 'move', 'dx': bad_dx, 'dy': bad_dy,
            }]}
            with self.assertRaises(ValueError):
                self.P.patch(SAMPLE, self.dir / 'bool-move.pptx', bad_move)

    def test_prepare_rejects_zero_dimension_group(self):
        parts = self.P.load(SAMPLE)
        root = self.P.xml(parts['ppt/slides/slide1.xml'])
        conns = [s for s in self.P.shapes(root) if s.tag == self.P.q('p:cxnSp')]
        for c in conns[:2]:
            tr = self.P.xfrm(c)
            tr.find('a:off', self.P.NS).set('y', '952500')
            tr.find('a:ext', self.P.NS).set('cy', '0')
        parts['ppt/slides/slide1.xml'] = self.P.serial(root)
        src = self.dir / 'flat.pptx'
        self.P.save(parts, src)
        manifest = {'slides': [{'groups': [{'name': 'flat-group', 'children': [self.P.name(conns[0]), self.P.name(conns[1])]}]}]}
        with self.assertRaisesRegex(ValueError, 'positive width and height'):
            self.P.prepare(src, self.dir / 'flat-out.pptx', manifest)

    def test_inspect_enforces_optional_images_contract(self):
        src = ROOT / 'output/refined/02-branch.pptx'
        contract = {'slides': [{'nativeOnly': False, 'exactEdges': False, 'images': ['input-photo', 'detail-photo', 'context-photo'], 'exactImages': True}]}
        self.assertTrue(self.P.inspect(src, contract)['passed'])
        missing = {'slides': [{'nativeOnly': False, 'exactEdges': False, 'images': ['input-photo', 'missing-photo']}]}
        self.assertFalse(self.P.inspect(src, missing)['passed'])
        extra = {'slides': [{'nativeOnly': False, 'exactEdges': False, 'images': ['input-photo'], 'exactImages': True}]}
        self.assertFalse(self.P.inspect(src, extra)['passed'])

    def test_flow_audit_percentage_zero_alpha_and_utf8_output(self):
        node = self.P.xml(
            b'<p:spPr xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
            b'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            b'<a:solidFill><a:srgbClr val="FFFFFF"><a:alpha val="0%"/></a:srgbClr></a:solidFill></p:spPr>'
        )
        self.assertEqual(self.F.paint_state(node), 'transparent')
        out = self.dir / 'flow-utf8.json'
        res = subprocess.run([sys.executable, str(self.edition / 'scripts/flow_audit.py'), str(SAMPLE), '--output', str(out)],
                             capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn('connectors', json.loads(out.read_text(encoding='utf8')))

    def test_edition_ships_license_and_frontmatter_license(self):
        self.assertTrue((self.edition / 'LICENSE').is_file())
        skill_md = (self.edition / 'SKILL.md').read_text(encoding='utf8')
        self.assertIn('license: MIT', skill_md.split('---', 2)[1])

    def test_inspect_pub_width_typography_warnings(self):
        # Halving publication width shrinks 10.5pt labels to 5.25pt -> warns on small printed text.
        shrunk = self.P.inspect(SAMPLE, pub_width_mm=88.9)
        self.assertTrue(shrunk['passed'])
        typo = shrunk['slides'][0]['typography']
        self.assertAlmostEqual(typo['scaleFactor'], 0.5, places=3)
        self.assertTrue(any('small printed text' in w for w in shrunk['warnings']), shrunk['warnings'])

        # All-regular uniform shapes + pre-shrunk baseline script trigger both warnings.
        parts = self.P.load(SAMPLE)
        root = self.P.xml(parts['ppt/slides/slide1.xml'])
        for rpr in root.xpath('.//p:sp/p:txBody//a:rPr | .//p:sp/p:txBody//a:defRPr', namespaces=self.P.NS):
            rpr.attrib.pop('b', None)
            rpr.set('sz', '1000')
        first_rpr = root.xpath('.//p:sp/p:txBody//a:rPr', namespaces=self.P.NS)[0]
        first_rpr.set('sz', '700')
        first_rpr.set('baseline', '-25000')
        parts['ppt/slides/slide1.xml'] = self.P.serial(root)
        target = self.dir / 'flat-and-script.pptx'
        self.P.save(parts, target)
        flat_report = self.P.inspect(target)
        self.assertTrue(any('small printed script' in w for w in flat_report['warnings']), flat_report['warnings'])
        self.assertTrue(any('flat typography hierarchy' in w for w in flat_report['warnings']), flat_report['warnings'])

        for bad in (True, 0, -50, float('nan')):
            with self.assertRaises(ValueError):
                self.P.inspect(SAMPLE, pub_width_mm=bad)


class PortableEngineRefinements:
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.P = module(self.edition / 'scripts/pptx.py', 'port_pptx_' + self.__class__.__name__)
        self.F = module(self.edition / 'scripts/flow_audit.py', 'port_flow_' + self.__class__.__name__)

    def run_js(self, code):
        node, env = find_node_env()
        if not node:
            self.skipTest('Node.js required')
        check = subprocess.run([node, '-e', "require('pptxgenjs')"], env=env, capture_output=True)
        if check.returncode != 0:
            self.skipTest('pptxgenjs unavailable')
        script = self.dir / 'case.mjs'
        script.write_text(code, encoding='utf8')
        res = subprocess.run([node, str(script)], env=env, capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr + res.stdout)
        return res

    def test_margins_nofill_connectors_u_elbows_webp_dedup_and_matrix(self):
        webp_path = self.dir / 'sample.webp'
        Image.new('RGBA', (64, 32), (40, 120, 160, 200)).save(webp_path, format='WEBP')
        out = self.dir / 'refined-check.pptx'
        fig_url = (self.edition / 'scripts/figure.mjs').resolve().as_uri()
        self.run_js(f"""
import fs from 'node:fs/promises';
import {{Figure}} from {json.dumps(fig_url)};
const webp = await fs.readFile({json.dumps(str(webp_path))});
const f = new Figure({{width: 700, height: 380, title: 'v1.3.0 checks'}});
f.panel('grp-panel', 'Panel', 20, 20, 660, 340);
f.module('a', 'Input', 60, 120, 100, 50);
f.module('b', 'Output', 260, 120, 100, 50, {{italic: true}});
f.label('lbl', 'Caption', 60, 60, 120, 24);
f.connect('skip-top', 'a', 'b', {{fromSide: 'top', toSide: 'top', kind: 'elbow', detour: 22}});
f.connect('skip-bot', 'a', 'b', {{fromSide: 'bottom', toSide: 'bottom', kind: 'elbow', detour: 26}});
f.connect('loop-left', 'a', 'b', {{fromSide: 'left', toSide: 'left', kind: 'elbow', detour: 20}});
f.connect('loop-right', 'a', 'b', {{fromSide: 'right', toSide: 'right', kind: 'elbow', detour: 20}});
f.image('pic1', webp, 440, 80, 80, 40, {{contentType: 'image/webp', fit: 'contain'}});
f.image('pic2', webp, 440, 150, 80, 40, {{contentType: 'image/webp', fit: 'cover', crop: {{left: .1, right: .1, top: 0, bottom: 0}}}});
f.matrix('mat', [['1', '0'], ['0', '1']], 440, 220, {{fill: '#DCEEE4', mutedFill: '#F4F5F6', stroke: '#427462', strokeWidth: .5}});
await f.export({json.dumps(str(out))}, {{
  contract: {{
    slides: [{{
      nodes: {{a: 'Input', b: 'Output', lbl: 'Caption'}},
      edges: [['a', 'b']],
      exactEdges: false,
      groups: ['mat'],
      nativeOnly: false,
      images: ['pic1', 'pic2'],
      exactImages: true,
    }}]
  }}
}});
""")
        self.assertTrue(self.P.validate(out)['passed'])
        contract = json.loads(out.with_suffix('.contract.json').read_text(encoding='utf8'))
        self.assertTrue(self.P.inspect(out, contract)['passed'])
        flow = self.F.audit(out)
        self.assertEqual(flow['summary'], {'connectors': 4, 'requiringRenderedReview': 0, 'geometryUnchecked': 0})

        with zipfile.ZipFile(out) as z:
            media = [n for n in z.namelist() if n.startswith('ppt/media/')]
            self.assertEqual(len(media), 1, media)
            self.assertTrue(media[0].endswith('.png'))
            root = self.P.xml(z.read('ppt/slides/slide1.xml'))
            mod_bp = self.P.lookup(root, 'a').find('.//a:bodyPr', self.P.NS)
            self.assertEqual((mod_bp.get('lIns'), mod_bp.get('rIns'), mod_bp.get('tIns'), mod_bp.get('bIns')),
                             ('47625', '47625', '19050', '19050'))
            lbl = self.P.lookup(root, 'lbl')
            lbl_bp = lbl.find('.//a:bodyPr', self.P.NS)
            self.assertEqual((lbl_bp.get('lIns'), lbl_bp.get('rIns'), lbl_bp.get('tIns'), lbl_bp.get('bIns')),
                             ('0', '0', '19050', '19050'))
            self.assertIsNotNone(lbl.find('p:spPr/a:noFill', self.P.NS))
            self.assertIsNone(lbl.find('p:spPr/a:solidFill', self.P.NS))
            self.assertIsNotNone(lbl.find('p:spPr/a:ln/a:noFill', self.P.NS))
            self.assertEqual(self.F.boundary_state(lbl), 'transparent')
            for cname in ('skip-top', 'skip-bot', 'loop-left', 'loop-right'):
                cx = self.P.lookup(root, cname)
                self.assertIsNone(cx.find('p:spPr/a:solidFill', self.P.NS))
                self.assertIsNone(cx.find('p:spPr/a:noFill', self.P.NS))

    def test_runtime_autodetects_local_venv(self):
        node, env = find_node_env()
        if not node:
            self.skipTest('Node.js required')
        skill = self.dir / 'skill'
        (skill / 'scripts').mkdir(parents=True)
        shutil.copy2(self.edition / 'scripts/runtime.mjs', skill / 'scripts/runtime.mjs')
        venv_py = skill / ('.venv/Scripts/python.exe' if os.name == 'nt' else '.venv/bin/python')
        venv_py.parent.mkdir(parents=True)
        venv_py.write_text('#!/bin/sh\n', encoding='utf8')
        env.pop('FIGURE_PYTHON', None)
        res = subprocess.run(
            [node, '-e', f"import({json.dumps((skill / 'scripts/runtime.mjs').as_uri())}).then(m => console.log(m.python))"],
            env=env, capture_output=True, text=True,
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(Path(res.stdout.strip()).resolve(), venv_py.resolve())

    def test_typography_pt_scaling_subtitle_and_rich_runs(self):
        out = self.dir / 'typography-check.pptx'
        fig_url = (self.edition / 'scripts/figure.mjs').resolve().as_uri()
        self.run_js(f"""
import {{Figure}} from {json.dumps(fig_url)};
const f = new Figure({{width: 1008, height: 540, publicationWidthMm: 177.8, title: 'Typography checks'}});
if (f.pt(10) !== 20) throw new Error('Expected f.pt(10) === 20 on 1.5x canvas, got ' + f.pt(10));
f.panel('stage', 'Stage 1: Encoding', 24, 24, 960, 492);
f.module('enc', 'Encoder', 80, 140, 260, 96, {{subtitle: '6x Transformer blocks'}});
f.module('dec', 'Decoder', 520, 140, 260, 96, {{subtitle: 'Linear projection'}});
f.label('eq', [
  {{text: 'z', italic: true, size: f.pt(10.5)}},
  {{text: 't', italic: true, size: f.pt(10.5), subscript: true}},
  {{text: ' = f(x)', size: f.pt(10.5)}},
], 340, 290, 220, 44);
f.connect('flow', 'enc', 'dec');
await f.export({json.dumps(str(out))});
""")
        self.assertTrue(self.P.validate(out)['passed'])
        insp = self.P.inspect(out, pub_width_mm=177.8)
        self.assertTrue(insp['passed'], insp['errors'])
        self.assertEqual(insp['warnings'], [], insp['warnings'])
        typo = insp['slides'][0]['typography']
        self.assertAlmostEqual(typo['scaleFactor'], 2 / 3, places=3)
        self.assertGreaterEqual(typo['boldRuns'], 3)
        self.assertGreaterEqual(typo['printedPtRange'][0], 6.5)
        self.assertLessEqual(typo['printedPtRange'][1], 12.0)
        objs = {o['name']: o for o in insp['slides'][0]['objects']}
        self.assertEqual(objs['enc']['text'], 'Encoder\n6x Transformer blocks')
        self.assertEqual(objs['eq']['text'], 'zt = f(x)')
        self.assertGreater(objs['stage.title']['fontPt'][0], objs['enc']['fontPt'][0])
        self.assertEqual(len(objs['enc']['fontPt']), 2)


for edition_name, edition_path in EDITIONS.items():
    globals()[edition_name + 'SharedRefinements'] = type(
        edition_name + 'SharedRefinements', (SharedScriptFixes, unittest.TestCase), {'edition': edition_path}
    )

for edition_name, edition_path in PORTABLE.items():
    globals()[edition_name + 'PortableRefinements'] = type(
        edition_name + 'PortableRefinements', (PortableEngineRefinements, unittest.TestCase), {'edition': edition_path}
    )


class AntigravityPluginTests(unittest.TestCase):
    PLUGIN_ROOT = ROOT / 'ports/antigravity/plugin'
    ALLOWED_FIELDS = {
        'name', 'displayName', 'version', 'description', 'logo',
        'author', 'homepage', 'repository', 'suggestedPrompts', 'disabled',
    }

    def test_plugin_manifest_logo_and_readme(self):
        manifest = json.loads((self.PLUGIN_ROOT / 'plugin.json').read_text(encoding='utf8'))
        self.assertEqual(manifest['name'], 'paper-figure')
        self.assertTrue(set(manifest).issubset(self.ALLOWED_FIELDS), set(manifest) - self.ALLOWED_FIELDS)
        self.assertEqual(manifest.get('logo'), 'assets/logo.svg')
        logo = self.PLUGIN_ROOT / manifest['logo']
        self.assertTrue(logo.is_file())
        import xml.etree.ElementTree as ET
        svg = ET.fromstring(logo.read_text(encoding='utf8'))
        self.assertTrue(svg.tag.endswith('svg'))
        self.assertEqual(svg.attrib.get('viewBox'), '0 0 128 128')
        self.assertTrue((self.PLUGIN_ROOT / 'README.md').is_file())
        self.assertTrue((self.PLUGIN_ROOT / 'LICENSE').is_file())
        prompts = manifest.get('suggestedPrompts', [])
        self.assertTrue(1 <= len(prompts) <= 3 and all(isinstance(p, str) and p.strip() for p in prompts))

    def test_antigravity_guides_cover_cli_and_app_ide_surfaces(self):
        skill = self.PLUGIN_ROOT / 'skills/paper-figure'
        skill_md = (skill / 'SKILL.md').read_text(encoding='utf8')
        env_md = (skill / 'references/antigravity-environment.md').read_text(encoding='utf8')
        opt_md = (skill / 'references/image-options.md').read_text(encoding='utf8')
        for text in (skill_md, env_md, opt_md):
            self.assertIn('generate_image', text)
            self.assertIn('image-generator', text)
        self.assertIn('~/.gemini/antigravity-cli/plugins/paper-figure/', env_md)
        self.assertIn('~/.gemini/config/plugins/paper-figure/', env_md)
        self.assertIn('.agents/plugins/paper-figure/', env_md)


if __name__ == '__main__':
    unittest.main(verbosity=2)
