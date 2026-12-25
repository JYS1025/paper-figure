"""Known colors, text transforms, hidden glyphs, and binding to the selected sources."""
import copy
import unittest

import numpy as np
import pypdfium2 as pdfium

if __package__:
    from . import appearance as a, atlas, distill, test_atlas, verify_fonts
else:
    import appearance as a
    import atlas
    import distill
    import test_atlas
    import verify_fonts


class AppearanceTest(unittest.TestCase):
    def test_rgb_after_render_and_actual_interior_coordinates(self):
        rgb = np.full((30, 40, 3), 255, np.uint8)
        rgb[2:10, 4:14] = [10, 52, 202]
        rgb[20:28, 25:35] = [10, 52, 202]
        rgb[13, :] = [140, 200, 90]  # A thin rule has no flat interior.
        rgb[14:20, :10] = [245, 250, 252]  # near white
        colors = a.flat_colors(rgb)
        self.assertEqual(len(colors), 1)
        sample = colors[0]
        self.assertEqual((sample["rgb"], sample["centers"], sample["pct"]), ("#0A34CA", 96, 8.))
        x, y, w, h = [round(t*s/100) for t, s in zip(sample["xywh"], (40, 30, 40, 30))]
        self.assertEqual((w, h), (3, 3))
        self.assertTrue(np.all(rgb[y:y+h, x:x+w] == [10, 52, 202]))
        self.assertEqual(a.flat_colors(rgb[:2, :]), [])

    def test_pdf_render_and_text_colors_are_not_bgr(self):
        raw = test_atlas.sample_pdf(b"0.8 0.2 0.4 rg 50 200 100 50 re f\n"
                                   b"0.2 0.4 0.8 rg BT /F1 10 Tf 50 170 Td (ABC) Tj ET\n")
        with pdfium.PdfDocument(raw) as doc:
            page = doc[0]
            m = distill.measure(page, [0, 100, 250, 235])
            page.close()
        self.assertEqual(m["flat_colors"][0]["rgb"], "#CC3366")
        self.assertEqual(m["type_samples"][0]["rgb"], "#3366CC")
        self.assertIsNone(m["type_pt"])
        self.assertEqual(m["type_count"], 3)

    def test_text_em_visibility_crop_and_restore(self):
        raw = test_atlas.sample_pdf(
            b"q 6 0 0 7.5 40 240 cm BT /F1 1 Tf (ABCDEFGHIJKL) Tj ET Q\n"
            b"q BT /F1 12 Tf 3 Tr 40 215 Td (HIDDEN) Tj ET Q\n"
            b"BT /F1 12 Tf 40 190 Td (COVERED) Tj ET\n"
            b"1 g 30 180 150 25 re f\n"
            b"0 g BT /F1 12 Tf 40 150 Td (OUTSIDE) Tj ET\n")
        with pdfium.PdfDocument(raw) as doc:
            page = doc[0]
            box = [20, 100, 245, 215]
            before = atlas.render_region(page, box)
            m = distill.measure(page, box)
            self.assertEqual(m, distill.measure(page, box))
            self.assertEqual(before, atlas.render_region(page, box))
            page.close()
        self.assertEqual(m["type_excluded"], {"hidden": 6, "no_change": 7})
        self.assertEqual((m["type_count"], m["type_pt"]), (12, 7.5))
        self.assertEqual(m["type_samples"][0]["face"], "Helvetica")
        self.assertTrue(0 < m["glyph_height_pt"] < m["type_pt"])

    def test_keep_anonymous_fonts_and_oblique_transforms_separate(self):
        self.assertIsNone(a.family("font000000002f757ba9"))
        self.assertEqual(a.family("HelveticaNeueLTStd-Roman3"), "Helvetica Neue")
        self.assertEqual(a.family("Helvetica-Bold"), "Helvetica")
        self.assertEqual(a.vertical_size(1, pdfium.PdfMatrix(5, 0, 0, 6.332, 0, 0)), 6.33)
        for args in [(0, 1, -1, 0), (-1, 0, 0, 1), (1, 0, .25, 1), (1, 0, 0, -1)]:
            self.assertIsNone(a.vertical_size(12, pdfium.PdfMatrix(*args, 0, 0)))

    def test_font_counts_are_per_paper_and_figure(self):
        data = [dict(id=i, paper=dict(id=p), metrics={"type_samples": [
            {"family": "A"}, {"family": "A"}, {"family": None}]})
            for i, p in [("one", "P"), ("two", "P"), ("three", "Q")]]
        self.assertEqual(a.font_usage(data), [{"name": "A", "papers": 2, "figures": 3}])

    def test_cross_reader_requires_location_size_and_exact_face(self):
        crop = [10, 20, 210, 120]
        sample = dict(face="ArialMT", pt=7.49, xywh=[50, 10, 5, 5])
        char = dict(top=30, bottom=35, x0=112, x1=116,
                    upright=True, size=7.494, fontname="ABCXYZ+ArialMT")
        self.assertTrue(verify_fonts.matches(sample, crop, [char]))
        for part in ({"x0": 130, "x1": 133}, {"top": 38, "bottom": 40}, {"size": 7.51},
                     {"fontname": "Arial-BoldMT"}, {"upright": False}):
            self.assertFalse(verify_fonts.matches(sample, crop, [{**char, **part}]))

    def test_lab_is_scoped_and_checks_measured_values(self):
        config = distill.load(atlas.ROOT/"skills/paper-figure/examples/type-color.json")
        rows = []
        for uid, rec in config["observations"].items():
            rows.append(dict(id=uid, lock=rec["cropLock"], metrics={
                "marks": [{**color, "alpha": 255, "kind": "fill"} for color in rec["colors"]],
                "type_samples": copy.deepcopy(rec["type"])}))
        def link(records):
            return distill.appearance_lab(dict(scope="curated", readings=records), atlas.OUT/"design")
        self.assertIsNone(link(rows[:1]))
        self.assertTrue(link(rows).endswith("assets/type-color/index.html"))
        for field, key in (("type_samples", "pt"), ("marks", "rgb"), ("marks", "alpha")):
            bad = copy.deepcopy(rows)
            bad[0]["metrics"][field][0][key] = 0
            with self.assertRaisesRegex(ValueError, "reference"):
                link(bad)


if __name__ == "__main__":
    unittest.main()
