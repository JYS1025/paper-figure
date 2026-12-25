#!/usr/bin/env python3
"""Bind hand-read design decisions to exact local PDF regions and build a reviewable study."""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import math
import os
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote

import numpy as np
import pypdfium2 as pdfium
from PIL import Image

if __package__:
    from . import appearance, atlas, vector_style
else:
    import appearance
    import atlas
    import vector_style

check = atlas.check
HERE, OUT, WORK, CACHE = atlas.HERE, atlas.OUT, atlas.WORK, atlas.CACHE
SCOPE = {"curated": "1차 선별본", "priority": "추천 목록", "review": "개인 채택", "accepted": "개인 채택"}
SCHEMA = "figure-atlas.study.v1"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def fingerprint(p, f):
    """An observation expires if its source file, ID, PDF page or crop changes."""
    data = [p["sha256"], f["id"], f["page"], f["box"]]
    return hashlib.sha256(json.dumps(data, separators=(",", ":")).encode()).hexdigest()


def selection(catalog, mode, data=None):
    atlas.validate(catalog)
    entries = {f["id"]: (p, f) for p in catalog["papers"] for f in p["figures"]}
    check(mode in SCOPE, f"Unknown scope: {mode}")
    if mode == "accepted":
        check(data["schema"] == "figure-atlas.selected.v1", "Expected an atlas selected file")
        records = {}
        for row in data["figures"]:
            p, f = row["paper"], row["figure"]
            uid = f["id"]
            check(uid not in records and uid in entries and entries[uid][0]["id"] == p["id"],
                  f"Duplicate or unknown accepted entry: {uid}")
            records[uid] = {"decision": "keep", "note": "", "box": f["box"], "page": f["page"],
                            "source_sha256": p["sha256"]}
        data = {"schema": "figure-atlas.review.v1", "reviews": records}
    if mode in ("accepted", "review"):
        # Deliberately exclude all notes and unselected items from the analysis and its exports.
        ids = [row["figure"]["id"] for row in atlas.selected(catalog, data)["figures"]]
    else:
        ids = catalog["priority"] if mode == "priority" else list(entries)
    check(ids, "Empty selection. No fallback to recommendations or the full gallery.")
    return {uid: entries[uid] for uid in ids}


def ensure_text(record, keys):
    for key in keys.split():
        check(isinstance(record.get(key), str) and record[key].strip(), f"Missing {key} in {record.get('id')}")


def apply_study(study, entries, *, worksheet=False):
    """Validate only the readings used. Never infer a rule from a paper title or figure family."""
    check(study["schema"] == SCHEMA, "Unknown study schema")
    rules, readings = {}, {}
    for item in study["rules"]:
        key = item["id"]
        check(atlas.ID.fullmatch(key) and key not in rules, f"Bad or repeated rule: {key}")
        ensure_text(item, "group title question fixed variable draw check switch")
        if "exercise" in item:
            ensure_text(item["exercise"], "question answer")
        rules[key] = item
    for key, rule in rules.items():
        if rule.get("related"):
            check(rule["related"] in rules and rule["related"] != key, f"Invalid alternative: {key}")
    for r in study["readings"]:
        uid = r["id"]
        if uid not in entries:
            continue
        check(uid not in readings, f"Duplicate reading: {uid}")
        lock = fingerprint(*entries[uid])
        check(r.get("lock") == lock, f"Re-read the changed crop before reusing it: {uid}")
        if not worksheet:
            ensure_text(r, "seen reuse")
            check(r.get("rule") in rules, f"Missing design rule for {uid}")
            for probe in r.get("probes", []):
                check(probe.get("kind") in ("stroke", "fill"), f"Unknown paint: {uid}")
            if "detail" in r:
                ensure_text(r["detail"], "layout contrast stress")
                if "style" in r["detail"]:
                    ensure_text(r["detail"], "style")
            for box in [*r.get("regions", []), *r.get("probes", [])]:
                ensure_text(box, "label")
                x, y, w, h = box["xywh"]
                check(all(type(n) in (float, int) and math.isfinite(n) for n in (x, y, w, h))
                      and 0 <= x < x+w <= 100 and 0 <= y < y+h <= 100, f"Bad annotation: {uid}")
        readings[uid] = r
    missing = sorted(set(entries) - readings.keys())
    if worksheet:
        for uid in missing:
            readings[uid] = dict(id=uid, lock=fingerprint(*entries[uid]), rule="", seen="", reuse="")
        return {"schema": SCHEMA, "rules": list(rules.values()), "readings": list(readings.values())}
    check(not missing, f"Unreviewed figures, use --worksheet first: {missing}")
    return list(rules.values()), list(readings.values())


