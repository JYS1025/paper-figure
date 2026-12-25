"""Cross-format behavioral checks on actual saved files, including negative controls."""
import copy
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT/'skills/paper-figure'
PORT = ROOT/'ports/claude/paper-figure'
NODE = os.environ.get('FIGURE_NODE') or shutil.which('node')
ENV = {**os.environ, 'FIGURE_PYTHON': sys.executable, 'PYTHONDONTWRITEBYTECODE': '1'}
sys.path.insert(0, str(SKILL/'scripts'))
import contract as rules
import pptx
import flow_audit
import print_audit
import svg
sys.path.pop(0)


def command(*args, env=ENV, cwd=ROOT, success=True):
    p = subprocess.run(args, cwd=cwd, capture_output=True, text=True, env=env, timeout=100)
    if (p.returncode == 0) != success:
        raise AssertionError((p.stdout+p.stderr)[-1400:])
    return p


def available(lib, root):
    if not NODE:
        return False
    return subprocess.run([NODE, '-e', f"require({json.dumps(lib)})"], cwd=root,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0


class Assertions(unittest.TestCase):
    def test_parallel_edges_are_independent(self):
        one = {'from':'a', 'to':'b', 'name':'link', 'directed':True, 'dashed':True}
        two = {**one, 'name':'short', 'dashed':False}
        required = [['a','b'], {'from':'a', 'to':'b', 'dashed':True}]
        self.assertEqual([], list(rules.edge_errors(required, [one,two], True)))
        self.assertTrue(list(rules.edge_errors(required, [one], False)))
        self.assertTrue(list(rules.edge_errors(required, [two,two], True)))
        self.assertTrue(list(rules.edge_errors([['b','a']], [one], True)))
        self.assertTrue(list(rules.edge_errors([['a','b']], [one,two], True)))

    def test_undirected_allows_either_order_but_no_arrowheads(self):
        required = [{'from':'p','to':'q','directed':False}]
        edge = dict(name='x', directed=False, reverse=False, **{'from':'q','to':'p'})
        self.assertFalse(list(rules.edge_errors(required, [edge], True)))
        for key in ('reverse', 'directed'):
            self.assertTrue(list(rules.edge_errors(required, [{**edge,key:True}], True)))

    def test_reject_ambiguous_unsupported_assertions(self):
        for spec in (['a','b','c'], {'from':'a','to':'b','dashed':'false'}, {'to':'x'}, {'from':'a','to':'b','style':'red'}):
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                rules.edge_spec(spec)

    def test_page_size_floor_accounts_for_scripts(self):
        style = {'minBodyPt':7.5, 'minScriptPt':6, 'scriptRuns':0}
        self.assertEqual(print_audit.size_floor(style), 7.5)
        self.assertEqual(print_audit.size_floor({**style,'scriptRuns':1}), 6.0)

    def test_palette_and_group_contents(self):
        items = [dict(name='g', text=''),dict(name='a', text='X', fill='#AaBbCC')]
        c = {'nodes':{'a':'X'},'members':{'g':['a']},'fills':{'a':'#aabbcc'}}
        self.assertEqual(rules.check(c,items,[],{'g':['a']},[]), [])
        self.assertEqual(len(rules.check(c,items,[],{'g':['a','b']},[])), 1)
        items[1]['fill'] = None
        self.assertTrue(rules.check(c,items,[],{'g':['a']},[]))


class Files(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix='paper proof ')
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def raw(self, content, dim='width="89mm" height="44.5mm" viewBox="0 0 336 168"'):
        source = self.folder/'raw.svg'
        source.write_text(f'<svg xmlns="{svg.SVG}" {dim}>{content}</svg>',encoding='utf8')
        return source


class StaticSvg(Files):
    def test_arbitrary_standard_svg(self):
        source = self.raw('<g id="signal" font-size="12" transform="translate(20,30)">'
                          '<text id="label">A &amp; B<tspan>γ</tspan></text>'
                          '<path d="M10 40 q 10 10 100 30" fill="none" stroke="black"/></g>')
        before = source.read_bytes()
        c = {'slides':[{'nodes':{'label':'A & Bγ'},'groups':['signal']}]}
        r = svg.inspect(source,c)
        self.assertTrue(r['passed'])
        self.assertEqual(r['slides'][0]['typography']['printedPtRange'], [9.01,9.01])
        self.assertEqual(source.read_bytes(), before)

    def test_nonlocal_dangling_active_and_duplicate_content(self):
        for item in ('<image href="https://example.invalid/asset.png"/>','<use href="file:///tmp/f"/>',
                     '<script>1</script>', '<rect style="fill:url(http://example.invalid/)"/>',
                     '<style>@import "x";</style>', '<use href="#missing"/>', '<rect onclick="x"/>',
                     '<image href="data:image/svg+xml;base64,AAAA"/>','<g id="x"/><g id="x"/>',
                     '<path id="edge" data-from="x" data-to="y"/>'):
            with self.subTest(item=item):
                self.assertFalse(svg.inspect(self.raw(item))['passed'])

    def test_invalid_viewport_or_nonfinite_width(self):
        for dim in ('viewBox="0 0 0 50"', 'width="0" height="5"', 'viewBox="0 0 nan 32"'):
            with self.subTest(dim=dim), self.assertRaises(ValueError):
                svg.inspect(self.raw('',dim))
        for value in (0, -2, float('nan'), float('inf'), True):
            with self.subTest(value=value), self.assertRaises(ValueError):
                svg.inspect(self.raw(''), pub_width_mm=value)

    def test_only_static_xml_and_no_output_overwrite(self):
        source = self.raw('<text>label</text>')
        before = source.read_bytes()
        command(sys.executable, SKILL/'scripts/svg.py', source, '--output',source,success=False)
        self.assertEqual(before,source.read_bytes())
        with self.assertRaises(ValueError):
            svg.parse(b'<!DOCTYPE svg>'+before)

    def test_hidden_text_does_not_satisfy_a_label(self):
        s = self.raw('<g style="display:none"><text id="n">Label</text></g>')
        self.assertFalse(svg.inspect(s,{'slides':[{'nodes':{'n':'Label'}}]})['passed'])

    def test_flattened_svg_fails_native_contract(self):
        s = self.raw('<image id="art" href="data:image/png;base64,AAAA"/>')
        self.assertFalse(svg.inspect(s,{'slides':[{}]})['passed'])

    def test_size_override_uses_width_of_the_paper(self):
        s = self.raw('<text font-size="16">Label</text>', 'viewBox="0 0 672 360"')
        r = svg.inspect(s, {'publicationWidthMm':177.8,'slides':[{}]}, pub_width_mm=88.9)
        self.assertEqual(r['slides'][0]['typography']['printedPtRange'], [6,6])
        self.assertTrue(any('small printed text' in w for w in r['warnings']))

    def test_falsely_declared_marker_or_translated_node(self):
        edge = ('<rect width="10" height="10" id="a"/><circle id="b" cx="25" cy="5" r="5"/>'
                '<path id="e" d="M10 5L20 5" data-from="a" data-to="b" '
                'data-from-side="right" data-to-side="left" stroke="#111111"/>')
        c = {'slides':[{'edges':[{'from':'b','to':'a','directed':False}]}]}
        self.assertTrue(svg.inspect(self.raw(edge), c)['passed'])
        moved = edge.replace('id="a"', 'id="a" transform="translate(2 0)"')
        self.assertTrue(any('endpoint offset' in s for s in svg.inspect(self.raw(moved), c)['errors']))
        fake = edge.replace('id="e"', 'id="e" marker-end="url(#b)"')
        self.assertFalse(svg.inspect(self.raw(fake), c)['passed'])

    def test_legacy_loose_links_protected_on_move(self):
        old = ROOT/'output/gallery-graph-pooling-15/figure-v2.pptx'
        r = pptx.inspect(old)
        self.assertTrue(any('node-3: unattached' in w for w in r['warnings']))
        node = next(o for o in r['slides'][0]['objects'] if o['name']=='node-3')
        plan = {'sourceSha256':r['sha256'],'operations':[dict(node,slide=1,action='move',dx=3,dy=2)]}
        with self.assertRaisesRegex(ValueError,'would detach'):
            pptx.patch(old, self.folder/'out.pptx', plan)
        self.assertFalse((self.folder/'out.pptx').exists())

@unittest.skipUnless(NODE, 'Node.js is required for building examples')
class Exports(Files):
    def test_direct_numerical_example(self):
        command(NODE,SKILL/'examples/chirp.mjs', self.folder)
        source = self.folder/'chirp.svg'
        report = svg.inspect(source, json.loads(source.with_suffix('.contract.json').read_text()))
        self.assertTrue(report['passed'], report['errors'])
        self.assertFalse(report['warnings'])
        self.assertEqual(report['slides'][0]['counts']['images'],0)
        self.assertEqual(len(ElementTree.parse(source).findall(".//*[@data-seconds]")), 81)

    def test_dependency_free_svg_and_shared_geometry(self):
        root = self.folder/'skill'
        for file in ('scripts/figure.mjs','scripts/runtime.mjs','scripts/vector.mjs',
                     'examples/coarsening.mjs','examples/coarsening.json'):
            (root/file).parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(SKILL/file, root/file)
        env = {k:v for k,v in ENV.items() if k not in ('ARTIFACT_NODE_MODULES','NODE_PATH','RUNTIME_NODE_MODULES')}
        command(NODE,root/'examples/coarsening.mjs',self.folder,'svg',cwd=self.folder,env=env)
        src = self.folder/'coarsening.svg'
        contract = json.loads(src.with_suffix('.contract.json').read_text())
        proof = svg.inspect(src,contract)
        self.assertTrue(proof['passed'], proof['errors'])
        self.assertEqual(proof['warnings'], [])
        slide = proof['slides'][0]
        self.assertEqual(slide['counts']['edges'],14)
        self.assertEqual(slide['counts']['images'],0)
        self.assertTrue(all(set(e['endpointOffsets'])=={'from','to'} for e in slide['edges']))
        self.assertFalse(any(e['directed'] for e in slide['edges']))
        bad = copy.deepcopy(contract)
        bad['slides'][0]['nodes']['wAA']='0'
        self.assertFalse(svg.inspect(src,bad)['passed'])
        old = src.read_bytes()
        command(NODE,root/'examples/coarsening.mjs',self.folder,'svg',cwd=self.folder,env=env,success=False)
        self.assertEqual(old,src.read_bytes())

    def test_invalid_output_inputs_and_contract_collision(self):
        module = json.dumps((SKILL/'scripts/figure.mjs').as_uri())
        program = f'import {{Figure}} from {module};\n'+"""
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
const f=new Figure();
assert.throws(()=>f.label('x','X',5,6,7,8,{size:NaN}));
assert.throws(()=>f.label('x',[{text:'x',subscript:true,superscript:true}],0,0,10,10));
assert.throws(()=>f.path('bad',[['M',0,0],['C',1,2]]));
assert.throws(()=>f.path('bad',[[1,2],[3,4]],{width:-1}));
f.label('n','N',10,10,40,40);
await assert.rejects(f.export('wrong.pdf'));
await fs.writeFile('f.contract.json','{"slides":[{"nodes":{"n":"prior"}}]}');
await assert.rejects(f.export('f.svg',{contract:{slides:[{nodes:{n:'N'}}]}}));
await assert.rejects(f.export('g.svg',{contract:{publicationWidthMm:89,slides:[{}]}}));
"""
        command(NODE,'--input-type=module','-e',program,cwd=self.folder)
        self.assertEqual([f.name for f in self.folder.iterdir()],['f.contract.json'])

    @unittest.skipUnless(available('sharp', SKILL), 'sharp required for rendering')
    def test_correct_physical_previews_and_preservation(self):
        s = self.raw('<text x="50" y="60" font-size="20">Fig</text>', 'viewBox="0 0 672 360"')
        saved = s.read_bytes()
        qa = self.folder/'qa'
        cmd = (sys.executable, SKILL/'scripts/render.py', s, qa, '--pub-width-mm','88.9')
        command(*cmd)
        with Image.open(qa/'publication-1.png') as png:
            self.assertEqual(png.size, (336,180))
        with Image.open(qa/'grayscale-1.png') as png:
            self.assertEqual(png.mode,'L')
        command(*cmd,success=False)
        self.assertEqual(s.read_bytes(),saved)

    @unittest.skipUnless(available('pptxgenjs', PORT), 'portable presentation runtime required')
    def test_coarsening_native_move(self):
        command(NODE,PORT/'examples/coarsening.mjs',self.folder)
        src = self.folder/'coarsening.pptx'
        self.assertTrue(pptx.validate(src)['passed'])
        contract = json.loads(src.with_suffix('.contract.json').read_text())
        r = pptx.inspect(src, contract)
        self.assertTrue(r['passed'],r['errors'])
        self.assertEqual(len(r['slides'][0]['edges']),14)
        root = pptx.xml(pptx.load(src)['ppt/slides/slide1.xml'])
        self.assertTrue(root.findall('.//a:quadBezTo',pptx.NS))
        self.assertTrue(root.findall('.//a:cubicBezTo',pptx.NS))
        objects = r['slides'][0]['objects']
        n = next(o for o in objects if o['name']=='v3')
        out = self.folder/'after.pptx'
        pptx.patch(src,out,{'sourceSha256':r['sha256'], 'operations':[dict(n,slide=1,action='move',dx=10,dy=-4)]})
        result = pptx.inspect(out,contract)
        self.assertTrue(result['passed'],result['errors'])
        fingerprints = {o['name']:o['fingerprint'] for o in objects}
        changed = {o['name'] for o in result['slides'][0]['objects'] if fingerprints[o['name']]!=o['fingerprint']}
        self.assertEqual(changed, {'v3','edge1_3','edge2_3','edge3_4','edge3_8'})
        self.assertTrue(pptx.validate(out)['passed'])
        self.assertEqual(flow_audit.audit(out)['summary']['requiringRenderedReview'],0)
        if os.environ.get('FIGURE_SOFFICE') and os.environ.get('FIGURE_PDFTOPPM'):
            qa = self.folder/'qa'
            command(sys.executable, SKILL/'scripts/render.py',out,qa,'--pub-width-mm','88.9')
            with Image.open(qa/'publication-1.png') as image:
                self.assertEqual(image.size,(336,138))
            if importlib.util.find_spec('pdfplumber'):
                measured = json.loads((qa/'printed-text.json').read_text())
                self.assertTrue(measured['available'])
                self.assertLess(measured['pages'][0]['printedPtRange'][0],4)
                self.assertTrue(any('measured glyph' in w for w in measured['warnings']))

    def check_dual(self, skill):
        command(NODE,skill/'examples/token-encoding.mjs',self.folder)
        src = self.folder/'token-encoding.pptx'
        xml = src.with_suffix('.svg')
        spec = json.loads(src.with_suffix('.contract.json').read_text())
        self.assertTrue(pptx.validate(src)['passed'])
        self.assertEqual(flow_audit.audit(src)['summary']['requiringRenderedReview'],0)
        root = pptx.xml(pptx.load(src)['ppt/slides/slide1.xml'])
        self.assertEqual(root.xpath('count(.//a:rPr[@baseline="-23000"])',namespaces=pptx.NS),15)
        for inspect,file in [(svg.inspect,xml),(pptx.inspect,src)]:
            with self.subTest(file=file):
                r = inspect(file,spec)
                self.assertTrue(r['passed'],r['errors'])
                self.assertFalse(r['warnings'])
                self.assertEqual(len(r['slides'][0]['edges']),11)
                bad = copy.deepcopy(spec)
                bad['slides'][0]['edges'][7]['dashed']=False
                self.assertFalse(inspect(file,bad)['passed'])
                bad = copy.deepcopy(spec)
                bad['slides'][0]['members']['retainedTokens'].remove('kept4')
                self.assertFalse(inspect(file,bad)['passed'])
                bad = copy.deepcopy(spec)
                bad['slides'][0]['fills']['input3']='#00665C'
                self.assertFalse(inspect(file,bad)['passed'])

    @unittest.skipUnless(available('pptxgenjs', PORT), 'portable presentation runtime required')
    def test_portable_semantic_parity(self):
        self.check_dual(PORT)

    @unittest.skipUnless(os.environ.get('ARTIFACT_NODE_MODULES'), 'Codex presentation runtime required')
    def test_codex_semantic_parity(self):
        self.check_dual(SKILL)

    def test_cropped_picture_id_is_the_image(self):
        program = f"import {{Figure}} from {json.dumps((SKILL/'scripts/figure.mjs').as_uri())};\n"+"""
import fs from 'node:fs/promises';
const f=new Figure();
f.image('sample',await fs.readFile(process.argv[1]),0,5,100,80,{crop:{top:.2,bottom:.3,left:.1,right:0}});
await f.export('cropped.svg');
"""
        command(NODE,'--input-type=module','-e',program, SKILL/'assets/astronaut.png',cwd=self.folder)
        source = self.folder/'cropped.svg'
        spec = {'slides':[{'nativeOnly':False,'images':['sample'],'exactImages':True}]}
        self.assertTrue(svg.inspect(source,spec)['passed'])
        n = ElementTree.parse(source).find(".//*[@id='sample']")
        self.assertEqual(n.tag,'{'+svg.SVG+'}image')


if __name__ == '__main__':
    unittest.main()
