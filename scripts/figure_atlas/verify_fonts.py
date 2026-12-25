#!/usr/bin/env python3
"""Optional second reading of the type samples in a verified, local design report.

Uses pdfplumber (tested on 0.11.9). Checks one recorded location per type
sample. This does not check paint, semantic roles, or the visibility of text.
"""
import argparse
from collections import defaultdict
from pathlib import Path
import re

if __package__:
    from . import atlas, distill
else:
    import atlas
    import distill


def matches(sample, box, chars):
    l, t, r, b = box
    x, y, w, h = sample["xywh"]
    left, right = l+x*(r-l)/100, l+(x+w)*(r-l)/100
    center = t+(y+h/2)*(b-t)/100
    return any(c["upright"] and c["x0"] <= right+.12 and c["x1"] >= left-.12
               and c["top"] <= center <= c["bottom"]
               and re.sub(r"^[A-Z]{6}\+", "", c["fontname"] or "") == sample["face"]
               and abs(round(c["size"], 3)-sample["pt"]) < .011 for c in chars)


def verify(report, catalog, cache):
    import pdfplumber

    entries = distill.selection(catalog, "curated")
    by_page = defaultdict(list)
    for row in report["readings"]:
        paper, f = entries[row["id"]]
        atlas.check(row["lock"] == distill.fingerprint(paper, f), f"Changed crop {row['id']}")
        if samples := row["metrics"]["type_samples"]:
            by_page[(paper["file"], f["page"])].append((row["id"], f["box"], samples))
    atlas.check(by_page, "No type samples to verify")
    checked, total, failures = set(), 0, []
    for (file, number), rows in by_page.items():
        if file not in checked:
            atlas.check_pdf(cache/file, entries[rows[0][0]][0])
            checked.add(file)
        with pdfplumber.open(cache/file, pages=[number]) as doc:
            chars = doc.pages[0].chars
            for uid, box, samples in rows:
                for s in samples:
                    total += 1
                    if not matches(s, box, chars):
                        failures.append(f"{uid} {s['face']} {s['pt']} pt at {s['xywh']}")
            del chars
    print(f"Matched {total-len(failures)}/{total} samples in {len(by_page)} pages, {len(checked)} papers")
    atlas.check(not failures, "Review the following text samples\n" + "\n".join(failures))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, default=atlas.OUT/"design/evidence.json")
    parser.add_argument("--catalog", type=Path, default=atlas.HERE/"catalog.json")
    parser.add_argument("--cache", type=Path, default=atlas.CACHE)
    opt = parser.parse_args()
    verify(distill.load(opt.report), distill.load(opt.catalog), atlas.project_cache(opt.cache))
