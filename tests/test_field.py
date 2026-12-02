import contextlib
import io
import unittest

import field


class FieldContractTests(unittest.TestCase):
    W, H = 24, 8

    def test_every_field_returns_a_bounded_grid(self):
        for name in field.MODE_NAMES:
            with self.subTest(mode=name):
                f = field.make_field(name, seed=3)
                f.warm(3, self.W, self.H)
                grid = f.frame(self.W, self.H, 0.5)
                self.assertEqual(len(grid), self.H)
                self.assertTrue(all(len(row) == self.W for row in grid))
                for row in grid:
                    for value in row:
                        self.assertGreaterEqual(value, 0.0)
                        self.assertLessEqual(value, 1.0)

    def test_stateful_fields_are_deterministic(self):
        for name in ("fire", "life"):
            with self.subTest(mode=name):
                a = field.make_field(name, seed=11)
                b = field.make_field(name, seed=11)
                a.warm(6, self.W, self.H)
                b.warm(6, self.W, self.H)
                self.assertEqual(a.grid, b.grid)

    def test_stateful_fields_reset_when_resized(self):
        for name in ("fire", "life"):
            with self.subTest(mode=name):
                f = field.make_field(name, seed=5)
                f.frame(10, 4, 0.0)
                grid = f.frame(20, 6, 0.1)
                self.assertEqual(len(grid), 6)
                self.assertTrue(all(len(row) == 20 for row in grid))


class PaletteTests(unittest.TestCase):
    def test_luts_are_complete_and_in_range(self):
        for name, stops in field.PALETTES.items():
            with self.subTest(palette=name):
                lut = field.make_lut(stops)
                self.assertEqual(len(lut), 256)
                for rgb in lut:
                    self.assertEqual(len(rgb), 3)
                    for channel in rgb:
                        self.assertTrue(0 <= channel <= 255)

    def test_lut_endpoints_match_stops(self):
        for name, stops in field.PALETTES.items():
            with self.subTest(palette=name):
                lut = field.make_lut(stops)
                self.assertEqual(lut[0], tuple(stops[0][1]))
                self.assertEqual(lut[-1], tuple(stops[-1][1]))


class RendererTests(unittest.TestCase):
    def test_plain_art_uses_the_ramp(self):
        renderer = field.Renderer(color=False)
        lut = field.make_lut(field.PALETTES["ember"])
        grid = [[0.0, 1.0], [0.5, 0.25]]
        lines = renderer.art(grid, lut).splitlines()
        self.assertEqual(lines[0], field.Renderer.RAMP[0] + field.Renderer.RAMP[-1])
        self.assertEqual(len(lines), 2)
        self.assertTrue(all(len(line) == 2 for line in lines))

    def test_colour_art_halves_the_rows(self):
        renderer = field.Renderer(color=True)
        lut = field.make_lut(field.PALETTES["ocean"])
        grid = [[0.0, 0.5], [1.0, 0.25]]
        art = renderer.art(grid, lut)
        self.assertEqual(len(art.splitlines()), 1)
        self.assertIn("\x1b[38;2;", art)


class CliTests(unittest.TestCase):
    def test_size_parsing(self):
        self.assertEqual(field.parse_size("76x18"), (76, 18))
        self.assertEqual(field.parse_size("2X2"), (8, 4))

    def test_bad_size_exits(self):
        with self.assertRaises(SystemExit):
            field.parse_size("nope")

    def test_list_runs(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(field.main(["--list"]), 0)
        self.assertIn("plasma", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
