"""Measurements from the displayed PDF crop, without guessing roles or font families."""
from __future__ import annotations

from collections import Counter, defaultdict
from ctypes import c_int, c_uint, c_void_p, cast, create_string_buffer
import math
import re

import numpy as np
import pypdfium2.raw as raw

FILL = {raw.FPDF_TEXTRENDERMODE_FILL, raw.FPDF_TEXTRENDERMODE_FILL_STROKE,
        raw.FPDF_TEXTRENDERMODE_FILL_CLIP, raw.FPDF_TEXTRENDERMODE_FILL_STROKE_CLIP}
HIDDEN = {raw.FPDF_TEXTRENDERMODE_INVISIBLE, raw.FPDF_TEXTRENDERMODE_CLIP}


# Group only observed face names with unambiguous family names for discovery.
# Keep the literal PDF identifier alongside every group.
FAMILIES = (
    (r"HelveticaNeue(?:LTStd|-|$)", "Helvetica Neue"),
    (r"Helvetica(?:[0-9]|-|$)", "Helvetica"),
    (r"TimesNewRomanPS", "Times New Roman"),
    (r"Arial(?:MT|-)", "Arial"),
    (r"GraphikNaturel-", "Graphik Naturel"),
    (r"NimbusRomNo9L-", "Nimbus Roman No9 L"),
    (r"OpenSans-", "Open Sans"),
    (r"OpenSansCondensed-", "Open Sans Condensed"),
    (r"RobotoMono-", "Roboto Mono"),
    (r"Roboto-", "Roboto"),
    (r"MyriadPro-", "Myriad Pro"),
    (r"DejaVuSans(?:-|$)", "DejaVu Sans"),
    (r"CourierNewPS", "Courier New"),
    (r"Nunito-", "Nunito"),
    (r"Liberation(Sans|Serif)-?", None),
)


def family(face):
    if re.fullmatch(r"font[0-9a-f]{8,}", face, re.I):
        return None
    for regex, name in FAMILIES:
        if match := re.match(regex, face):
            return name or ("Liberation " + match.group(1))
    return face


def font_usage(rows):
    groups = defaultdict(set)
    for r in rows:
        for style in r["metrics"].get("type_samples", []):
            if style["family"] is not None:
                groups[style["family"]].add((r["paper"]["id"], r["id"]))
    return sorted([dict(name=k, papers=len({p for p, _ in group}), figures=len(group))
                   for k, group in groups.items()], key=lambda g: (-g["figures"], -g["papers"], g["name"]))


def area(x, y, w, h, width, height):
    return [round(100*a/b, 3) for a, b in ((x, width), (y, height), (w, width), (h, height))]


