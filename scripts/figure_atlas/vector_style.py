"""Read a small set of visually identified PDF paths. No clustering or font inference."""
from __future__ import annotations

import math
from ctypes import c_float, c_int, c_uint

import pypdfium2 as pdfium
import pypdfium2.raw as raw


def width_in_points(matrix, linewidth):
    """A sheared or anisotropically scaled path has no single printed stroke width."""
    x = math.hypot(matrix.a, matrix.b)
    y = math.hypot(matrix.c, matrix.d)
    if not (x > 0 and y > 0 and linewidth > 0 and math.isclose(x, y, rel_tol=0.02)
            and abs(matrix.a*matrix.c + matrix.b*matrix.d) < 0.02*x*y):
        return None
    return round(linewidth * x, 3)


def read_path(obj, kind, parent):
    fill, stroke = c_int(), c_int()
    if not raw.FPDFPath_GetDrawMode(obj, fill, stroke):
        return None
    if not (fill.value if kind == "fill" else stroke.value):
        return None
    get_color = raw.FPDFPageObj_GetFillColor if kind == "fill" else raw.FPDFPageObj_GetStrokeColor
    rgba = [c_uint() for _ in range(4)]
    if not get_color(obj, *rgba):
        return None
    result = {"rgb": "#" + "".join(f"{v.value:02X}" for v in rgba[:3]), "alpha": rgba[-1].value}
    if kind == "stroke":
        width = c_float()
        if raw.FPDFPageObj_GetStrokeWidth(obj, width):
            result["pt"] = width_in_points(obj.get_matrix().multiply(parent), width.value)
    return result


def sample(page, box, probes):
    """Match a path by position and bounds, then read its ink and optional stroke.

    PDFium bounds already include the path's own matrix. Nested Form XObjects
    still need their enclosing transforms. Colors are path paints, before
    compositing with overlying marks, group opacity or a raster background.
    """
    if not probes:
        return []
    if page.get_rotation() != 0:
        raise ValueError("Only upright pages support vector measurement")
    x0, y0, x1, y1 = box
    height = page.get_height()
    matches = [[] for _ in probes]
    for obj in page.get_objects(filter=[raw.FPDF_PAGEOBJ_PATH]):
        parent, form = pdfium.PdfMatrix(), obj.container
        while form is not None:
            parent = parent.multiply(form.get_matrix())
            form = form.container
        l, b, r, t = parent.on_rect(*obj.get_bounds())
        rel = ((l-x0)/(x1-x0)*100, (height-t-y0)/(y1-y0)*100, (r-l)/(x1-x0)*100, (t-b)/(y1-y0)*100)
        for i, probe in enumerate(probes):
            if all(abs(a-b) < 0.08 for a, b in zip(rel, probe["xywh"], strict=True)):
                mark = read_path(obj, probe["kind"], parent)
                if mark:
                    matches[i].append(mark)
    result = []
    for probe, marks in zip(probes, matches, strict=True):
        if not marks or any(x != marks[0] for x in marks[1:]):
            raise ValueError(f"Missing or ambiguous vector sample: {probe['label']}")
        result.append({**probe, **marks[0]})
    return result
