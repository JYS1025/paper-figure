"""Check the portable catalog against the public reading sheet without needing PDF files."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT/'skills/paper-figure'
ATLAS = ROOT/'scripts/figure_atlas'
ASSETS = SKILL/'assets'
COMMAND = SKILL/'scripts/styles.mjs'


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


BOOK = read(ASSETS/'style-books.json')


class StyleSources(unittest.TestCase):
    def test_venue_boundaries_and_all_figure_ids(self):
        catalog = read(ATLAS/'catalog.json')
        readings = {x['id']: x for x in read(ATLAS/'study.json')['readings']}
        source = {f['id']: (p, f) for p in catalog['papers'] for f in p['figures']}
        cases = BOOK['presets']
        self.assertEqual(set(cases), set(source))
        self.assertEqual(set(cases), set(readings))
        self.assertEqual({k for k, c in cases.items() if c['featured']}, set(catalog['priority']))
        self.assertEqual(len(BOOK['venues']), 18)
        self.assertEqual(len(BOOK['papers']), 75)
        self.assertEqual(sum(v['papers'] == 1 for v in BOOK['venues'].values()), 8)
        for slug, v in BOOK['venues'].items():
            group = {k for k, c in cases.items() if c['venue'] == slug}
            refs = {k for k, (p, _) in source.items() if p['venue'] == v['name']}
            self.assertEqual(refs, group)
            self.assertEqual(v['figures'], len(group))
            self.assertEqual(v['papers'], len({source[k][0]['id'] for k in group}))
            self.assertEqual(v['featured'], len(group.intersection(catalog['priority'])))
            for family, n in v['fontPapers'].items():
                self.assertEqual(n, len({cases[k]['paper'] for k in group if family in cases[k]['observedFonts']}))
        for uid, c in cases.items():
            p, f = source[uid]
            self.assertEqual(c['figure'], f['number'])
            self.assertEqual(c['paper'], p['id'])
            self.assertEqual(c['rule'], readings[uid]['rule'])
            self.assertEqual(c['apply'], readings[uid]['reuse'])
            self.assertEqual(BOOK['papers'][c['paper']]['publication'], p['publication'])
            self.assertTrue(p['publication'].startswith('https://'))
        self.assertFalse(cases['vit-f1']['observedFonts'])
        self.assertEqual(BOOK['venues']['nature']['fontPapers']['Helvetica Neue'], 10)

    def test_derived_and_existing_families_remain_distinct(self):
        books = BOOK['palettes']
        readings = {x['id']: x for x in read(ATLAS/'study.json')['readings']}
        self.assertEqual(len(books), 28)
        self.assertEqual({x['options']['palette'] for x in BOOK['presets'].values()}, set(books))
        for src in read(ASSETS/'color-books.json')['books']:
            b = books[src['id']]
            self.assertEqual(b['kind'], 'authored')
            self.assertEqual(b['neutral'], src['neutral'])
            self.assertEqual(b['colors'], {k: dict(**c, text=src['neutral']['ink']) for k, c in src['colors'].items()})
        measured = [b for b in books.values() if b['kind'] == 'sampled']
        self.assertEqual(len(measured), 12)
        hbm = books['flash']['colors']['hbm']
        self.assertEqual((hbm['fill'], hbm['text']), ('#58A24E', '#000000'))
        self.assertEqual(sum(len(b['samples']) for b in measured), 35)
        for b in measured:
            source = readings[b['source']]
            self.assertEqual(b['cropLock'], source['lock'])
            for key, sample in b['samples'].items():
                self.assertTrue(any(p['kind'] == 'fill' and p['xywh'] == sample['xywh'] and p['label'] == sample['role']
                                    for p in source['probes']))

    def test_standalone_html_and_shared_logic(self):
        page = (ASSETS/'style-books.html').read_text(encoding='utf8')
        data = json.loads(page.split('<script id="data" type="application/json">')[1].split('</script>')[0])
        self.assertEqual(data, BOOK)
        self.assertNotIn('data:image/webp', page)
        self.assertNotIn('file:///', page)
        script = page.split('<script type="module">')[1].split('</script>')[0]
        self.assertIn((SKILL/'scripts/style-core.mjs').read_text(encoding='utf8'), script)
        for b in read(ASSETS/'color-books.json')['books']:
            self.assertIn('style-books.html#palette='+b['id'], (ASSETS/'color-books.html').read_text(encoding='utf8'))
        if shutil.which('node'):
            subprocess.run(['node', '--input-type=module', '--check'], input=script, text=True, check=True)


@unittest.skipUnless(shutil.which('node'), 'Node is required for portable style commands')
class StyleTransfer(unittest.TestCase):
    def test_each_preset_and_every_mix_round_trips(self):
        script = """
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {choose,restore,previewSVG,specimen,figureStyle,venueId} from './scripts/style-core.mjs';
const book=JSON.parse(fs.readFileSync('assets/style-books.json'));
assert.equal(venueId(book,'Nat Methods'),'nature-methods');
assert.equal(venueId(book,'nature'),'nature');
assert.equal(venueId(book,'NIPS'),'neurips');
assert.throws(()=>venueId(book,'Nat'));
assert.throws(()=>choose(book,'__proto__'));
assert.throws(()=>choose(book,'vggt-f2',{font:'constructor'}));
for(const [id,p] of Object.entries(book.presets)){
  const s=choose(book,p.venue+'-'+id);
  assert.deepEqual(restore(book,JSON.parse(JSON.stringify(s))),s);
  assert.deepEqual(s.options,p.options);
  assert.ok(previewSVG(s).includes('<text'));
}
const shape=s=>specimen(s).map(({color,ink,...rest})=>rest),base=shape(choose(book,'mae-f1'));
for(const palette in book.palettes)for(const font in book.fonts)for(const lines in book.lines)for(const scale in book.scales){
  const s=choose(book,'mae-f1',{palette,font,lines,scale},'연구실','A = control');
  assert.deepEqual(restore(book,JSON.parse(JSON.stringify(s))),s);
  assert.deepEqual(shape(s),base);
  const look=figureStyle({pt:n=>2*n},s);
  assert.equal(look.type('row').size,s.type.roles.row[0]*2);
  assert.equal(look.line().width,s.lines.roles.flow.pt*2);
  assert.equal(look.type().font,book.fonts[font][0]);
  for(const [k,c] of Object.entries(s.palette.colors))assert.equal(look.box(k).color,c.text);
}
const bad=structuredClone(choose(book,'vggt-f2'));
bad.palette.colors.apricot.fill='#000000';
assert.throws(()=>restore(book,bad));
assert.throws(()=>figureStyle({},bad,'Arial, sans-serif'));
"""
        subprocess.run(['node', '--input-type=module'], input=script, text=True, cwd=SKILL, check=True)

    def test_legacy_json_for_each_comparison(self):
        src = read(SKILL/'examples/type-color.json')
        with tempfile.TemporaryDirectory() as tmp:
            legacy = Path(tmp)/'comparison.json'
            for palette, p in src['palettes'].items():
                for face, f in src['faces'].items():
                    fills = {k: v['rgb'] for k, v in zip('ABC', src['observations'][p['source']]['colors'])}
                    data = dict(palette=palette, face=face, widthMM=src['widthMM'], inks=src['inks'], fills=fills,
                                fontFamily=f['family'], roles=src['roles'], sources=dict(palette=p['source'], face=f['source']))
                    legacy.write_text(json.dumps(data), encoding='utf8')
                    item = json.loads(subprocess.check_output(['node', COMMAND, 'show', legacy], cwd=tmp))
                    self.assertEqual(item['type']['roles'], src['roles'])
                    self.assertEqual(item['type']['families'], f['family'].split(', '))
                    self.assertEqual([v['fill'] for v in item['palette']['colors'].values()], list(fills.values()))
                    self.assertEqual(item['options']['palette'], palette)
            data['fills']['A'] = '#000000'
            legacy.write_text(json.dumps(data), encoding='utf8')
            self.assertNotEqual(subprocess.run(['node', COMMAND, 'show', legacy], capture_output=True).returncode, 0)

    def test_project_names_symlink_install_and_protected_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/'installed').symlink_to(SKILL, target_is_directory=True)
            cmd = ['node', root/'installed/scripts/styles.mjs']
            def run(*args):
                return subprocess.check_output([*cmd, *args], cwd=root)
            cases = run('list', 'Nature Methods', '--rule', 'join').decode().splitlines()[1:]
            self.assertEqual([c.split()[0] for c in cases], ['kilosort4-f5'])
            run('save', 'vggt-f2', '@논문 도식', '--palette', 'sage-lavender', '--font', 'neue', '--note', '세이지 = 입력')
            file = root/'figure-styles/논문 도식.json'
            saved = read(file)
            self.assertEqual(saved['note'], '세이지 = 입력')
            self.assertEqual(json.loads(run('show', '@논문 도식')), saved)
            for args in [('save', 'mae-f1', '@논문 도식'), ('save', 'mae-f1', '@../bad'),
                         ('save', 'mae-f1', 'oops.json', '--palette', 'guess'), ('list', 'Nat')]:
                self.assertNotEqual(subprocess.run([*cmd,*args], cwd=root, capture_output=True).returncode, 0)
            self.assertFalse((root/'oops.json').exists())
            self.assertEqual(read(file), saved)
            run('preview', file, 'preview.svg')
            svg = ET.parse(root/'preview.svg').getroot()
            self.assertEqual(svg.get('font-family').split(', ')[0], 'Helvetica Neue')
            self.assertEqual(svg.find('.//*[@id="before-A"]').get('fill'), '#E3EFEB')
            order = sorted((float(x.get('y')), x.text) for x in svg.findall('.//{*}text')
                           if x.get('id').startswith('after-') and x.get('id').endswith('-id'))
            self.assertEqual(''.join(r[1] for r in order), 'BDAC')
            self.assertEqual(len(svg.findall('.//{*}text')), 20)


if __name__ == '__main__':
    unittest.main()
