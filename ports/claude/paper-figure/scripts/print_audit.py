"""Rendered PDF measurements for the saved PowerPoint. All findings are review flags."""
from collections import Counter
import re
import unicodedata


def inventory(s):
    return Counter(c for c in unicodedata.normalize('NFKC', s) if not c.isspace())


def size_floor(typography):
    # PDF extraction loses the script flag. For mixed pages use only the weakest
    # valid floor, and leave run-by-run decisions to the focused region audit.
    body = typography['minBodyPt']
    return min(body, typography['minScriptPt']) if typography['scriptRuns'] else body


def measure(pdf, report, width_mm):
    try:
        import pdfplumber
    except ImportError:
        return {'available': False, 'warnings': ['Install pdfplumber for measured PowerPoint text.']}
    pages, warnings = [], []
    with pdfplumber.open(pdf) as doc:
        for page, slide in zip(doc.pages, report['slides']):
            idx = slide['slide']
            scale = width_mm*72/(25.4*page.width)
            chars = sorted((c for c in page.chars if c['text'].strip()), key=lambda c: c['x0'])
            sizes = [round(c['size']*scale, 2) for c in chars]
            minimum = size_floor(slide['typography'])
            if sizes and min(sizes) < minimum - .05:  # tolerate PDF rounding
                warnings.append(f'Page {idx} has a measured glyph of {min(sizes):g}pt below the {minimum:g}pt floor. Check scripts and placement.')
            observed = ''.join(c['text'] for c in chars)
            expected = ''.join(r['text'] for r in slide['objects'] if r['kind'] == 'sp')
            missing = inventory(expected)-inventory(observed)
            if missing:
                warnings.append(f'Page {idx} has missing or substituted characters in PDF text extraction.')
            collisions, clipped = [], []
            for i, c in enumerate(chars):
                if (min(c['x0'], c['top']) < -.5 or c['x1'] > page.width+.5 or c['bottom'] > page.height+.5):
                    clipped.append(c['text'])
                if not c['upright']:
                    continue
                for j in range(i+1, len(chars)):
                    other = chars[j]
                    if other['x0'] >= c['x1']:
                        break
                    w = min(c['x1'], other['x1'])-other['x0']
                    h = min(c['bottom'], other['bottom'])-max(c['top'], other['top'])
                    if (w > .55*max(c['width'], other['width']) and
                            h > .65*max(c['height'], other['height']) and other['upright']):
                        collisions.append({'glyphs': [c['text'], other['text']],
                                           'xyPt': [round(c['x0'], 2), round(c['top'], 2)]})
            if clipped:
                warnings.append(f'Page {idx} has glyph boxes beyond the PDF page.')
            if collisions:
                warnings.append(f'Page {idx} has strongly overlapping glyph boxes. Inspect the flagged regions.')
            pages.append({'page': idx, 'printedPtRange': [min(sizes), max(sizes)] if sizes else None,
                          'printedSizesPt': dict(sorted(Counter(sizes).items())), 'minimumReviewPt': minimum,
                          'fonts': sorted({re.sub(r"^[A-Z]{6}\+", "", c['fontname']) for c in chars}),
                          'missingCharacters': dict(missing), 'outsidePage': clipped,
                          'overlappingGlyphs': collisions})
    return {'available': True, 'pages': pages, 'warnings': warnings,
            'scope': 'PDF character inventory and box estimates. Verify sequences, scripts and layout visually.'}