def measure(page, box):
    """Use the original PDF region, before lossy preview encoding. Keep text and rendered colors separate."""
    w, h = page.get_size()
    l, t, r, b = box
    check(0 <= l < r <= w <= 3000 and 0 <= t < b <= h <= 3000, "Crop outside PDF page")
    args = dict(scale=2, crop=(l, h-b, w-r, t), draw_annots=False, rev_byteorder=True)
    bitmap = page.render(**args)
    try:
        rgb = bitmap.to_numpy()[:, :, :3]   # explicitly rendered as RGB
        low, high = rgb.min(axis=2), rgb.max(axis=2)
        colors = appearance.flat_colors(rgb)
        typography = appearance.type_samples(page, box, rgb, args)
        background = round(100*float((low >= 245).mean()), 1)
        chroma = round(100*float(((high-low) >= 32).mean()), 1)
    finally:
        bitmap.close()
    return {"width_mm": round((r-l)*25.4/72, 2), "height_mm": round((b-t)*25.4/72, 2),
            "aspect": round((r-l)/(b-t), 3), "near_white_pct": background, "chroma_pct": chroma,
            "flat_colors": colors, **typography}


def measure_papers(entries, cache, probes=None, *, previews=True):
    groups, metrics, images = defaultdict(list), {}, {}
    for p, f in entries.values():
        groups[p["id"]].append((p, f))
    for pairs in groups.values():
        p = pairs[0][0]
        path = cache / p["file"]
        atlas.check_pdf(path, p)
        with pdfium.PdfDocument(path) as doc:
            for _, f in pairs:
                page = doc[f["page"]-1]
                try:
                    metrics[f["id"]] = measure(page, f["box"])
                    metrics[f["id"]]["marks"] = vector_style.sample(
                        page, f["box"], (probes or {}).get(f["id"], []))
                    if previews:
                        images[f["id"]] = atlas.render_region(page, f["box"], target=1100)["image"]
                finally:
                    page.close()
    return metrics, images


def describe(rows):
    papers = {r["paper"]["id"] for r in rows}
    summary = dict(figures=len(rows), papers=len(papers), featured=sum(r["figure"]["featured"] for r in rows),
                   annotated=sum(bool(r.get("regions")) for r in rows),
                   regions=sum(len(r.get("regions", [])) for r in rows),
                   studied=sum(bool(r.get("detail")) for r in rows),
                   vectors=sum(bool(r["metrics"].get("marks")) for r in rows),
                   marks=sum(len(r["metrics"].get("marks", [])) for r in rows))
    summary["with_type"] = sum(bool(r["metrics"].get("type_samples")) for r in rows)
    summary["named_type"] = sum(any(x["family"] is not None for x in r["metrics"].get("type_samples", []))
                                for r in rows)
    summary["with_flat"] = sum(bool(r["metrics"].get("flat_colors")) for r in rows)
    for key in ("type_pt", "aspect", "width_mm", "near_white_pct", "chroma_pct", "glyph_height_pt"):
        vals = [r["metrics"][key] for r in rows if r["metrics"].get(key) is not None]
        if vals:
            q1, med, q3 = np.percentile(vals, [25, 50, 75])
            summary[key] = {"n": len(vals), "q1": round(float(q1), 2), "median": round(float(med), 2),
                            "q3": round(float(q3), 2)}
    return summary


