#!/usr/bin/env python3
"""Collect, curate, render and verify a local gallery of research figures."""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import math
import os
import re
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from urllib.parse import quote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

import pypdfium2 as pdfium
from PIL import Image

if __package__:
    from .scan import digest, scan_one
else:
    from scan import digest, scan_one

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "output/figure-atlas"
WORK = ROOT / ".build/atlas-intake"
CACHE = OUT / "pdf"
SOURCE_LIMIT = 96_000_000
LIMIT = 3_000_000_000
ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
SHA = re.compile("[0-9a-f]{64}")
FAMILIES = ("모델 구조", "방법·과정", "개념 도해", "정량 그래프", "결과 비교", "복합 패널", "지도·공간")


def check(test, message):
    if not test:
        raise ValueError(message)


def project_cache(path):
    """Never use the system Downloads directory, even through a symlink."""
    path = Path(path).resolve()
    check(ROOT in path.parents, f"PDF storage must be inside the project: {path}")
    return path


def unique_roots(paths):
    roots = sorted({Path(p).resolve() for p in paths}, key=lambda p: len(p.parts))
    return [p for p in roots if not any(parent in roots for parent in p.parents)]


@contextmanager
def writer_lock(work):
    """Count storage while holding the same lock as every other atlas writer."""
    work.mkdir(parents=True, exist_ok=True)
    with (work / ".writer.lock").open("a+b") as handle:
        try:
            if os.name == "nt":
                import msvcrt
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise ValueError("Another atlas job is writing to this project") from exc
        yield  # Closing the file releases the OS lock, including after an exception.


class Budget:
    """Charge existing files, intermediates and new writes. 1 MB = 1,000,000 bytes."""

    def __init__(self, paths, max_bytes=LIMIT):
        self.limit = min(max_bytes, LIMIT)
        self.paths = unique_roots(paths)
        self.used = sum(
            f.stat().st_size
            for path in self.paths
            for f in (path.rglob("*") if path.is_dir() else [path])
            if f.is_file() and not f.is_symlink()
        )
        self.check(0)

    def check(self, n):
        if self.used + n > self.limit:
            raise ValueError(f"Storage cap {self.limit:,} bytes. Already counted {self.used:,}, "
                             f"next write {n:,}. No existing files removed.")

    def write(self, target, data):
        target = Path(target)
        check(not target.is_symlink(), f"Refusing to replace symlink {target}")
        self.check(len(data))  # The prior file remains until the replacement succeeds.
        old = target.stat().st_size if target.exists() else 0
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as temp:
            try:
                temp.write(data)
                temp.close()
                os.replace(temp.name, target)
            finally:
                Path(temp.name).unlink(missing_ok=True)
        self.used += len(data) - old


def valid_url(url):
    parsed = urlsplit(url)
    return (parsed.scheme == "https" and bool(parsed.hostname)
            and not parsed.username and not parsed.password and parsed.port in (443, None)
            and not parsed.fragment and not any(ord(c) < 32 or c.isspace() or c in '<>"\\' for c in url))


