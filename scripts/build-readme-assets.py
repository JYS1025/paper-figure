#!/usr/bin/env python3
"""Build local README artwork with Python and Node.js. Counters use update-repo-badges.py."""
import json
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/images/readme'
OUT.mkdir(parents=True, exist_ok=True)

for filename, label, fill in [('codex', 'Get Codex skill', '#A6CBBB'), ('claude', 'Get Claude skill', '#B8ADCE')]:
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="204" height="44" viewBox="0 0 204 44" role="img" aria-label="Download the {filename} skill ZIP">
<title>Download the {filename} skill ZIP</title>
<rect x="0.5" y="0.5" width="203" height="43" rx="6" fill="{fill}" stroke="#617078" stroke-opacity="0.25"/>
<path d="M23 13v14m-5-5 5 5 5-5m-12 9h14" stroke="#17242C" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<text x="43" y="27" fill="#17242C" font-family="Arial,Helvetica,sans-serif" font-size="15" font-weight="600">{label}</text>
<path d="m185 19 3 3-3 3" stroke="#17242C" stroke-width="1.4" fill="none" stroke-linecap="round"/>
</svg>'''
    (OUT / f'download-{filename}.svg').write_text(svg)

install = (OUT / 'download-codex.svg').read_text().replace('Download the codex skill ZIP', 'Install via CLI').replace('Get Codex skill', 'Install via CLI')
install = install.replace('M23 13v14m-5-5 5 5 5-5m-12 9h14', 'M17 16l6 6-6 6m10 0h9')
(OUT / 'install-cli.svg').write_text(install)
print(f'Wrote install/download buttons to {OUT.relative_to(ROOT)}')


SKILL = ROOT / 'skills/paper-figure'
SANS = 'Arial, Helvetica, Liberation Sans, sans-serif'
INK = '#162F3A'
XMLNS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', XMLNS)


def fragment(element):
    return ET.tostring(element, encoding='unicode').strip().replace(f' xmlns="{XMLNS}"', '')


def banner(*, dark=False):
    """Turn a sheet into a circle. Both themes share the same editable geometry."""
    light_palette = ('#FFFFFF', '#161719', '#2247ED')
    dark_palette = ('#0D1117', '#EDF1F8', '#7898FF')
    background, ink, blue = dark_palette if dark else light_palette

    # The height stays fixed as the width and corner radius approach a circle.
    sheets = []
    count = 5
    for i in range(count):
        t = i / count
        x, y = 206 * t, -(46 * i) / count
        width, radius = 102 + 42 * t, 72 * t**1.24
        sheets.append(
            f'    <rect id="sheet-{i + 1}" x="{-width / 2:g}" y="-72" width="{width:g}" '
            f'height="144" rx="{radius:.2f}" transform="translate({x:g} {y:g}) rotate({36 * t:g})"/>'
        )
    pages = '\n'.join(sheets)
    return f'''<svg xmlns="{XMLNS}" width="1200" height="250" viewBox="0 0 1200 250" role="img" aria-labelledby="title desc">
  <title id="title">Paper Figure</title>
  <desc id="desc">Five overlapping sheets become progressively rounder, ending in a blue circle.</desc>
  <rect width="1200" height="250" fill="{background}"/>
  <g id="symbol" transform="translate(186 144) scale(.74)" stroke-width="5.7" stroke="{ink}" fill="{background}">
{pages}
    <circle id="figure" cx="206" cy="-46" r="72" fill="{blue}" stroke="{blue}"/>
  </g>
  <text id="wordmark" x="440" y="155" fill="{ink}" font-family="Helvetica Neue, Helvetica, Arial, Liberation Sans, sans-serif"
        font-size="110" font-weight="500" letter-spacing="-3.6" textLength="614" lengthAdjust="spacingAndGlyphs">Paper Figure</text>
</svg>
'''


def comparison():
    """Place two real CLI previews side by side, with independent SVG IDs."""
    panels = []
    with tempfile.TemporaryDirectory() as tmp:
        for offset, key in [(0, 'vggt-f2'), (310, 'flamingo-f3')]:
            svg = Path(tmp) / f'{key}.svg'
            cli = ['node', str(SKILL / 'scripts/styles.mjs')]
            subprocess.run([*cli, 'preview', key, svg], check=True, capture_output=True)
            style = json.loads(subprocess.check_output([*cli, 'show', key]))
            options = style['options']
            preset = ET.parse(svg).getroot()
            for node in preset.iter():
                if 'id' in node.attrib:
                    node.set('id', key + '-' + node.get('id'))
            samples = ''.join(
                f'<circle cx="{241+16*i}" cy="23" r="6.5" fill="{c["fill"]}" stroke="#172734" stroke-opacity=".14" stroke-width=".5"/>'
                for i, c in enumerate(style['palette']['colors'].values()))
            content = '\n'.join(fragment(node) for node in preset)
            panels.append(f'''<g transform="translate({offset} 0)">
  <text x="29" y="27" fill="{INK}" font-size="14" font-weight="bold">{key}</text>
  {samples}
  <g transform="translate(29 44)" font-family="{preset.get('font-family')}">
{content}
  </g>
  <text x="155" y="177" text-anchor="middle" fill="#415B62" font-size="11">{options['palette']}   ·   {options['font']}   ·   {options['lines']}</text>
</g>''')
    return f'''<svg xmlns="{XMLNS}" width="1240" height="388" viewBox="0 0 620 194" role="img" aria-labelledby="title desc" font-family="{SANS}">
<title id="title">One ranking in two figure styles</title>
<desc id="desc">Each panel sorts A, B, C and D by score. B has a score of five and ranks first in both styles.</desc>
<rect width="620" height="194" fill="white"/>
<path d="M310 15V179" stroke="#CCDAD7" stroke-width=".7"/>
{chr(10).join(panels)}
</svg>
'''


for name, asset in [
    ('paper-figure', banner()),
    ('paper-figure-dark', banner(dark=True)),
    ('style-comparison', comparison()),
]:
    ET.fromstring(asset)
    (OUT / f'{name}.svg').write_text(asset, encoding='utf-8')
    print(f'Wrote {name}.svg')