def assemble(mode, entries, study, metrics):
    rules, readings = apply_study(study, entries)
    rows, active = [], []
    for reading in readings:
        uid = reading["id"]
        p, f = entries[uid]
        # Whitelist source fields. Future imports may include local notes or embedded images.
        paper = {k: p[k] for k in ("id", "name", "title", "authors", "year", "venue", "publication", "source",
                                    "sha256", "edition", "file", "article_license", "field", "kind")}
        figure = {k: f[k] for k in ("number", "page", "box", "label", "type", "featured")}
        rows.append({"id": uid, "lock": reading["lock"], "rule": reading["rule"], "seen": reading["seen"],
                     "reuse": reading["reuse"], "regions": reading.get("regions", []), "paper": paper,
                     "figure": figure, "detail": reading.get("detail"), "metrics": metrics[uid]})
    for rule in rules:
        matches = [r for r in rows if r["rule"] == rule["id"]]
        if matches:
            active.append({**rule, "summary": describe(matches)})
    groups = {family: describe(group) for family in atlas.FAMILIES
              if (group := [r for r in rows if r["figure"]["type"] == family])}
    return {"schema": "figure-atlas.design.v1", "scope": mode, "scope_label": SCOPE[mode],
            "summary": describe(rows), "families": groups, "fonts": appearance.font_usage(rows),
            "rules": active, "readings": rows}


def write_report(data):
    """Make a small UTF-8 file for reading one decision at a time outside the viewer."""
    s = data["summary"]
    lines = ["# 논문 그림 설계 노트", "",
             f"{data['scope_label']} · 논문 {s['papers']}편 · 그림 {s['figures']}개 · 규칙 {len(data['rules'])}개", "",
             "아래 그림은 선택한 범위에 속하며, 규칙은 원래의 선별본에서 "
             "해석한 가설이다. 같은 논문의 여러 그림이 한 원칙을 보여 줄 수 있다. 빈도는 효능이나 사용자 선호의 증거가 아니다.",
             "", "[그림과 함께 검토](index.html) · [판본·좌표·측정값과 그림별 관찰](evidence.json)", ""]
    lines += ["## 색감과 서체", "",
              f"연속된 단색 영역을 찾은 그림은 {s['with_flat']}개다. 화면에 기여한 수평 영문·숫자 표본은 "
              f"{s['with_type']}개 그림에서 확인했다. 이 중 {s['named_type']}개에서 서체 이름을 읽었다.", ""]
    if typical := s.get("type_pt"):
        lines += [f"표본이 12자 이상인 그림 {typical['n']}개의 조판 크기 중앙값은 {typical['median']} pt다. "
                  f"그림별 중앙값의 가운데 50%는 {typical['q1']}–{typical['q3']} pt다. "
                  "원문에서 측정한 값이며 새 그림에서는 최종 인쇄 폭에 맞춰 정한다.", ""]
    if data.get("fonts"):
        lines += ["| PDF 서체 계열 또는 이름 | 논문 | 그림 |", "|---|---:|---:|"]
        for face in data["fonts"][:10]:
            name = face["name"].replace("|", " ").replace("`", "")
            lines.append(f"| `{name}` | {face['papers']} | {face['figures']} |")
        lines += ["", "한 그림에 여러 서체가 쓰일 수 있다. 같은 계열을 같은 그림에서 한 번만 집계했다.", ""]
    lines += ["## 원문에서 확인한 시각 요소", "",
              f"정밀 검토 {s['studied']}개 · 위치 표시 {s['regions']}곳 · "
              f"벡터 표본 {s['vectors']}개 그림에서 {s['marks']}곳", "",
              "벡터 수치는 선택한 PDF 경로의 원래 채움색과 선, 변환 후 굵기다. "
              "겹침과 투명도에 따라 보이는 색이 달라질 수 있다. 새 그림에는 역할을 옮기고 크기는 인쇄 폭에서 다시 정한다.", ""]
    for i in data["readings"]:
        parts = []
        for m in i["metrics"].get("marks", []):
            pt = f" {m['pt']} pt" if m.get("pt") else ""
            parts.append(f"{m['label']} `{m['rgb']}`{pt}")
        if parts:
            lines.append(f"- [{i['paper']['name']} Fig. {i['figure']['number']}](index.html#{i['id']})　" + " · ".join(parts))
    lines.append("")
    for r in data["rules"]:
        part = [i for i in data["readings"] if i["rule"] == r["id"]]
        lines += [f"## {r['title']}", "", r["question"], "", f"- {r['fixed']}", f"- {r['variable']}",
                  f"- {r['draw']}", f"- {r['check']}", f"- {r['switch']}", ""]
        if r.get("exercise"):
            lines += ["**합성 예제에서 확인하기**　" + r["exercise"]["question"],
                      r["exercise"]["answer"], ""]
        lines += [f"### 논문 {r['summary']['papers']}편에서 확인한 그림 {len(part)}개", ""]
        for i in part:
            p, f = i["paper"], i["figure"]
            lines += [f"- [{p['name']} Fig. {f['number']}](index.html#{i['id']}) · "
                      f"[원문 {f['page']}쪽]({p['source']}#page={f['page']})  ", f"  {i['seen']}  ",
                      f"  {i['reuse']}"]
            if i.get("detail"):
                d = i["detail"]
                lines += [f"  - **구도**　{d['layout']}", f"  - **명암과 표식**　{d['contrast']}",
                          *([f"  - **색감과 서체**　{d['style']}"] if d.get("style") else []),
                          f"  - **재현 점검**　{d['stress']}"]
        lines.append("")
    return ("\n".join(lines) + "\n").encode("utf-8")