def validate(catalog, *, queue=False):
    check(catalog["version"] == 1 and catalog["papers"], "Expected a non-empty version 1 catalog")
    if not queue:
        date.fromisoformat(catalog["as_of"])
    ids, files, sources, hashes, items, priority = set(), set(), set(), set(), set(), set()
    for p in catalog["papers"]:
        key, url, name = p["id"], p["source"], p["file"]
        check(ID.fullmatch(key) and key not in ids, f"Invalid or duplicate paper ID {key!r}")
        check(name == Path(name).name and not any(ord(c) < 32 or c in ":\\" for c in name)
              and name.lower().endswith(".pdf")
              and not name.startswith(".") and name.casefold() not in files, f"Bad cache name {name}")
        check(valid_url(url) and url not in sources, f"Bad or repeated source for {key}")
        ids.add(key)
        sources.add(url)
        files.add(name.casefold())
        if not queue or "sha256" in p:
            check(SHA.fullmatch(p["sha256"]) and p["sha256"] not in hashes, f"Bad/duplicate PDF hash {key}")
            hashes.add(p["sha256"])
        if "bytes" in p:
            check(type(p["bytes"]) is int and 0 < p["bytes"] <= SOURCE_LIMIT, f"Bad PDF size {key}")
        if queue:
            continue
        check(p["kind"] in ("conference", "journal") and valid_url(p["publication"]), f"Bad citation {key}")
        check(type(p["year"]) is int and 1800 <= p["year"] <= 2200, f"Invalid year {key}")
        check(all(p[k].strip() for k in ("name", "title", "authors", "venue", "field", "edition",
                                                    "article_license")), f"Missing citation field {key}")
        check(p["bytes"] > 0 and type(p["pages"]) is int and p["pages"] > 0 and p["figures"], f"Empty paper {key}")
        for f in p["figures"]:
            uid = f["id"]
            check(type(f["number"]) is int and f["number"] >= 1
                  and uid == f"{key}-f{f['number']}" and uid not in items, f"Bad ID {uid}")
            check(type(f["page"]) is int and 1 <= f["page"] <= p["pages"], f"Invalid PDF page {uid}")
            check(type(f["featured"]) is bool, f"Expected a boolean featured flag {uid}")
            check(f["type"] in FAMILIES and f["label"].strip() and f["focus"].strip(), f"Missing review {uid}")
            l, t, r, b = f["box"]
            check(all(type(v) in (int, float) for v in f["box"])
                  and 0 <= l < r <= 3000 and 0 <= t < b <= 3000, f"Invalid PDF bounds {uid}")
            items.add(uid)
            if f["featured"]:
                priority.add(uid)
    if not queue:
        check(set(catalog["priority"]) == priority and len(catalog["priority"]) == len(priority),
              "Featured order and flags disagree")
        guide_ids = set()
        for pair in catalog.get("comparisons", []):
            key = pair["id"]
            check(ID.fullmatch(key) and key not in guide_ids, f"Invalid comparison ID {key}")
            check(len(pair["ids"]) == len(set(pair["ids"])) == 2 and set(pair["ids"]) <= items,
                  f"Missing or repeated comparison figure: {key}")
            check(pair["title"].strip() and pair["question"].strip(), f"Comparison needs a prompt: {key}")
            guide_ids.add(key)
    return items


