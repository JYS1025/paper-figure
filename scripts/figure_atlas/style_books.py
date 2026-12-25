#!/usr/bin/env python3
"""Compile portable style books from the curated, public part of the local study."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SKILL = ROOT / 'skills/paper-figure'
ASSETS = SKILL / 'assets'
STUDY = ROOT / 'output/figure-atlas/design/evidence.json'

# Keep only intentional categorical assignments. Do not take colors from a heatmap,
# raster pixels, a photograph or a frequency ranking. Order is part of the recipe.
VECTOR = {
    'mist': ('mamba-f3', '연산 구분', 'projection sequence nonlinear', [0, 1, 2]),
    'apricot': ('vggt-f2', '프레임 추적', 'apricot leaf sky', [0, 1, 2]),
    'blue': ('flamingo-f3', '고정 층과 추가 층', 'frozen learned container', [1, 2, 0]),
    'mae': ('mae-f1', '가시·마스크·출력', 'visible mask decoded', [0, 1, 2]),
    'bert': ('bert-f2', '토큰과 임베딩', 'input token segment position', [0, 1, 2, 3]),
    'vit': ('vit-f1', '반복 블록', 'attention norm mlp', [0, 1, 2]),
    'dit': ('dit-f3', '연산과 외곽', 'attention norm block', [1, 2, 0]),
    'clip': ('clip-f1', '두 입력과 대응', 'image text pair', [0, 1, 2]),
    'delta': ('clip-f4', '부호가 있는 차이', 'negative positive', [0, 1]),
    'kilosort': ('kilosort4-f5', '단계와 진행선', 'step path', [0, 1]),
    'rastermap': ('rastermap-f2', '기록과 사건', 'speed sound reward', [0, 1, 2]),
    'flash': ('flashattention-f1', '메모리와 실행 시간', 'hbm sram time', [0, 2, 4]),
}
# A venue directs attention to particular comparisons within this sample.
# Work from a named paper even if several editions were available for the venue.
FOCUS = {
    'CVPR': '프레임을 추적할 때는 VGGT, 토큰의 생략과 복원은 MAE, 결과의 국소 확대는 Marigold를 참고하세요.',
    'ICCV': '블록 대안은 DiT, 공간 해상도는 Swin, 예시와 전체 결과의 구분은 SAM에서 살펴보세요.',
    'ICML': 'CLIP의 두 사례는 입력 간 대응과 부호 있는 변화량을 따로 다룹니다. 반복 과정은 GNS와 Whisper를 비교하세요.',
    'NeurIPS': '학습 여부와 신호 경로는 Flamingo, 자원과 실행 시간의 근거는 FlashAttention에서 분리해 읽으세요.',
    'Nature': '사례와 집계는 AlphaFold, 반복 실험의 공통축은 Aurora, 행과 열의 방향은 FlyWire에서 확인하세요.',
    'Nature Methods': 'Kilosort4처럼 조건별 결과를 연결하거나 Squidpy처럼 같은 단면에서 다른 양을 비교할 수 있습니다.',
    'Nature Ecology & Evolution': 'Canopy 사례에서 예측량과 불확실성은 서로 다른 범례로, 연도별 같은 양은 공통 척도로 읽습니다.',
    'Nature Neuroscience': 'Rastermap은 정렬된 행과 시간축을 서로 다른 패널과 공유합니다. 각 축이 어디까지 이어지는지 정하세요.',
    'ICLR': 'ViT의 반복 블록, MeshGraphNets의 공간 비교, LoRA의 행렬 정규화 중 필요한 관계를 고르세요.',
    'IEEE VIS': 'CNN Explainer의 세부 확대와 reVISit의 조건별 응답 정렬에서 독자가 따라갈 한 항목을 고르세요.',
    'RSS': '정책 비교는 Diffusion Policy의 좌표를, 동작 사진과 곡선은 ALOHA의 시간 기준을 참고하세요.',
    'Scientific Data': 'Reef Cover의 관측 층과 GLOBMAP의 차이 지도를 구분하세요. 관측값에 쓰인 색과 도식의 주석은 따로 정합니다.',
    'COLM': 'Mamba의 두 대안을 나란히 비교할지, 시간에 따른 상태 갱신을 따라갈지 정하세요.',
    'CoRL': 'RT-2에서 텍스트 응답이 실제 행동으로 옮겨갈 때 표현과 단위가 달라지는 경계를 확인하세요.',
    'ECCV': 'DETR에서 질의의 정체성과 공간 반응의 세기를 각각 어떻게 읽는지 확인하세요.',
    'NAACL': 'BERT의 입력과 임베딩처럼 같은 위치를 공유하는 열을 정렬하고 특수 토큰까지 세어 보세요.',
    'SIGGRAPH': 'TokenVerse에서 학습과 적용 시 달라지는 경로와 결과 예시를 배열하는 기준을 따로 살펴보세요.',
    'TMLR': 'DINOv2에서 특징 지도의 색 좌표와 과제별 성능 지표가 각각 어디까지 비교 가능한지 확인하세요.',
}
ALIASES = {
    'Nature Methods': ['Nat Methods', 'Nat Meth'], 'Nature': ['네이처'],
    'Nature Neuroscience': ['Nat Neurosci'], 'Nature Ecology & Evolution': ['Nat Ecol Evol', 'Nature Ecology and Evolution'],
    'NeurIPS': ['NIPS'], 'IEEE VIS': ['VIS'], 'Scientific Data': ['Sci Data'],
    'RSS': ['Robotics Science and Systems'], 'NAACL': ['NAACL-HLT'],
}
FACES = {'arial': 'Arial', 'helvetica': 'Helvetica', 'neue': 'Helvetica Neue', 'myriad': 'Myriad Pro',
         'graphik': 'Graphik Naturel', 'nunito': 'Nunito', 'dejavu': 'DejaVu Sans', 'roboto': 'Roboto'}


def read(file):
    return json.loads(file.read_text(encoding='utf8'))


def contrast(a, b):
    def lum(v):
        rgb = [int(v[i:i+2], 16)/255 for i in (1, 3, 5)]
        return sum(w*(c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4)
                   for w, c in zip((.2126, .7152, .0722), rgb))
    lo, hi = sorted((lum(a), lum(b)))
    return (hi+.05)/(lo+.05)


def sampled(color, ink):
    # Preserve the measured paint exactly. Generate separate, legible small marks.
    # Thin 7 pt numerals got faint on the HBM green in the column-width proof.
    # Give ink some margin above the 4.5 screening floor before preferring it to black/white.
    text = ink if contrast(ink, color) >= 5 else max(('#FFFFFF', '#000000'), key=lambda c: contrast(c, color))
    for step in range(6, -1, -1):
        accent = '#' + ''.join(f'{int(color[i:i+2], 16)*step//10:02X}' for i in (1, 3, 5))
        if contrast(color, accent) >= 3:
            break
    return dict(fill=color, stroke=ink if contrast(color, ink) >= 3 else '#000000', accent=accent, text=text)


def books(rows, spec):
    result = {}
    for b in read(ASSETS/'color-books.json')['books']:
        colors = {k: dict(**c, text=b['neutral']['ink']) for k, c in b['colors'].items()}
        result[b['id']] = dict(name=b['name_ko'], kind='authored', colors=colors, neutral=b['neutral'],
                               allocation=b['allocation'], caution=b['caution'])
    inks = spec['inks']
    neutral = dict(canvas=inks['paper'], ink=inks['text'], connector=inks['outline'],
                   surface='#F2F4F6', secondary_text='#465863', stroke='#687785')
    for key, (source, name, families, order) in VECTOR.items():
        row = rows[source]
        marks = [m for m in row['metrics']['marks'] if m['kind'] == 'fill']
        chosen = [marks[i] for i in order]
        if key in result or any(m['alpha'] != 255 for m in chosen) or len(chosen) != len(families.split()):
            raise ValueError(f'Check categorical samples in {source}')
        if key in spec['palettes']:
            obs = spec['observations'][source]
            if [m['rgb'] for m in chosen] != [m['rgb'] for m in obs['colors']] or row['lock'] != obs['cropLock']:
                raise ValueError(f'Color proof differs from {source}')
        colors = {k: sampled(m['rgb'], inks['text']) for k, m in zip(families.split(), chosen)}
        evidence = {k: dict(role=m['label'], xywh=m['xywh']) for k, m in zip(colors, chosen)}
        result[key] = dict(name=name, kind='sampled', source=source, colors=colors, neutral=neutral,
                           samples=evidence, cropLock=row['lock'])
    for key, book in result.items():
        for c in book['colors'].values():
            if any(contrast(c[role], c['fill']) < target for role, target in [('text', 4.5), ('stroke', 3), ('accent', 3)]):
                raise ValueError(f'Check foreground use in {key}')
    return result


def build(study):
    if study['scope'] != 'curated' or study['schema'] != 'figure-atlas.design.v1':
        raise ValueError('Compile only from the complete curated edition')
    rows = {r['id']: r for r in study['readings']}
    if len(rows) != len(study['readings']) or len(rows) != study['summary']['figures']:
        raise ValueError('Duplicate or missing readings')
    spec = read(SKILL/'examples/type-color.json')
    palettes = books(rows, spec)
    fonts = {k: f['family'].split(', ') for k, f in spec['faces'].items()}
    for key, first in FACES.items():
        fonts[key] = list(dict.fromkeys([first, 'Arial', 'Helvetica', 'Liberation Sans', 'sans-serif']))
    lines = {}
    for key, source in read(SKILL/'examples/line-styles.json').items():
        lines[key] = dict(source=source['source'], roles={k: dict(pt=v['pt'], rgb=v['rgb'])
                                                         for k, v in source['roles'].items()})
    scales = {'standard': spec['roles'],
              'compact': dict(panel=[8, 700], heading=[7, 700], row=[7, 400], cell=[7, 400], key=[7, 700], result=[7, 700]),
              'large': {k: [pt+1, w] for k, (pt, w) in spec['roles'].items()}}
    mapping = {}
    for line in (HERE/'style-map.txt').read_text(encoding='utf8').splitlines():
        if not line or line.startswith('#'):
            continue
        palette, font, pens, *keys = line.split()
        if palette not in palettes or font not in fonts or pens not in lines or not keys:
            raise ValueError(f'Invalid recipe: {line}')
        for case in keys:
            if case in mapping:
                raise ValueError(f'Duplicate recipe for {case}')
            mapping[case] = dict(palette=palette, font=font, lines=pens)
    if set(mapping) != set(rows):
        raise ValueError(f'Reconcile new or expired readings: {set(mapping)^set(rows)}')
    venues, papers, presets = {}, {}, {}
    for name, focus in FOCUS.items():
        slug = re.sub('[^a-z]+', '-', name.lower())
        cases = [r for r in rows.values() if r['paper']['venue'] == name]
        if not cases:
            raise ValueError(f'No evidence for {name}')
        font_papers = defaultdict(set)
        for r in cases:
            p, f, m, uid = r['paper'], r['figure'], r['metrics'], r['id']
            papers[p['id']] = {k: p[k] for k in ('name', 'year', 'edition', 'publication')}
            names = list(dict.fromkeys(t['family'] for t in m['type_samples'] if t['family']))
            for family in names:
                font_papers[family].add(p['id'])
            opts = dict(mapping[uid], scale='compact' if name == 'Nature' else 'standard')
            presets[uid] = dict(venue=slug, paper=p['id'], figure=f['number'], category=f['type'], title=f['label'],
                                rule=r['rule'], featured=f['featured'], apply=r['reuse'], observedFonts=names,
                                observation=(r['detail'] or {}).get('style', ''), options=opts)
        venues[slug] = dict(name=name, aliases=ALIASES.get(name, []), focus=focus,
                            papers=len({r['paper']['id'] for r in cases}), figures=len(cases),
                            featured=sum(r['figure']['featured'] for r in cases),
                            fontPapers=dict(sorted(((k, len(v)) for k, v in font_papers.items()),
                                                   key=lambda kv: (-kv[1], kv[0]))))
    if set(presets) != set(rows):
        raise ValueError('A venue needs a reading guide')
    rules = {x['id']: {k: x[k] for k in ('title', 'draw', 'check', 'switch')} for x in study['rules']}
    return dict(schema='paper-figure.style-books.v1', venues=venues, papers=papers, presets=presets,
                rules=rules, palettes=palettes, fonts=fonts, lines=lines, scales=scales,
                comparison=dict(widthMM=spec['widthMM'], inks=spec['inks'],
                                palettes={k: x['source'] for k, x in spec['palettes'].items()},
                                fonts={k: x['source'] for k, x in spec['faces'].items()}))


def render(data):
    template = (HERE/'style-books.html').read_text(encoding='utf8')
    engine = (SKILL/'scripts/style-core.mjs').read_text(encoding='utf8')
    payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    if template.count('<!--CATALOG-->') != 1 or template.count('/*ENGINE*/') != 1 or '</script' in engine.lower():
        raise ValueError('Check the offline template slots')
    return template.replace('/*ENGINE*/', engine).replace('<!--CATALOG-->', payload)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    catalog = build(read(STUDY))
    files = {'style-books.json': json.dumps(catalog, ensure_ascii=False, indent=2)+'\n',
             'style-books.html': render(catalog)}
    for name, content in files.items():
        dest = ASSETS/name
        if args.check:
            if dest.read_bytes() != content.encode():
                raise SystemExit(f'Rebuild {dest.name}')
        else:
            dest.write_bytes(content.encode())
    print({k: len(v) for k, v in catalog.items() if isinstance(v, dict)})


if __name__ == '__main__':
    main()