def gallery_links(gallery, entries):
    index = gallery / "catalog.json"
    if not index.is_file() or not (gallery / "index.html").is_file():
        return False
    manifest = load(index)
    current = {f["id"]: fingerprint(p, f) for p in manifest["papers"] for f in p["figures"]}
    return all(current.get(k) == fingerprint(*pair) for k, pair in entries.items())


def local_link(target, base):
    return quote(os.path.relpath(target, base).replace(os.sep, "/"), safe="/")


def example_links(out, folder):
    """Attach only original, locally available examples to the study."""
    if not (folder / "checks.json").is_file():
        return {}
    proofs = {item["file"]: item for item in load(folder / "checks.json")}
    examples = {}
    for stem, source, formats in (("neighborhoods", "neighborhoods.mjs", ("svg", "pptx")),
                                  ("tracking-ablation", "tracking/draw_tracking.py", ("svg",))):
        preview = folder / (stem + ".png")
        code = atlas.ROOT / "skills/paper-figure/examples" / source
        if not (preview.is_file() and code.is_file()):
            continue
        links = {"code": local_link(code, out)}
        for fmt in formats:
            file = folder / (stem + "." + fmt)
            if file.name not in proofs or not file.is_file():
                break
            proof = proofs[file.name]
            check(proof["checksPassed"] and not proof["warnings"] and atlas.digest(file) == proof["sha256"],
                  f"Rebuild the changed example before citing it: {file.name}")
            links[fmt] = local_link(file, out)
        else:
            examples[stem] = {**links, "image": "data:image/png;base64," + base64.b64encode(
                preview.read_bytes()).decode("ascii")}
    return examples


def drawings(rules, out):
    skill = atlas.ROOT / "skills/paper-figure"
    program = skill / "examples/patterns.py"
    cards = {}
    for rule in rules:
        if not rule.get("exercise"):
            continue
        path = skill / "assets/design-patterns" / (rule["id"] + ".svg")
        check(path.is_file() and program.is_file(), f"Missing worked example: {rule['id']}")
        cards[rule["id"]] = {
            "svg": local_link(path, out), "code": local_link(program, out),
            "image": "data:image/svg+xml;base64," + base64.b64encode(path.read_bytes()).decode("ascii")}
    return cards