def flat_colors(rgb):
    """Sample constant 3 x 3 interiors, using RGB *after* page compositing.

    This is a location aid, not a palette generator. Dense scientific images can
    also have repeated pixels. The fraction counts centers, not paint coverage.
    """
    h, w, _ = rgb.shape
    if min(h, w) < 3:
        return []
    code = rgb[:, :, 0].astype(np.uint32)
    for i in (1, 2):
        code <<= 8
        code |= rgb[:, :, i]
    center = code[1:-1, 1:-1]
    keep = rgb[1:-1, 1:-1].min(axis=2) < 245
    for dy in range(3):
        for dx in range(3):
            if dx != 1 or dy != 1:
                keep &= center == code[dy:dy+h-2, dx:dx+w-2]
    y, x = np.nonzero(keep)
    values = center[keep]
    shades, counts = np.unique(values, return_counts=True)
    samples = []
    for i in np.argsort(-counts, kind="stable")[:6]:
        n = int(counts[i])
        if n < max(16, h*w*.00025):
            break
        # An actual interior, not the centroid of separate disconnected areas.
        k = np.flatnonzero(values == shades[i])[n//2]
        samples.append(dict(rgb=f"#{int(shades[i]):06X}", centers=n, pct=round(100*n/(h*w), 3),
                            xywh=area(int(x[k]), int(y[k]), 3, 3, w, h)))
    return samples


def vertical_size(size, matrix):
    """Font em in page points for upright text. Horizontal scaling can differ."""
    a, b, c, d = (getattr(matrix, k) for k in "abcd")
    if not (all(math.isfinite(v) for v in (a, b, c, d, size)) and size > 0 and a > 0 and d > 0
            and abs(b) <= .01*a and abs(c) <= .01*d):
        return None
    pt = round(size*d, 2)
    return pt if math.isfinite(pt) and pt > 0 else None


def text_paint(tx, idx):
    obj = raw.FPDFText_GetTextObject(tx, idx)
    mode = raw.FPDFTextObj_GetTextRenderMode(obj) if obj else None
    if mode in HIDDEN:
        return "hidden"
    if mode not in FILL:
        return "unsupported"
    rgba = [c_uint() for _ in range(4)]
    if not raw.FPDFText_GetFillColor(tx, idx, *rgba) or rgba[3].value < 255:
        return "unsupported"
    matrix = raw.FS_MATRIX()
    if not raw.FPDFText_GetMatrix(tx, idx, matrix):
        return "unsupported"
    size = vertical_size(raw.FPDFText_GetFontSize(tx, idx), matrix)
    if size is None:
        return "transformed"
    buf, flags = create_string_buffer(512), c_int()
    length = raw.FPDFText_GetFontInfo(tx, idx, buf, len(buf), flags)
    if not 1 < length <= len(buf):
        return "unsupported"
    face = re.sub(r"^[A-Z]{6}\+", "", buf.value.decode("utf-8", errors="replace")).strip()
    if not face or not face.isprintable():
        return "unsupported"
    # Some math and symbol encodings expose ordinary ASCII codes for nonletters.
    if re.match(r"^(cmsy|cmex|symbol|wingdings|webdings|zapfdingbats)", face, re.I):
        return "symbol"
    return face, size, "#" + "".join(f"{v.value:02X}" for v in rgba[:3])


def changed_pixels(page, objects, before, render_args):
    """Hide the candidate text in memory only. A later image can cover normal-mode text."""
    active = []
    try:
        for obj in objects.values():
            flag = c_int()
            if not raw.FPDFPageObj_GetIsActive(obj, flag):
                raise ValueError("Cannot check text paint state")
            if flag.value:
                if not raw.FPDFPageObj_SetIsActive(obj, 0):
                    raise ValueError("Cannot isolate text paint")
                active.append(obj)
        muted = page.render(**render_args)
        try:
            other = muted.to_numpy()[:, :, :3]
            # At least five code values in one channel, inside a glyph's bounds.
            return np.any(np.abs(before.astype(np.int16)-other) >= 5, axis=2)
        finally:
            muted.close()
    finally:
        if not all([raw.FPDFPageObj_SetIsActive(obj, 1) for obj in active]):
            raise ValueError("Could not restore text paint state")


def painted_chars(page, tx, box, excluded, before, render_args):
    x0, top, x1, bottom = box
    height, width = page.get_height(), page.get_width()
    chars, objects = [], {}
    for i in range(tx.count_chars()):
        u = raw.FPDFText_GetUnicode(tx, i)
        if not (48 <= u <= 57 or 65 <= u <= 90 or 97 <= u <= 122):
            continue
        l, b, r, t = tx.get_charbox(i)
        if not (x0 <= l < r <= x1 and top <= height-t < height-b <= bottom):
            continue
        key = text_paint(tx, i)
        if isinstance(key, str):
            excluded[key] += 1
            continue
        obj = raw.FPDFText_GetTextObject(tx, i)
        objects[cast(obj, c_void_p).value] = obj
        chars.append((i, key, u, l, b, r, t))
    if not objects:
        return
    changed = changed_pixels(page, objects, before, render_args)
    # Respect the renderer's ceiling for full-page pixel dimensions and crop offsets.
    scale = render_args["scale"]
    sx, sy = math.ceil(width*scale)/width, math.ceil(height*scale)/height
    ox, oy = math.ceil(x0*scale), math.ceil(top*scale)
    for item in chars:
        l, b, r, t = item[3:]
        x = slice(max(0, math.floor(l*sx)-ox), max(0, math.ceil(r*sx)-ox))
        y = slice(max(0, math.floor((height-t)*sy)-oy), max(0, math.ceil((height-b)*sy)-oy))
        if changed[y, x].any():
            yield item
        else:
            excluded["no_change"] += 1


def type_samples(page, box, before, render_args):
    """Record type by face, vertical size and ink. Retain locations but no source text."""
    x0, top, x1, bottom = box
    height = page.get_height()
    n, excluded, runs, glyphs, pts = Counter(), Counter(), defaultdict(list), [], []
    if page.get_rotation() == 0:
        tx = page.get_textpage()
        try:
            for i, key, u, l, b, r, t in painted_chars(page, tx, box, excluded, before, render_args):
                pt = key[1]
                n[key] += 1
                pts.append(pt)
                if u <= 90:
                    glyphs.append(t-b)
                # Retain one bounding box on a contiguous baseline as a pointer.
                group = runs[key]
                if (group and i == group[-1][0]+1 and abs(group[-1][2]-b) <= pt*.25
                        and -pt*.25 <= l-group[-1][3] <= pt*.4):
                    _, old_l, old_b, old_r, old_t = group.pop()
                    l, b, r, t = min(l, old_l), min(b, old_b), max(r, old_r), max(t, old_t)
                group.append((i, l, b, r, t))
        finally:
            tx.close()
    styles = []
    for key, count in n.most_common():
        _, l, b, r, t = max(runs[key], key=lambda a: a[3]-a[1])
        styles.append(dict(face=key[0], family=family(key[0]),
                           pt=key[1], rgb=key[2], count=count,
                           xywh=area(l-x0, height-t-top, r-l, t-b, x1-x0, bottom-top)))

    def median(values):
        return round(float(np.median(values)), 2) if len(values) >= 12 else None
    return dict(type_samples=styles, type_count=len(pts), type_pt=median(pts), type_excluded=dict(excluded),
                glyph_count=len(glyphs), glyph_height_pt=median(glyphs))
