"""Reproducible checks of coverage, selective reuse, PDF measurement and saved reports."""
import copy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

import pypdfium2 as pdfium

if __package__:
    from . import atlas, distill as d, test_atlas, vector_style
else:
    import atlas
    import distill as d
    import test_atlas
    import vector_style


class Coverage(unittest.TestCase):
    def setUp(self):
        self.catalog = d.load(d.HERE / "catalog.json")
        self.study = d.load(d.HERE / "study.json")
        self.all = d.selection(self.catalog, "curated")

    def test_scope_matches_readings_and_portable_guide(self):
        rules, readings = d.apply_study(self.study, self.all)
        priority = d.selection(self.catalog, "priority")
        self.assertEqual((len(self.all), len(priority), len(rules)), (138, 35, 16))
        self.assertEqual(len({p["id"] for p, _ in self.all.values()}), 75)
        self.assertEqual({r["id"] for r in readings if r.get("detail")}, set(priority))
        self.assertEqual({r["id"] for r in readings}, set(self.all))
        self.assertEqual(len(readings), len(self.study["readings"]))
        self.assertEqual(len({r["seen"] for r in readings}), 138)
        self.assertEqual(len({r["reuse"] for r in readings}), 138)
        self.assertEqual(sum(len(r.get("regions", [])) for r in readings), 108)
        self.assertEqual(sum(len(r.get("probes", [])) for r in readings), 67)
        guide = (atlas.ROOT/"skills/paper-figure/references/design-patterns.md").read_text()
        sources = (atlas.ROOT/"skills/paper-figure/references/reference-cards.md").read_text()
        for r in readings:
            if r["id"] in priority:
                self.assertTrue(r.get("regions"))
                self.assertTrue(r["detail"].get("style"))
            if r.get("regions"):
                p, f = self.all[r["id"]]
                self.assertIn(f'{p["source"]}#page={f["page"]}', sources)
        for rule in rules:
            samples = [r for r in readings if r["rule"] == rule["id"]]
            self.assertGreaterEqual(len({self.all[r["id"]][0]["id"] for r in samples}), 4)
            self.assertTrue(any(r["id"] in priority for r in samples))
            self.assertIn("### " + rule["id"].title() + "\n", guide)
            self.assertIn(f'assets/design-patterns/{rule["id"]}.svg', guide)
            self.assertTrue(rule["exercise"]["answer"] and rule["exercise"]["question"])
        self.assertEqual(len(d.drawings(rules, d.OUT/"design")), 16)

    def test_gallery_never_links_to_a_subset_or_a_different_edition(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.assertFalse(atlas.matching_study(folder, self.catalog))
            study = folder/"design"
            study.mkdir()
            (study/"index.html").write_text("placeholder")
            report = {"schema": "figure-atlas.design.v1", "scope": "curated",
                      "readings": [{"id": uid, "paper": {"sha256": p["sha256"]}, "figure": f}
                                   for uid, (p, f) in self.all.items()]}
            def matches():
                (study/"evidence.json").write_bytes(atlas.json_bytes(report))
                return atlas.matching_study(folder, self.catalog)
            self.assertTrue(matches())
            report["scope"] = "review"
            self.assertFalse(matches())
            report["scope"] = "curated"
            row = report["readings"].pop()
            self.assertFalse(matches())
            row["paper"]["sha256"] = "b"*64
            report["readings"].append(row)
            self.assertFalse(matches())

    def review(self, uid, decision="keep"):
        p, f = self.all[uid]
        return dict(decision=decision, note="private content here", page=f["page"],
                    box=f["box"], source_sha256=p["sha256"])

    def test_selections_exclude_notes_and_unselected_papers(self):
        ids = "mae-f1", "vggt-f2", "clip-f4"
        review = dict(schema="figure-atlas.review.v1",
                      reviews={k: self.review(k, v) for k, v in zip(ids, ("hold", "keep", "skip"))})
        accepted = atlas.selected(self.catalog, review)
        for mode, data in (("accepted", accepted), ("review", review)):
            entries = d.selection(self.catalog, mode, data)
            self.assertEqual(list(entries), ["vggt-f2"])
            report = d.assemble(mode, entries, self.study, {"vggt-f2": {"marks": []}})
            self.assertEqual(len(report["rules"]), 1)
            self.assertEqual(report["summary"]["papers"], 1)
            self.assertEqual(report["summary"]["studied"], 1)
            for phrase in ("private content here", "mae-f1", "clip-f4"):
                self.assertNotIn(phrase, str(report))
            self.assertNotIn("private content here", d.write_report(report).decode("utf-8"))
        accepted["figures"] *= 2
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            d.selection(self.catalog, "accepted", accepted)

    def test_empty_or_stale_selection_never_falls_back(self):
        uid = "mae-f1"
        review = dict(schema="figure-atlas.review.v1", reviews={})
        with self.assertRaisesRegex(ValueError, "Empty selection"):
            d.selection(self.catalog, "review", review)
        for k, val in (("box", [1, 2, 3, 4]), ("page", 999), ("source_sha256", "0"*64)):
            review["reviews"][uid] = {**self.review(uid), k: val}
            with self.assertRaisesRegex(ValueError, "changed"):
                d.selection(self.catalog, "review", review)

    def test_worksheet_requires_a_new_reading_and_lock(self):
        uid = self.study["readings"].pop()["id"]
        with self.assertRaisesRegex(ValueError, "Unreviewed"):
            d.apply_study(self.study, self.all)
        form = d.apply_study(self.study, self.all, worksheet=True)
        self.assertEqual(form["readings"][-1],
                         dict(id=uid, lock=d.fingerprint(*self.all[uid]), rule="", seen="", reuse=""))
        with self.assertRaisesRegex(ValueError, "Missing seen"):
            d.apply_study(form, self.all)
        form["readings"][-1].update(rule="geometry", seen="Crop", reuse="Test")
        p, f = self.all[uid]
        for pair in ((p, {**f, "page": 999}), (p, {**f, "box": [0, 0, 100, 200]}),
                     ({**p, "sha256": "e"*64}, f)):
            with self.assertRaisesRegex(ValueError, "Re-read"):
                d.apply_study(form, {uid: pair})

    def test_rules_and_position_bounds_are_checked(self):
        for change in ("related", "region", "kind", "detail", "rule", "duplicate"):
            study = copy.deepcopy(self.study)
            row = study["readings"][0]
            if change == "related":
                study["rules"][0]["related"] = "unknown"
            if change == "region":
                row["regions"][0]["xywh"] = [95, 0, 15, 45]
            if change == "kind":
                row["probes"][0]["kind"] = "unknown"
            if change == "detail":
                row["detail"]["stress"] = "  "
            if change == "rule":
                row["rule"] = "unknown"
            if change == "duplicate":
                study["readings"].append(row)
            with self.subTest(field=change), self.assertRaises(ValueError):
                d.apply_study(study, self.all)

    def test_report_destination_excludes_pdfs_gallery_and_outside_paths(self):
        for path in (atlas.OUT, atlas.CACHE, atlas.CACHE/"other", atlas.ROOT/"test"):
            with self.assertRaises(ValueError):
                d.destination(path)

    @unittest.skipUnless(shutil.which("node"), "Node unavailable")
    def test_all_rule_figure_and_comparison_links(self):
        shell = (d.HERE / "design.html").read_text()
        script = shell.split("<script>\n", 1)[1].split("</script>", 1)[0]
        subprocess.run(["node", "--check"], text=True, input=script, check=True)
        logic = script[script.index("function resolvePair("):script.index("function render(){")]
        cases = """const assert = require("node:assert/strict");
const data=JSON.parse(require("node:fs").readFileSync(0, "utf8"));
const rows=data.readings, rules=new Map(data.rules.map(x=>[x.id,x])), ids=new Map(rows.map(x=>[x.id,x]));
const resolve=hash=>resolvePair(hash,rules,ids,rows);
for (const r of data.rules){
 const v=resolve("#"+r.id);
 assert.equal(v.current.id,r.id);
 assert.equal(v.pair.length,2);
 for(const a of v.members){
  assert.equal(resolve("#"+a.id).pair[0],a);
  for(const b of v.members){
   const p=resolve("#"+a.id+"/"+b.id).pair;
   assert.notEqual(p[0],p[1]);assert.equal(p[0],a);
   if(b!==a)assert.equal(p[1],b);
  }
 }
}
const one=rows[0], only=[one], rule=rules.get(one.rule);
assert.equal(resolve("#"+one.id+"/"+rows.at(-1).id).pair[1].rule,one.rule);
assert.deepEqual(resolvePair("#unknown",new Map([[rule.id, rule]]),new Map([[one.id,one]]),only).pair,only);
"""
        subprocess.run(["node", "-e", logic+cases], input=json.dumps(self.study), text=True, check=True)


class Measurements(unittest.TestCase):
    def test_stroke_scaling_rotation_reflection_and_nonuniform_transforms(self):
        width = vector_style.width_in_points
        self.assertEqual(width(pdfium.PdfMatrix(0, 2, -2, 0, 13, 19), .8), 1.6)
        self.assertEqual(width(pdfium.PdfMatrix(-3, 0, 0, 3, 0, 0), .25), .75)
        self.assertIsNone(width(pdfium.PdfMatrix(1, 0, 0, 2, 0, 0), .5))
        self.assertIsNone(width(pdfium.PdfMatrix(1, 0, .1, 1, 0, 0), .5))
        self.assertIsNone(width(pdfium.PdfMatrix(), 0))

    def test_offline_round_trip_against_a_known_pdf(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw = test_atlas.sample_pdf()
            (root/"sample.pdf").write_bytes(raw)
            p = dict(id="test", file="sample.pdf", pages=1, bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                     name="Sample", title="No script </script><script>bad()", authors="Test", year=2025, venue="Test",
                     publication="https://example.org/", source="https://example.org/sample.pdf",
                     field="Test", kind="journal", edition="Local", article_license="unverified")
            f = dict(number=1, page=1, box=[30, 115, 220, 210], id="test-f1", type="개념 도해", featured=False, label="Test")
            entries = {f["id"]: (p, f)}
            probe = dict(kind="fill", label="Area", xywh=[5.26, 10.53, 84.21, 78.95])
            readings = [dict(id=f["id"], lock=d.fingerprint(p, f), rule="area", seen="One", reuse="Two", probes=[probe])]
            rules = [dict.fromkeys("id group title question fixed variable draw check switch".split(), "area")]
            study = dict(schema=d.SCHEMA, rules=rules, readings=readings)
            metrics, images = d.measure_papers(entries, root, {f["id"]: [probe]})
            m = metrics[f["id"]]
            self.assertAlmostEqual(m["chroma_pct"], 100*160*75/(190*95), delta=.15)
            self.assertAlmostEqual(m["near_white_pct"]+m["chroma_pct"], 100)
            self.assertAlmostEqual(m["width_mm"], 190*25.4/72, places=2)
            self.assertEqual(m["aspect"], 2.)
            self.assertIsNone(m["glyph_height_pt"])
            self.assertEqual(m["marks"], [{**probe, "rgb": "#1A4D80", "alpha": 255}])
            with self.assertRaisesRegex(ValueError, "Missing or ambiguous"):
                d.measure_papers(entries, root, {f["id"]: [{**probe, "kind": "stroke"}]})
            result = d.assemble("review", entries, study, metrics)
            out = root/"test"/"study"
            page = d.publish(result, images, out, root, None, atlas.Budget([root]))
            data = atlas.embedded(page)
            self.assertEqual(data["examples"], {})
            self.assertEqual(data["images"], images)
            self.assertIsNone(data["gallery"])
            html = d.report_page(result, images, out, root, None)
            self.assertIn(b'content="../../"', html)
            self.assertNotIn(b"</script><script>bad()", html)
            for file in ("index.html", "design.md", "evidence.json"):
                with self.subTest(corrupted=file):
                    saved = (out/file).read_bytes()
                    (out/file).write_bytes(b"{}" if file.endswith("json") else saved+b" changed")
                    with self.assertRaises(ValueError):
                        d.verify(out, result, html)
                    (out/file).write_bytes(saved)
            with self.assertRaisesRegex(ValueError, "Storage cap"):
                d.publish(result, images, root/"no-space", root, None, atlas.Budget([], 1))
            self.assertFalse((root/"no-space").exists())


if __name__ == "__main__":
    unittest.main()