def line_profiles(data, out):
    """Show this experiment only when all three underlying measurements are in scope."""
    skill = atlas.ROOT / "skills/paper-figure"
    spec = skill / "examples/line-styles.json"
    profiles = load(spec)
    marks = {r["id"]: r["metrics"]["marks"] for r in data["readings"]}
    if not all(marks.get(v["source"]) for v in profiles.values()):
        return {}
    result = {}
    for name, profile in profiles.items():
        check(name in ("weight", "tone", "frame"), "Unknown line study")
        for role in profile["roles"].values():
            candidates = [m for m in marks[profile["source"]]
                          if m["kind"] == "stroke" and m["xywh"] == role["xywh"]]
            if not candidates:
                return {}
            check(all(m["alpha"] == 255 and (m["pt"], m["rgb"]) == (role["pt"], role["rgb"])
                      for m in candidates), f"Line study differs from measured strokes: {name}")
        svg = skill / "assets/line-styles" / (name + ".svg")
        result[name] = {**profile, "svg": local_link(svg, out), "spec": local_link(spec, out),
                        "code": local_link(skill / "examples/line_styles.py", out),
                        "image": "data:image/svg+xml;base64," + base64.b64encode(svg.read_bytes()).decode("ascii")}
    return result


def appearance_lab(data, out):
    """Only link a proof whose sources, actual paints and text samples are present."""
    skill = atlas.ROOT / "skills/paper-figure"
    spec = load(skill / "examples/type-color.json")
    rows = {r["id"]: r for r in data["readings"]}
    if not set(spec["observations"]).issubset(rows):
        return None
    for uid, ref in spec["observations"].items():
        row = rows[uid]
        if ref["cropLock"] != row["lock"]:
            return None
        for group, field in (("colors", "marks"), ("type", "type_samples")):
            for sample in ref[group]:
                match = [item for item in row["metrics"].get(field, [])
                         if item["xywh"] == sample["xywh"]]
                if not match:
                    if data["scope"] in ("review", "accepted"):
                        return None
                    raise ValueError(f"Missing type or color reference in {uid}")
                check(any(all(item.get(k) == v for k, v in sample.items() if k != "role") and
                          (group == "type" or (item["kind"] == "fill" and item["alpha"] == 255))
                          for item in match), f"Check the type or color reference in {uid}")
    lab = skill / "assets/type-color/index.html"
    check(lab.is_file(), "Rebuild the type and color proofs before linking them")
    return local_link(lab, out)


def report_page(data, images, out, cache, gallery):
    ids = [r["id"] for r in data["readings"]]
    check(set(images) == set(ids), "Unexpected preview keys")
    examples = example_links(out, OUT.parent / "design-examples") if data["scope"] == "curated" else {}
    books = atlas.ROOT / "skills/paper-figure/assets/style-books.html"
    payload = {**data, "images": {k: images[k] for k in ids}, "examples": examples,
               "drawings": drawings(data["rules"], out), "lineStyles": line_profiles(data, out),
               "styleLab": appearance_lab(data, out),
               "books": local_link(books, out) if books.is_file() and data["scope"] == "curated" else None,
               "gallery": local_link(gallery / "index.html", out) if gallery else None}
    return atlas.html_bytes("design.html", payload, pdf_root=os.path.relpath(cache, out).replace(os.sep, "/") + "/")


def publish(data, images, out, cache, gallery, budget):
    raw = report_page(data, images, out, cache, gallery)
    files = {"evidence.json": atlas.json_bytes(data), "design.md": write_report(data), "index.html": raw}
    budget.check(sum(map(len, files.values())))
    for name, blob in files.items():
        budget.write(out / name, blob)
    verify(out, data, raw)
    return out / "index.html"


