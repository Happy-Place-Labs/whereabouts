"""The region map, drawn without the internet: elevation and coastline are made up here."""
import json
import math
import struct
import sys
import tempfile
import time
import unittest
import urllib.error
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "shared"))
import draw_map  # noqa: E402

SPEC = {
    "title": "Two hills & a plain", "bounds": [10.0, 40.0, 10.6, 40.5],
    "regions": [{"name": "West <Hills>", "points": [[10.15, 40.25]]}, {"name": "East Plain", "points": [[10.45, 40.25]]}],
    "places": [{"name": "Port", "at": [10.3, 40.15]}, {"name": "Top", "at": [10.15, 40.3], "kind": "peak"}],
}
SHORE = [(10.05, 40.05), (10.55, 40.05), (10.55, 40.45), (10.05, 40.45), (10.05, 40.05)]  # land on the left


def png(rows, filters=(0,)):
    """An RGB image, using each kind of row filter in turn."""
    raw, above = b"", bytes(len(rows[0]))
    for n, row in enumerate(rows):
        how, line = filters[n % len(filters)], bytearray()
        for i, value in enumerate(row):
            a, c = (row[i - 3], above[i - 3]) if i >= 3 else (0, 0)
            b = above[i]
            p = a + b - c
            nearest = min((abs(p - a), 0, a), (abs(p - b), 1, b), (abs(p - c), 2, c))[2]
            line.append((value - (0, a, b, (a + b) // 2, nearest)[how]) & 255)
        raw, above = raw + bytes([how]) + bytes(line), row
    chunk = lambda kind, data: struct.pack(">I", len(data)) + kind + data + b"\0\0\0\0"
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", len(rows[0]) // 3, len(rows), 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def fake_fetch(coast=True):
    def fetch(url, seconds, data=None):
        if data:
            if not coast:
                raise urllib.error.URLError("busy")
            return json.dumps({"elements": [{"geometry": [{"lon": x, "lat": y} for x, y in SHORE]}]}).encode()
        z, x, y = (int(part) for part in url[:-4].split("/")[-3:])
        rows = []
        for r in range(256):
            row = bytearray()
            for c in range(256):
                lon = (x + c / 256) / 2 ** z * 360 - 180
                metres = 900 + 300 * math.sin(c / 9) * math.cos(r / 9) if 10.05 < lon < 10.3 else 5 if lon < 10.55 else -20
                row += bytes(divmod(int(metres) + 32768, 256)) + b"\0"
            rows.append(bytes(row))
        return png(rows)
    return fetch


class DrawMapTest(unittest.TestCase):
    def draw(self, spec=SPEC, coast=True):
        with mock.patch.object(draw_map, "fetch", fake_fetch(coast)):
            return draw_map.draw(spec)

    def test_reads_every_png_filter(self):
        rows = [bytes((r * 37 + i * 11 + (r * i) % 7) & 255 for i in range(30)) for r in range(10)]
        read, step = draw_map.read_png(png(rows, (0, 1, 2, 3, 4)))
        self.assertEqual(([bytes(r) for r in read], step), (rows, 3))

    def test_draws_regions_on_the_right_ground(self):
        svg, notes, preview = self.draw()
        root = ET.fromstring(svg)
        self.assertEqual(["0", "0", root.get("width"), root.get("height")], root.get("viewBox").split())
        self.assertIn("West", svg)
        self.assertNotIn("<Hills>", svg)
        self.assertIn("OpenStreetMap", svg)
        self.assertNotIn("touches", " ".join(notes))
        rows = [row.strip(".") for row in preview.splitlines()[1:] if row.strip(".")]
        for row in rows[2:-2]:
            self.assertRegex(row, r"^A+B+$")

    def test_coast_says_which_side_is_land(self):
        view = draw_map.View(SPEC["bounds"])
        land = draw_map.land_from_coast([[view.xy(p) for p in SHORE]], [[0.0] * view.w] * view.h, view)
        x, y = (int(v) for v in view.xy((10.3, 40.25)))
        self.assertEqual((land[y][x], land[y][2], land[2][x]), (1.0, 0.0, 0.0))

    def test_goes_on_without_the_coastline(self):
        svg, notes, _ = self.draw(coast=False)
        self.assertIn("The coastline did not arrive", notes[0])
        self.assertNotIn("OpenStreetMap", svg)

    def test_inland_and_route(self):
        spec = {**SPEC, "inland": True, "route": [[10.15, 40.25], [10.45, 40.25]],
                "stops": [{"name": "First", "at": [10.15, 40.25], "note": "2 nights"}, {"name": "Second", "at": [10.45, 40.25]}]}
        svg, notes, preview = self.draw(spec)
        ET.fromstring(svg)
        self.assertIn("2 nights", svg)
        self.assertNotIn(".", "".join(preview.splitlines()[1:]))

    def test_stops_quickly_without_the_internet(self):
        def fetch(url, seconds, data=None):
            if data:
                time.sleep(5)  # a coast that never comes must not hold it up
            raise urllib.error.URLError("no route to host")
        with tempfile.TemporaryDirectory() as folder:
            spec, out = Path(folder) / "spec.json", Path(folder) / "map.svg"
            spec.write_text(json.dumps(SPEC))
            began = time.monotonic()
            with mock.patch.object(draw_map, "fetch", fetch), mock.patch.object(sys, "argv", ["", str(spec), str(out)]), \
                    mock.patch("sys.stderr"), self.assertRaises(SystemExit) as stopped:
                draw_map.main()
            self.assertEqual(stopped.exception.code, 3)
            self.assertLess(time.monotonic() - began, 2)
            self.assertFalse(out.exists())

    def test_explains_a_bad_spec(self):
        for change, words in (({"bounds": [1, 2]}, "bounds"),
                              ({"regions": [{"name": "Swapped", "points": [[40.25, 10.15]]}]}, "longitude, latitude"),
                              ({"regions": []}, "regions")):
            with self.assertRaises(ValueError) as error:
                draw_map.draw({**SPEC, **change})
            self.assertIn(words, str(error.exception))


if __name__ == "__main__":
    unittest.main()