class HttpsOnly(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        check(valid_url(newurl), "Expected a public HTTPS PDF redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def check_pdf(path, entry):
    check(path.is_file() and not path.is_symlink(), f"Missing PDF {path.name}")
    size = path.stat().st_size
    check(size <= SOURCE_LIMIT and size == entry.get("bytes", size), f"Size mismatch {entry['id']}")
    with path.open("rb") as fp:
        check(b"%PDF-" in fp.read(1024), f"Not a PDF {entry['id']}")
    h = digest(path)
    check(h == entry.get("sha256", h), f"PDF changed. Review the new edition first: {entry['id']}")
    with pdfium.PdfDocument(path) as doc:
        check(len(doc) > 0 and len(doc) == entry.get("pages", len(doc)), f"Page count changed {entry['id']}")
    return h


def fetch_one(p, cache, budget, opener, known=None):
    target = cache / p["file"]
    if target.exists() or target.is_symlink():
        return "cached", check_pdf(target, p)
    if known and p.get("sha256") in known:
        raise ValueError(f"Same PDF already stored as {known[p['sha256']]}")
    if "bytes" in p:
        budget.check(p["bytes"])
    req = Request(p["source"], headers={"User-Agent": "PaperFigureAtlas/1.0 (personal research)",
                                       "Accept": "application/pdf"})
    with opener.open(req, timeout=40) as response:
        check(valid_url(response.geturl()), "Only HTTPS downloads are accepted")
        expected = int(response.headers.get("Content-Length", 0))
        check(0 <= expected <= SOURCE_LIMIT, f"File too large {target.name}")
        budget.check(expected)
        with tempfile.NamedTemporaryFile(dir=cache, suffix=".part", delete=False) as temp:
            tmp = Path(temp.name)
            try:
                size = 0
                while block := response.read(256 * 1024):
                    if size == 0:
                        check(b"%PDF-" in block[:1024], f"Non-PDF response {p['id']}")
                    size += len(block)
                    check(size <= SOURCE_LIMIT, f"File too large {target.name}")
                    budget.check(size)
                    temp.write(block)
                temp.close()
                check(not expected or size == expected, f"Incomplete transfer {p['id']}")
                h = check_pdf(tmp, p)
                if known and h in known:
                    raise ValueError(f"Same PDF already stored as {known[h]}")
                # Do not replace a file created during the download.
                os.link(tmp, target)
                budget.used += size
            finally:
                tmp.unlink(missing_ok=True)
    return "saved", h


def fetch(catalog, cache, budget):
    validate(catalog, queue=True)
    cache.mkdir(parents=True, exist_ok=True)
    failures = []
    opener = build_opener(HttpsOnly())
    last_request = {}
    known = {}
    if any(not (cache / p["file"]).exists() for p in catalog["papers"]):
        for path in cache.iterdir():
            if path.suffix.lower() == ".pdf" and not path.is_symlink() and path.is_file():
                known[digest(path)] = path.name
    for p in catalog["papers"]:
        host = urlsplit(p["source"]).hostname
        if not (cache / p["file"]).exists():
            interval = 3.1 if host == "arxiv.org" else 1.0
            time.sleep(max(0, last_request.get(host, 0) + interval - time.monotonic()))
            last_request[host] = time.monotonic()
        try:
            status, h = fetch_one(p, cache, budget, opener, known)
            known[h] = p["file"]
            print(status, p["id"], h, flush=True)
        except (OSError, ValueError, pdfium.PdfiumError) as exc:
            if "Storage cap" in str(exc):
                raise
            failures.append(p["id"])
            print(p["id"], str(exc), file=sys.stderr)
    check(not failures, "Unresolved papers: " + ", ".join(failures))


def render_region(page, box, target=1920, scale_limit=4.3):
    """Render a PDF region directly. Box is [left, top, right, bottom] in points."""
    w, h = page.get_size()
    l, t, r, b = box
    check(0 <= l < r <= w and 0 <= t < b <= h, f"Region {box} outside {w} × {h}")
    check(w <= 3000 and h <= 3000, "Unexpected page dimensions")
    scale = min(scale_limit, target / max(r - l, b - t))
    # Quantize to an integer number of pixels per point when practical.
    if 2 <= scale <= 4.3 and scale % 1 < 0.1:
        scale = math.floor(scale)
    bitmap = page.render(scale=scale, crop=(l, h - b, w - r, t), draw_annots=False)
    try:
        pic = bitmap.to_pil()
        out = io.BytesIO()
        pic.save(out, "WEBP", quality=94 if target >= 1000 else 83, method=4)
        raw = out.getvalue()
        return {"width": pic.width, "height": pic.height, "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
                "image": "data:image/webp;base64," + base64.b64encode(raw).decode("ascii")}
    finally:
        bitmap.close()


def render_paper(job):
    p, path = job
    check_pdf(path, p)
    with pdfium.PdfDocument(path) as doc:
        for f in p["figures"]:
            pg = doc[f["page"] - 1]
            try:
                l, t, r, b = f["box"]
                txt = pg.get_textpage()
                try:
                    text = txt.get_text_bounded(l, pg.get_height() - b, r, pg.get_height() - t)
                    f["text_chars"] = len("".join(text.split()))
                finally:
                    txt.close()
                # Presence of PDF text is a hint, not proof that components are editable.
                f.update(render_region(pg, f["box"]))
            finally:
                pg.close()
    return p


def json_bytes(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def html_bytes(template, data, *, pdf_root="pdf/", link_study=False):
    shell = (HERE / template).read_text(encoding="utf-8")
    check(shell.count("<!--CATALOG-->") == 1, "Expected one data slot")
    shell = shell.replace("<!--PDFROOT-->", quote(pdf_root, safe="/"))
    shell = shell.replace("<!--STUDY-->", "design/index.html" if link_study else "")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return shell.replace("<!--CATALOG-->", payload).encode("utf-8")


def embedded(path):
    raw = path.read_text("utf-8")
    _, tag, rest = raw.partition('<script type="application/json" id="catalog">')
    check(tag, f"Missing embedded catalog in {path.name}")
    return json.loads(rest.partition("</script>")[0])


def strip_images(data):
    return {**data, "papers": [{**p, "figures": [
        {k: v for k, v in f.items() if k != "image"} for f in p["figures"]
    ]} for p in data["papers"]]}


def verify(data, original=None):
    ids = validate(data)
    seen = set()
    for p in data["papers"]:
        for f in p["figures"]:
            label = f["id"]
            scheme, b64 = f["image"].split(",", 1)
            check(scheme == "data:image/webp;base64", f"Remote or invalid image {label}")
            img = base64.b64decode(b64, validate=True)
            h = hashlib.sha256(img).hexdigest()
            check(h == f["sha256"] and h not in seen and f["bytes"] == len(img), f"Bad/duplicate image {label}")
            seen.add(h)
            with Image.open(io.BytesIO(img)) as pic:
                pic.load()
                check(pic.size == (f["width"], f["height"]) and pic.format == "WEBP", f"Bad dimensions {label}")
                check(min(pic.size) >= 40 and pic.getextrema()[0][0] < 240, f"Blank/tiny crop {label}")
    if original is not None:
        clean = strip_images(data)
        for p in clean["papers"]:
            for f in p["figures"]:
                for k in ("text_chars", "width", "height", "bytes", "sha256"):
                    f.pop(k)
        check(original == clean, "Source manifest differs from gallery")
    return f"{len(ids)} distinct embedded figures from {len(data['papers'])} papers"


def matching_study(out, catalog):
    """A gallery may link only to a full study covering these same source regions."""
    folder = out / "design"
    if not ((folder / "index.html").is_file() and (folder / "evidence.json").is_file()):
        return False
    data = json.loads((folder / "evidence.json").read_text(encoding="utf-8"))
    if data.get("schema") != "figure-atlas.design.v1" or data.get("scope") != "curated":
        return False
    expected = {f["id"]: (p["sha256"], f["page"], f["box"]) for p in catalog["papers"] for f in p["figures"]}
    actual = {r["id"]: (r["paper"]["sha256"], r["figure"]["page"], r["figure"]["box"])
              for r in data["readings"]}
    return len(expected) == len(data["readings"]) and expected == actual


def build(catalog, cache, out, budget, jobs):
    validate(catalog)
    todo = [(p, cache / p["file"]) for p in catalog["papers"]]
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        data = {**catalog, "papers": list(pool.map(render_paper, todo))}
    summary = verify(data, catalog)
    pdf_root = os.path.relpath(cache.resolve(), out.resolve()).replace(os.sep, "/") + "/"
    html = html_bytes("gallery.html", data, pdf_root=pdf_root, link_study=matching_study(out, catalog))
    index = json_bytes(strip_images(data))
    budget.check(len(html) + len(index))
    budget.write(out / "index.html", html)
    budget.write(out / "catalog.json", index)
    print(summary, "→", out / "index.html")


def verify_sources(catalog, cache):
    """Check original file identity, page count and the bounds of every crop."""
    validate(catalog)
    for p in catalog["papers"]:
        path = cache / p["file"]
        check_pdf(path, p)
        with pdfium.PdfDocument(path) as doc:
            for f in p["figures"]:
                w, h = doc.get_page_size(f["page"] - 1)
                check(f["box"][2] <= w and f["box"][3] <= h, f"Off-page crop: {f['id']}")
    return f"{len(catalog['papers'])} local source PDFs and their crop bounds verified"


def scan(catalog, cache, out, budget, jobs, page_limit, cap):
    """Generate a draft only. No measurements or labels are accepted implicitly."""
    validate(catalog, queue=True)
    tasks = []
    for p in catalog["papers"]:
        path = cache / p["file"]
        check_pdf(path, p)
        tasks.append((p["id"], path, page_limit, cap))
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        results = dict(pool.map(scan_one, tasks))
    draft = {"version": 1, "papers": []}
    for p in catalog["papers"]:
        row = results[p["id"]]
        check("error" not in row, f"{p['id']}: {row.get('error')}")
        paper = {k: v for k, v in p.items() if k != "figures"}
        paper.setdefault("title", row["title"])
        for k in ("sha256", "bytes", "pages", "candidates"):
            paper[k] = row[k]
        paper["pages_scanned"] = min(row["pages"], page_limit)
        draft["papers"].append(paper)
    budget.write(out / "candidates.json", json_bytes(draft))
    summary = sum(len(p["candidates"]) for p in draft["papers"])
    print(f"{summary} caption matches, including possible duplicates and citations")
    for paper in draft["papers"]:
        p = {**paper}
        path = cache / paper["file"]
        previews = []
        # Keep at most one paper in memory. All scanned pages are available for missed figures.
        with pdfium.PdfDocument(path) as pdf:
            for i in range(p["pages_scanned"]):
                pg = pdf[i]
                try:
                    w, h = pg.get_size()
                    img = render_region(pg, [0, 0, w, h], 1200, 1.7)
                    previews.append({"w": w, "h": h, "data": img["image"]})
                finally:
                    pg.close()
        data = {"paper": p, "previews": previews, "types": FAMILIES}
        budget.write(out / f"review-{p['id']}.html", html_bytes("select.html", data))
    budget.write(out / "index.html", html_bytes("intake.html", draft))
    print("Check the source page and the boundaries before exporting →", out / "index.html")


def merge(catalog, extra, budget, target):
    """Merge hand-reviewed papers into a new catalog. Keep existing IDs intact."""
    validate(catalog)
    updated = {**catalog, "papers": list(catalog["papers"]), "priority": list(catalog["priority"])}
    if "comparisons" in catalog:
        updated["comparisons"] = list(catalog["comparisons"])
    for path in extra:
        addition = json.loads(path.read_text(encoding="utf-8"))
        validate(addition)
        updated["papers"].extend(addition["papers"])
        updated["priority"].extend(addition["priority"])
        if addition.get("comparisons"):
            updated.setdefault("comparisons", []).extend(addition["comparisons"])
        updated["as_of"] = max(updated["as_of"], addition["as_of"])
    validate(updated)
    check(not target.exists(), f"Choose a new filename. Already exists: {target}")
    budget.write(target, json_bytes(updated))
    print(f"New catalog: {target}")


def selected(catalog, review):
    validate(catalog)
    check(review["schema"] == "figure-atlas.review.v1", "Not an atlas review file")
    records = review["reviews"]
    check(isinstance(records, dict), "Expected a review dictionary")
    paper_for = {f["id"]: p for p in catalog["papers"] for f in p["figures"]}
    rows = []
    for k, r in records.items():
        check(r["decision"] in ("keep", "hold", "skip", "") and isinstance(r["note"], str)
              and len(r["note"]) <= 4000, f"Invalid decision or note: {k}")
        if r["decision"] != "keep":
            continue
        p = paper_for.get(k)
        check(p and p["sha256"] == r["source_sha256"], f"Missing/changed paper: {k}")
        f = next(f for f in p["figures"] if f["id"] == k)
        check(f["box"] == r["box"] and f["page"] == r["page"], f"Figure has changed: {k}")
        rows.append({"paper": {key: v for key, v in p.items() if key != "figures"},
                     "figure": f, "note": r["note"]})
    return {"schema": "figure-atlas.selected.v1", "figures": rows}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("fetch", "scan", "merge", "build", "verify", "selected"))
    parser.add_argument("--catalog", type=Path, default=HERE / "catalog.json",
                        help="Published catalog or a JSON source queue for fetch/scan")
    parser.add_argument("--cache", type=Path, default=CACHE, help="Project PDF directory (default output/figure-atlas/pdf)")
    parser.add_argument("--out", type=Path, help="Output directory (scan/build/verify) or new JSON file (merge/selected)")
    parser.add_argument("--jobs", type=int, default=3, choices=range(1, 7))
    parser.add_argument("--budget-mb", type=int, default=3000, help="Managed storage cap in decimal MB. Cannot exceed 3000.")
    parser.add_argument("--pages", type=int, default=12, help="Scan only this many pages per PDF")
    parser.add_argument("--max-figure", type=int, default=12, help="Highest figure number to suggest per PDF")
    parser.add_argument("--add", type=Path, nargs="+", help="One or more exported paper catalogs (merge)")
    parser.add_argument("--review", type=Path, help="Saved decisions and notes (selected)")
    parser.add_argument("--check-pdfs", action="store_true", help="Verify matching local sources and bounds as well")
    args = parser.parse_args(argv)
    check(0 < args.budget_mb <= 3000, "--budget-mb must be between 1 and 3000")
    check(0 < args.pages <= 100 and 0 < args.max_figure < 100, "Expected page cap 1–100 and figure cap 1–99")
    stage, cache = args.stage, project_cache(args.cache)
    out = args.out or (WORK / "candidates" if stage == "scan" else OUT)
    # Verify is read-only and does not require any local PDF or network access.
    catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
    if stage == "verify":
        data = embedded(out / "index.html")
        print(verify(data, catalog))
        check(json.loads((out / "catalog.json").read_text(encoding="utf-8")) == strip_images(data),
              "Metadata export differs from embedded gallery")
        if args.check_pdfs:
            print(verify_sources(catalog, cache))
        return
    with writer_lock(WORK):
        run_writer(args, catalog, cache, out)


def run_writer(args, catalog, cache, out):
    stage = args.stage
    roots = [WORK, OUT, HERE, cache, out if stage not in ("merge", "selected") else out.parent]
    budget = Budget(roots, args.budget_mb * 1_000_000)
    if stage == "fetch":
        fetch(catalog, cache, budget)
    elif stage == "scan":
        check(out.resolve() != OUT.resolve(), "Keep the intake sheet separate from the published index")
        scan(catalog, cache, out, budget, args.jobs, args.pages, args.max_figure)
    elif stage == "merge":
        check(args.add and args.out, "merge needs --add and a new --out JSON path")
        merge(catalog, args.add, budget, out)
    elif stage == "selected":
        check(args.review and args.out and not out.exists(), "Use --review and a new --out JSON path")
        data = selected(catalog, json.loads(args.review.read_text("utf-8")))
        budget.write(out, json_bytes(data))
        print(len(data["figures"]), "selected references")
    elif stage == "build":
        build(catalog, cache, out, budget, args.jobs)
    print(f"Managed storage: {budget.used / 1e6:.1f} / {budget.limit / 1e6:.0f} MB")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, pdfium.PdfiumError) as exc:
        sys.exit(f"Atlas: {exc}")
