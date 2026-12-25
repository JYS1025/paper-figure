"""Offline regression checks. No personal papers, external requests or browser required."""

import copy
import hashlib
import io
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

if __package__:
    from . import atlas, scan
else:
    import atlas
    import scan


def sample_pdf(content=None):
    """One vector rectangle and a caption using the built-in PDF Helvetica font."""
    stream = (b"0.1 0.3 0.5 rg 40 190 160 75 re f\n"
              b"0 g BT /F1 10 Tf 40 161 Td (Figure 1: Caption) Tj ET\n")
    if content is not None:
        stream = content
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>",
        (b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 390] /Contents 4 0 R "
         b"/Resources << /Font << /F1 5 0 R >> >> >>"),
        b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"endstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    raw = b"%PDF-1.4\n"
    index = b"xref\n0 6\n0000000000 65535 f \n"
    for i, obj in enumerate(objects, 1):
        index += b"%010d 00000 n \n" % len(raw)
        raw += b"%d 0 obj\n" % i + obj + b"\nendobj\n"
    return (raw + index + b"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % len(raw))


class Stream(io.BytesIO):
    def __init__(self, raw, declared=None):
        super().__init__(raw)
        self.headers = {} if declared is None else {"Content-Length": str(declared)}

    @staticmethod
    def geturl():
        return "https://example.org/article.pdf"


class AtlasTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.raw = sample_pdf()
        self.f = dict(id="unit-f1", number=1, page=1, box=[30, 115, 220, 210],
                      type="개념 도해", label="합성 사각형", focus="경계 검증", featured=True)
        self.p = dict(id="unit", name="Test", year=2024, venue="Venue", field="Test",
                      edition="Example", article_license="unverified", file="unit.pdf",
                      sha256=hashlib.sha256(self.raw).hexdigest(), pages=1, bytes=len(self.raw),
                      authors="Example", kind="conference", title="Single figure",
                      source="https://example.org/article.pdf", publication="https://example.org/",
                      figures=[self.f])
        self.data = dict(version=1, as_of="2026-12-25", priority=["unit-f1"], papers=[self.p])

    def fetch(self, body, budget=None, known=None):
        opener = Mock()
        opener.open.return_value = body
        return atlas.fetch_one(self.p, self.root, budget or atlas.Budget([self.root]), opener, known)

    def test_budget_counts_nested_paths_once_and_includes_replacement_peak(self):
        (self.root / "nested").mkdir()
        name = self.root / "nested/a"
        name.write_bytes(b"123")
        budget = atlas.Budget([self.root, name, self.root / "nested"], 6)
        self.assertEqual(budget.used, 3)
        with self.assertRaisesRegex(ValueError, "Storage cap"):
            budget.write(name, b"1234")
        self.assertEqual(name.read_bytes(), b"123")
        budget.write(name, b"1")
        self.assertEqual(budget.used, 1)
        self.assertEqual(atlas.Budget([self.root], 4_000_000_000).limit, 3_000_000_000)

    def test_cache_is_inside_project(self):
        self.assertEqual(atlas.project_cache(atlas.CACHE), atlas.ROOT / "output/figure-atlas/pdf")
        for bad in (atlas.ROOT.parent, atlas.ROOT, atlas.ROOT / "../other", Path.home() / "Downloads"):
            with self.assertRaisesRegex(ValueError, "inside"):
                atlas.project_cache(bad)

    def test_writer_lock_prevents_a_second_budget_snapshot(self):
        with atlas.writer_lock(self.root):
            with self.assertRaisesRegex(ValueError, "Another atlas job"):
                with atlas.writer_lock(self.root):
                    self.fail("two writers acquired the same lock")
        with atlas.writer_lock(self.root):
            self.assertTrue((self.root / ".writer.lock").exists())

    def test_compare_requires_two_existing_figures(self):
        pair = dict(id="sample", ids=["unit-f1", "unit-f2"], title="한 쌍", question="비교할 점은?")
        data = {**self.data, "comparisons": [pair]}
        with self.assertRaisesRegex(ValueError, "comparison figure"):
            atlas.validate(data)
        self.p["figures"].append({**self.f, "number": 2, "id": "unit-f2", "featured": False})
        self.assertEqual(len(atlas.validate(data)), 2)
        pair["ids"] = ["unit-f1", "unit-f1"]
        with self.assertRaisesRegex(ValueError, "comparison figure"):
            atlas.validate(data)

    def test_duplicate_keys_repeated_files_and_unsafe_sources(self):
        atlas.validate(self.data)
        for patch in [{"source": "http://example.org/file.pdf"}, {"file": "../other.pdf"},
                      {"source": "https://name:password@example.org/"}, {"file": "bad\\name.pdf"},
                      {"file": "bad\nname.pdf"}, {"year": "2024"}]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                atlas.validate({**self.data, "papers": [{**self.p, **patch}]})
        for second in (self.p, {**self.p, "id": "other", "file": "UNIT.pdf"},
                       {**self.p, "id": "other", "file": "other.pdf", "source": "https://example.org/other"}):
            with self.assertRaises(ValueError):
                atlas.validate({"version": 1, "papers": [self.p, second]}, queue=True)
        with self.assertRaisesRegex(ValueError, "Featured"):
            atlas.validate({**self.data, "priority": []})

    def test_invalid_or_duplicate_stream_leaves_no_parts(self):
        bare = {k: v for k, v in self.p.items() if k not in ("bytes", "sha256")}
        pdf_hash = self.p["sha256"]
        self.p = bare
        for body, cap, known in (
            (Stream(b"<html>Unavailable</html>"), 1_000_000, None),
            (Stream(self.raw, len(self.raw) + 1), 1_000_000, None),
            (Stream(self.raw), 100, None),
            (Stream(self.raw, atlas.SOURCE_LIMIT + 1), 1_000_000, None),
            (Stream(self.raw), 1_000_000, {pdf_hash: "existing.pdf"}),
        ):
            with self.subTest(cap=cap), self.assertRaises(ValueError):
                self.fetch(body, atlas.Budget([self.root], cap), known)
            self.assertEqual(list(self.root.iterdir()), [])

    def test_cached_file_must_match_before_reuse(self):
        result = self.fetch(Stream(self.raw))
        self.assertEqual(result, ("saved", self.p["sha256"]))
        opener = Mock()
        self.assertEqual(atlas.fetch_one(self.p, self.root, atlas.Budget([self.root]), opener)[0], "cached")
        opener.open.assert_not_called()
        self.p["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "changed"):
            atlas.check_pdf(self.root / self.p["file"], self.p)

    def test_detector_renders_a_real_pdf_and_rejects_off_page_box(self):
        path = self.root / "unit.pdf"
        path.write_bytes(self.raw)
        candidate = scan.scan_pdf(path, 1, 1)["candidates"][0]
        self.assertEqual((candidate["figure"], candidate["page"]), (1, 1))
        self.assertIn("1 local source", atlas.verify_sources(self.data, self.root))
        media = copy.deepcopy(self.data)
        atlas.render_paper((media["papers"][0], path))
        self.assertIn("1 distinct embedded", atlas.verify(media, self.data))
        self.assertNotIn("image", atlas.strip_images(media)["papers"][0]["figures"][0])
        self.f["box"] = [1, 60, 301, 90]
        with self.assertRaisesRegex(ValueError, "Off-page"):
            atlas.verify_sources(self.data, self.root)
        media["papers"][0]["figures"][0]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "Bad/duplicate"):
            atlas.verify(media)

    def test_export_requires_the_same_source_page_and_region(self):
        record = dict(decision="keep", note="유지", page=1, box=self.f["box"], source_sha256=self.p["sha256"])
        def selection(**overrides):
            return atlas.selected(self.data, {"schema": "figure-atlas.review.v1",
                                             "reviews": {"unit-f1": {**record, **overrides}}})["figures"]
        self.assertEqual(selection()[0]["note"], "유지")
        for d in ("hold", "skip", ""):
            self.assertEqual(selection(decision=d), [])
        for patch in [dict(page=2), dict(source_sha256="0"*64), dict(box=[1, 2, 3, 4]), dict(decision="yes")]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                selection(**patch)

    def test_merge_adds_only_distinct_papers_to_a_new_file(self):
        add = copy.deepcopy(self.data)
        add["papers"][0].update(id="next", sha256="0"*64, file="next.pdf", source="https://example.org/next.pdf")
        add["papers"][0]["figures"][0]["id"] = "next-f1"
        add["priority"] = ["next-f1"]
        input_file, target = self.root / "add.json", self.root / "combined.json"
        input_file.write_bytes(atlas.json_bytes(add))
        b = atlas.Budget([self.root])
        atlas.merge(self.data, [input_file], b, target)
        self.assertEqual(json.loads(target.read_text())["priority"], ["unit-f1", "next-f1"])
        with self.assertRaisesRegex(ValueError, "Already exists"):
            atlas.merge(self.data, [input_file], b, target)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            atlas.merge(self.data, [input_file, input_file], b, self.root / "bad.json")

    def test_embedded_json_is_data_even_with_arbitrary_paper_titles(self):
        self.p["title"] = "가</script><img src=x>나"
        for template in ("gallery.html", "intake.html", "select.html"):
            out = self.root / template
            raw = atlas.html_bytes(template, self.data)
            self.assertNotIn(b"</script><img", raw)
            out.write_bytes(raw)
            self.assertEqual(atlas.embedded(out), self.data)
            if shutil.which("node"):
                script = raw.decode().split("<script>")[1].split("</script>")[0]
                subprocess.run(["node", "--check"], input=script, text=True, check=True)

    def test_curated_catalog(self):
        catalog = json.loads((atlas.HERE / "catalog.json").read_text(encoding="utf-8"))
        ids = atlas.validate(catalog)
        self.assertTrue(set(catalog["priority"]).issubset(ids))
        self.assertEqual(set(atlas.FAMILIES), {f["type"] for p in catalog["papers"] for f in p["figures"]})


if __name__ == "__main__":
    unittest.main()