def verify(out, expected, expected_html):
    actual = load(out / "evidence.json")
    check((out / "index.html").read_bytes() == expected_html,
          "Saved HTML differs from the template, source previews or local links")
    page = atlas.embedded(out / "index.html")
    images = page.pop("images")
    page.pop("gallery")
    page.pop("examples")
    page.pop("drawings")
    page.pop("lineStyles")
    page.pop("styleLab")
    page.pop("books")
    check(page == actual == expected, "Saved JSON and HTML differ from this study")
    check((out / "design.md").read_bytes() == write_report(expected), "Design notes differ")
    check(set(images) == {r["id"] for r in actual["readings"]}, "Unexpected embedded image keys")
    for key, value in images.items():
        kind, b64 = value.split(",", 1)
        check(kind == "data:image/webp;base64", f"Unexpected preview format: {key}")
        with Image.open(io.BytesIO(base64.b64decode(b64, validate=True))) as image:
            image.load()
            check(image.format == "WEBP" and min(image.size) >= 40, f"Invalid preview: {key}")


def destination(out):
    root = OUT.resolve()
    here = out.resolve()
    check(atlas.ROOT in root.parents and root in here.parents and here != CACHE.resolve()
          and CACHE.resolve() not in here.parents, "Use a new study folder within output/figure-atlas, outside pdf/")
    if here.exists():
        check(here.is_dir() and (here / "evidence.json").is_file()
              and load(here / "evidence.json").get("schema") == "figure-atlas.design.v1",
              "Use a fresh output path or an existing design report")
    return here


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--scope", choices=("curated", "priority"), help="Explicit editorial sample, separate from personal choices")
    scope.add_argument("--review", type=Path, help="Gallery review export, keep only")
    scope.add_argument("--accepted", type=Path, help="Output of atlas.py selected")
    parser.add_argument("--catalog", type=Path, default=HERE / "catalog.json")
    parser.add_argument("--study", type=Path, default=HERE / "study.json", help="Handwritten observations and rules")
    parser.add_argument("--gallery", type=Path, default=OUT)
    parser.add_argument("--cache", type=Path, default=CACHE)
    parser.add_argument("--out", type=Path, help="Study directory inside the collection")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--worksheet", type=Path, help="Prepare a new JSON worksheet instead of a report")
    action.add_argument("--verify", action="store_true", help="Recheck against source PDFs, readings and saved previews")
    parser.add_argument("--budget-mb", type=int, default=3000)
    args = parser.parse_args(argv)
    src = args.review or args.accepted
    mode = args.scope or ("review" if args.review else "accepted")
    entries = selection(load(args.catalog), mode, load(src) if src else None)
    study = load(args.study)
    cache = atlas.project_cache(args.cache)
    with atlas.writer_lock(WORK):
        budget = atlas.Budget([WORK, OUT, HERE, cache], args.budget_mb*1_000_000)
        if args.worksheet:
            file = args.worksheet.resolve()
            check(OUT.resolve() in file.parents and CACHE.resolve() not in file.parents
                  and file.suffix == ".json" and not file.exists(), "Use a new worksheet JSON path under output/figure-atlas/")
            result = apply_study(study, entries, worksheet=True)
            budget.write(file, atlas.json_bytes(result))
            print(len(entries), "readings in", file)
            return
        default = "design" if mode == "curated" else "design-" + mode
        out = destination(args.out or OUT / default)
        if out.is_dir() and not args.verify:
            check(load(out / "evidence.json")["scope"] == mode, "Different scope. Use a separate output directory.")
        _, readings = apply_study(study, entries)
        probes = {row["id"]: row["probes"] for row in readings if row.get("probes")}
        metrics, images = measure_papers(entries, cache, probes)
        data = assemble(mode, entries, study, metrics)
        gallery = args.gallery if gallery_links(args.gallery, entries) else None
        if args.verify:
            verify(out, data, report_page(data, images, out, cache, gallery))
            print("Verified", out)
        else:
            print(publish(data, images, out, cache, gallery, budget))
        s = data["summary"]
        print(f"{s['figures']} figures, {s['papers']} papers, {len(data['rules'])} patterns, "
              f"{s['regions']} landmarks. Managed storage {budget.used:,} bytes.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, pdfium.PdfiumError) as exc:
        raise SystemExit(f"Design study: {exc}") from exc
