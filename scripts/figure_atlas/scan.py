"""Find *candidate* figure regions in local research PDFs. No automatic acceptance."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

import numpy as np
import pypdfium2 as pdfium


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def anchor_rows(page):
    """Caption anchors are hints. In-text citations can have matching punctuation."""
    txt = page.get_textpage()
    try:
        count = txt.count_chars()
        width, height = page.get_size()
        for term in ("Figure", "Fig."):
            search = txt.search(term, match_case=True)
            while (hit := search.get_next()):
                i, _ = hit
                head = txt.get_text_range(i, min(110, count - i))
                match = re.match(r"(?:Figure|Fig\.)\s*([1-9]\d?)(?:\s*([.:|∣])|\s+(?=[A-Z]))", head)
                if not match:
                    continue
                x, _, _, top = txt.get_charbox(i)
                x, y = round(x), round(height - top)
                if y < 60 or x > width * .75:
                    continue
                prefix = txt.get_text_range(max(0, i - 20), min(i, 20)) if i else ""
                plain = match[2] is None
                if plain and (not .22 * width < x < .3 * width or term != "Fig."):
                    continue
                # Nature articles often have both Fig. 2 | ... and many in-text Fig. 2.
                if term == "Fig." and match[2] == "." and "\u00a0" in match[0]:
                    continue
                if prefix and not plain and not prefix.rstrip(" \t").endswith(("\n", "\r")):
                    if not (x < width * .13 or .48 * width < x < width * .55):
                        continue
                yield {
                    "figure": int(match[1]), "anchor": [x, y],
                    "hint": " ".join(head.split())[:78],
                    "journal": plain or match[2] in "|∣",
                }
    finally:
        txt.close()


def white_runs(ink, minimum):
    """Half-open white gaps in a row projection."""
    edges = np.flatnonzero(np.diff(np.r_[True, ink, True].astype("int8")))
    return [(int(a), int(b)) for a, b in edges.reshape(-1, 2) if b - a >= minimum]


def propose(gray, anchor, journal):
    """Estimate a top-left point rectangle. Assumes a caption below the figure."""
    h, w = gray.shape
    x, y = anchor
    mid = round(w / 2)
    margin = round(.058 * w)
    top = 38 if journal else 42
    if journal:
        # Remove running rules from journal layouts before estimating the artwork.
        rules = np.flatnonzero((gray[:47] < 235).mean(axis=1) > .6)
        if rules.size:
            top = max(top, int(rules[-1]) + 2)
    band = gray[max(top, y - 130):min(h, y + 9), mid - 4:mid + 4]
    across = np.count_nonzero((band < 215).any(axis=1)) > 3
    if x >= .49 * w:
        left, right = mid + 2, w - margin
    elif x < .16 * w and not across and not journal:
        left, right = margin, mid - 2
    else:
        left, right = margin, w - margin
    # End above the label even if the caption starts with a superscript.
    bottom = y - 3
    if journal and .22 * w < x < .30 * w:
        left = x - 6
    rows = (gray[:bottom, left:right] < 228).sum(axis=1) > 0
    gaps = white_runs(rows, 7)
    gaps = [(a, b) for a, b in gaps if b <= bottom - 26 and a >= top - 17]
    if gaps and not (journal and y < .76 * h):
        # Prefer the gap after a block of body lines or before the first row.
        for a, b in reversed(gaps):
            prev = rows[max(0, a - 45):a]
            starts = int(np.count_nonzero(np.diff(prev.astype("int8")) == 1))
            if a < 104 or (starts >= 2 and prev.mean() < .85) or b - a >= 16:
                top = max(top, a + 1, b - 4)
                break
    return [left, min(top, bottom - 15), right, bottom]


def scan_pdf(path, page_limit=14, max_number=12):
    """Observe only, never mutate the original PDF. Pages use 1-based indices."""
    path = Path(path)
    with path.open("rb") as pdf_input:
        if b"%PDF-" not in pdf_input.read(1024):
            raise ValueError(f"{path} is not a PDF")
    with pdfium.PdfDocument(path) as doc:
        metadata = doc.get_metadata_dict()
        out = {
            "sha256": digest(path), "bytes": path.stat().st_size,
            "pages": len(doc), "title": metadata.get("Title", "").strip(),
            "author": metadata.get("Author", "").strip(), "candidates": [],
        }
        for i in range(min(page_limit, len(doc))):
            page = doc[i]
            try:
                w, h = page.get_size()
                if not (0 < w <= 2000 and 0 < h <= 3000):
                    raise ValueError(f"Unusual page size in {path.name}, page {i + 1}")
                if i == 0:
                    first = page.get_textpage()
                    out["first_line"] = " ".join(first.get_text_bounded().split())[:152]
                    first.close()
                labels = [a for a in anchor_rows(page) if a["figure"] <= max_number]
                if not labels:
                    continue
                bitmap = page.render(scale=1, grayscale=True, draw_annots=False)
                gray = bitmap.to_numpy().reshape(bitmap.height, bitmap.width)
                for row in labels:
                    row["page"] = i + 1
                    row["page_size"] = [round(w, 2), round(h, 2)]
                    row["box"] = propose(gray, row["anchor"], row.pop("journal"))
                    out["candidates"].append(row)
                bitmap.close()
            finally:
                page.close()
    return out


def scan_one(task):
    key, path, limit, cap = task
    try:
        return key, scan_pdf(path, limit, cap)
    except Exception as exc:
        return key, {"error": str(exc)}
