#!/usr/bin/env python3
"""Draw a shaded relief map of a place's regions, as an SVG with real terrain under crisp labels.

    python3 draw_map.py <spec.json> <out.svg>

Downloads elevation (AWS Terrain Tiles) and coastline (OpenStreetMap) for the area, and nothing else.
Exits 3, within seconds, if the elevation cannot be reached: draw the flat map instead.
The spec is described in references/region-map.md.
"""
import base64
import hashlib
import heapq
import json
import math
import re
import socket
import struct
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request
import zlib
from concurrent.futures import ThreadPoolExecutor
from html import escape
from pathlib import Path

TILES = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{}/{}/{}.png"
COAST = "https://overpass-api.de/api/interpreter"
AGENT = {"User-Agent": "whereabouts-region-map"}
TILE_SECONDS, COAST_SECONDS, TOTAL_SECONDS = 6, 12, 25
SIZE = 1000  # the longer side of the map
GRID = 200  # the longer side of the coarse grid that regions grow on
WATER = (221, 230, 224)
OUTSIDE = (196, 194, 182)
PALETTE = ["#748c4a", "#e9c868", "#b2965c", "#c98058", "#6f9686", "#a08478", "#8c9a5e", "#d8a878"]
CREDIT = "Elevation: Mapzen Terrain Tiles. Coastline © OpenStreetMap contributors. Region edges are approximate."


class CannotDraw(Exception):
    """The map cannot be made here, so the flat one should be."""


# --- the spec -----------------------------------------------------------------------------------

def point(value, where):
    """A [longitude, latitude] pair."""
    ok = isinstance(value, list) and len(value) == 2 and all(isinstance(v, (int, float)) for v in value)
    if not ok or not (-180 <= value[0] <= 180 and -85 <= value[1] <= 85):
        raise ValueError(f"{where}: expected [longitude, latitude], got {value!r}")
    return value


def check(spec):
    bounds = spec.get("bounds")
    if not isinstance(bounds, list) or len(bounds) != 4 or not (bounds[0] < bounds[2] and bounds[1] < bounds[3]):
        raise ValueError("bounds: expected [west, south, east, north]")
    west, south, east, north = bounds
    if not spec.get("regions"):
        raise ValueError("regions: give at least one, with a name and points")
    inside = lambda p: west <= p[0] <= east and south <= p[1] <= north
    named = [(f"region {r.get('name')!r}", p) for r in spec["regions"] for p in r.get("points") or [None]]
    named += [(f"place {p.get('name')!r}", p.get("at")) for p in spec.get("places", [])]
    named += [(f"stop {p.get('name')!r}", p.get("at")) for p in spec.get("stops", [])]
    for where, at in named:
        if not inside(point(at, where)):
            raise ValueError(f"{where}: {at} is outside the bounds. Is it [longitude, latitude]?")
    for region in spec["regions"]:
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", region.get("color", "#000000")):
            raise ValueError(f"region {region['name']!r}: color must look like #748c4a")
    for at in spec.get("outside", []) + spec.get("route", []):
        point(at, "outside or route")


class View:
    """Web Mercator, scaled so that the longer side of the map is SIZE."""

    def __init__(self, bounds):
        west, south, east, north = bounds
        x0, y0, x1, y1 = self.world(west, north) + self.world(east, south)
        pad = 0.05 * max(x1 - x0, y1 - y0)
        self.x0, self.y0 = x0 - pad, max(0.0, y0 - pad)
        self.x1, self.y1 = x1 + pad, min(1.0, y1 + pad)
        self.k = SIZE / max(self.x1 - self.x0, self.y1 - self.y0)
        self.w, self.h = round((self.x1 - self.x0) * self.k), round((self.y1 - self.y0) * self.k)
        middle = math.atan(math.sinh(math.pi * (1 - (y0 + y1))))
        self.metres = 40075017 * math.cos(middle) / self.k  # per pixel

    @staticmethod
    def world(lon, lat):
        return (lon + 180) / 360, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2

    def xy(self, at):
        x, y = self.world(*at)
        return (x - self.x0) * self.k, (y - self.y0) * self.k

    def lonlat(self, x, y):
        wx, wy = self.x0 + x / self.k, self.y0 + y / self.k
        return wx * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * wy))))


# --- elevation ----------------------------------------------------------------------------------

def fetch(url, seconds, data=None):
    """Download once. A copy is kept for the day, because a route map uses the same area."""
    key = hashlib.sha256(url.encode() + (data or b"")).hexdigest()[:24]
    kept = Path(tempfile.gettempdir()) / "whereabouts-map" / key
    try:
        if time.time() - kept.stat().st_mtime < 86400:
            return kept.read_bytes()
    except OSError:
        pass
    with urllib.request.urlopen(urllib.request.Request(url, data, AGENT), timeout=seconds) as reply:
        body = reply.read()
    try:
        kept.parent.mkdir(exist_ok=True)
        part = kept.with_suffix(f".{time.monotonic_ns()}")
        part.write_bytes(body)
        part.replace(kept)
    except OSError:
        pass
    return body


def read_png(data):
    """Rows of bytes, and bytes per pixel, from an 8-bit RGB or RGBA image."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise CannotDraw("an elevation tile was not an image")
    at, packed, head = 8, b"", None
    while at < len(data):
        size, kind = struct.unpack(">I4s", data[at:at + 8])
        if kind == b"IHDR":
            head = struct.unpack(">IIBBBBB", data[at + 8:at + 21])
        elif kind == b"IDAT":
            packed += data[at + 8:at + 8 + size]
        at += size + 12
    width, height, depth, color, _, _, laced = head
    if depth != 8 or color not in (2, 6) or laced:
        raise CannotDraw("an elevation tile was in an unknown format")
    step = 3 if color == 2 else 4
    raw, span, rows = zlib.decompress(packed), width * step, []
    above = bytearray(span)
    for r in range(height):
        start = r * (span + 1)
        how, line = raw[start], bytearray(raw[start + 1:start + 1 + span])
        if how == 1:
            for i in range(step, span):
                line[i] = (line[i] + line[i - step]) & 255
        elif how == 2:
            line = bytearray([(a + b) & 255 for a, b in zip(line, above)])
        elif how == 3:
            for i in range(span):
                line[i] = (line[i] + ((line[i - step] if i >= step else 0) + above[i]) // 2) & 255
        elif how == 4:
            for i in range(span):
                a, c = (line[i - step], above[i - step]) if i >= step else (0, 0)
                b = above[i]
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(line)
        above = line
    return rows, step


def heights(view, deadline):
    """Metres above the sea for each pixel of the map, as rows."""
    zoom = max(0, min(13, round(math.log2(view.k / 256))))
    n, per = 2 ** zoom, 256 * 2 ** zoom / view.k
    left, top = view.x0 * n * 256, view.y0 * n * 256
    columns = range(int(left // 256), int((left + view.w * per + 1) // 256) + 1)
    lines = range(max(0, int(top // 256)), min(n - 1, int((top + view.h * per + 1) // 256)) + 1)
    wanted = [(tx, ty) for ty in lines for tx in columns]

    def load(tile, tries=2):
        for left_to_try in reversed(range(tries)):
            try:
                if time.monotonic() > deadline:
                    raise CannotDraw("the elevation took too long")
                return fetch(TILES.format(zoom, tile[0] % n, tile[1]), TILE_SECONDS)
            except (OSError, socket.timeout) as error:
                if not left_to_try:
                    raise CannotDraw(f"the elevation could not be downloaded ({error})")

    first = load(wanted[0], 1)  # finds out quickly when there is no internet access
    with ThreadPoolExecutor(12) as pool:
        packed = [first] + list(pool.map(load, wanted[1:]))
    tiles = {}
    for tile, data in zip(wanted, packed):
        rows, step = read_png(data)
        tiles[tile] = [[r * 256 + g + b / 256 - 32768 for r, g, b in zip(row[0::step], row[1::step], row[2::step])]
                       for row in rows]
    source = [[v for tx in columns for v in tiles[tx, ty][r]] for ty in lines for r in range(256)]
    ox, oy, wide, high = columns[0] * 256, lines[0] * 256, len(source[0]) - 2, len(source) - 2
    across = []
    for x in range(view.w):
        at = min(max(left + (x + 0.5) * per - 0.5 - ox, 0), wide)
        across.append((int(at), at - int(at)))
    out = []
    for y in range(view.h):
        at = min(max(top + (y + 0.5) * per - 0.5 - oy, 0), high)
        v = at - int(at)
        a, b = source[int(at)], source[int(at) + 1]
        mixed = [p + (q - p) * v for p, q in zip(a, b)]
        out.append([mixed[i] + (mixed[i + 1] - mixed[i]) * u for i, u in across])
    return out


def soften(rows):
    """A light 1-2-1 blur, which takes the grain off the data."""
    wide = []
    for row in rows:
        mid = [(a + 2 * b + c) / 4 for a, b, c in zip(row, row[1:], row[2:])]
        wide.append([row[0]] + mid + [row[-1]])
    out = [wide[0]]
    out += [[(a + 2 * b + c) / 4 for a, b, c in zip(*three)] for three in zip(wide, wide[1:], wide[2:])]
    return out + [wide[-1]]


# --- land and water -----------------------------------------------------------------------------

def coastline(view):
    """The coast as lines of map pixels, or None if it does not come quickly. Land is on their left."""
    west, north = view.lonlat(0, 0)
    east, south = view.lonlat(view.w, view.h)
    query = (f"[out:json][timeout:{COAST_SECONDS}][maxsize:67108864];"
             f'way["natural"="coastline"]({south:.4f},{west:.4f},{north:.4f},{east:.4f});out geom;')
    try:
        body = json.loads(fetch(COAST, COAST_SECONDS, urllib.parse.urlencode({"data": query}).encode()))
    except (OSError, ValueError):
        return None
    if "remark" in body:  # Overpass reports its own timeouts here, with a partial answer
        return None
    return [[view.xy((p["lon"], p["lat"])) for p in way["geometry"]] for way in body["elements"]]


def land_from_coast(lines, high, view):
    """How much of each pixel is land, from 0 to 1. Each crossing of the coast says which side is land."""
    sub = 2
    crossings = [[] for _ in range(view.h * sub)]
    for line in lines:
        for (xa, ya), (xb, yb) in zip(line, line[1:]):
            if ya == yb:
                continue
            low, top = min(ya, yb), max(ya, yb)
            first = max(0, math.ceil(low * sub - 0.5))
            for r in range(first, min(len(crossings), math.ceil(top * sub - 0.5))):
                x = xa + ((r + 0.5) / sub - ya) * (xb - xa) / (yb - ya)
                crossings[r].append((x, yb > ya))  # heading south, land begins to the east
    out = []
    for y in range(view.h):
        total = [0.0] * view.w
        for found in crossings[y * sub:y * sub + sub]:
            if not found:  # all land or all water
                row = high[y]
                if sum(v > 0.5 for v in row) * 2 > len(row):
                    total = [t + 1 for t in total]
                continue
            found.sort()
            on, start = not found[0][1], 0.0
            for x, begins in found + [(view.w, False)]:
                x = min(max(x, 0.0), view.w)
                if on:
                    a, b = int(start), int(x)
                    if a == b:
                        if a < view.w:
                            total[a] += x - start
                    else:
                        total[a] += a + 1 - start
                        for i in range(a + 1, b):
                            total[i] += 1
                        if b < view.w:
                            total[b] += x - b
                on, start = begins, x
        out.append([min(1.0, t / sub) for t in total])
    return out


def fill_lake(at, high, land, view):
    """Turn a named lake into water. Lakes are level in the data, so its surface is what is level with its middle."""
    cx, cy = (int(v) for v in view.xy(at))
    calm = lambda x, y: max(map(max, (r[x - 2:x + 3] for r in high[y - 2:y + 3]))) - min(map(min, (r[x - 2:x + 3] for r in high[y - 2:y + 3])))
    near = [(calm(x, y), math.hypot(x - cx, y - cy), x, y) for y in range(max(2, cy - 12), min(view.h - 2, cy + 13))
            for x in range(max(2, cx - 12), min(view.w - 2, cx + 13))]
    flat = [spot for spot in near if spot[0] < 0.6]  # a point given a little off the water still finds it
    if not flat:
        return False
    _, _, x, y = min(flat, key=lambda spot: spot[1])
    level, seen, todo = high[y][x], {(x, y)}, [(x, y)]
    limit = view.w * view.h // 20
    while todo and len(seen) <= limit:
        x, y = todo.pop()
        for i, j in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= i < view.w and 0 <= j < view.h and (i, j) not in seen and abs(high[j][i] - level) < 0.6:
                seen.add((i, j))
                todo.append((i, j))
    if not 12 <= len(seen) <= limit:
        return False
    for i, j in seen:
        land[j][i] = 0.0
    return True


# --- regions ------------------------------------------------------------------------------------

class Regions:
    """Grows each region out from its points, over ground that is like the ground it started on."""

    def __init__(self, spec, view, high, land):
        self.step = step = max(view.w, view.h) / GRID
        self.w, self.h = math.ceil(view.w / step), math.ceil(view.h / step)
        spots = [(int(min((x + 0.5) * step, view.w - 1)), int(min((y + 0.5) * step, view.h - 1)))
                 for y in range(self.h) for x in range(self.w)]
        self.land = [land[y][x] > 0.5 for x, y in spots]
        tall = self.blur([max(0.0, high[y][x]) for x, y in spots], 2)
        steep = self.blur([math.hypot(tall[min(i + 1, len(tall) - 1)] - tall[i - 1],
                                      tall[min(i + self.w, len(tall) - 1)] - tall[i - self.w])
                           for i in range(len(tall))], 2)
        rank_tall, rank_steep = self.rank(tall), self.rank(steep)
        groups = [r["points"] for r in spec["regions"]] + [spec.get("outside", [])]
        owner, best, queue = [-1] * len(spots), [math.inf] * len(spots), []
        like = []
        for k, points in enumerate(groups):
            cells = [self.nearest(view.xy(p)) for p in points]
            around = [j for c in cells for j in self.near(c) if self.land[j]] or cells
            like.append((sum(rank_tall[c] for c in around) / len(around),
                         sum(rank_steep[c] for c in around) / len(around)) if cells else (0, 0))
            for c in cells:
                best[c] = 0.0
                heapq.heappush(queue, (0.0, c, k))
        while queue:
            cost, c, k = heapq.heappop(queue)
            if owner[c] >= 0:
                continue
            owner[c] = k
            for j in self.near(c):
                if owner[j] >= 0:
                    continue
                far = 1.0 if j % self.w == c % self.w or j // self.w == c // self.w else 1.414
                strange = abs(rank_tall[j] - like[k][0]) + 0.6 * abs(rank_steep[j] - like[k][1])
                total = cost + far * (1 + 9 * strange * strange if self.land[j] else 5)
                if total < best[j]:
                    best[j] = total
                    heapq.heappush(queue, (total, j, k))
        self.count = len(groups)
        for _ in range(4):  # smooth the edges
            owner = [self.common(owner, c) for c in range(len(owner))]
        self.owner = owner

    def near(self, c):
        x, y = c % self.w, c // self.w
        return [j * self.w + i for j in range(max(0, y - 1), min(self.h, y + 2))
                for i in range(max(0, x - 1), min(self.w, x + 2)) if (i, j) != (x, y)]

    def common(self, owner, c):
        votes = [owner[j] for j in self.near(c)] + [owner[c]] * 2
        return max(votes, key=lambda k: (votes.count(k), k == owner[c]))

    def nearest(self, xy):
        """The cell at this point, or the closest one on land."""
        x, y = xy[0] / self.step, xy[1] / self.step
        cell = min(self.h - 1, int(y)) * self.w + min(self.w - 1, int(x))
        if self.land[cell]:
            return cell
        close = [(math.hypot(c % self.w + 0.5 - x, c // self.w + 0.5 - y), c) for c, on in enumerate(self.land) if on]
        return min(close)[1] if close and min(close)[0] < 6 else cell

    def rank(self, values):
        """Where each cell stands among the land, from 0 to 1, so that high islands and low plains both work."""
        order = sorted(v for v, on in zip(values, self.land) if on) or [0.0]
        marks = [order[int(q / 64 * (len(order) - 1))] for q in range(65)]
        out = []
        for v in values:
            low = sum(m < v for m in marks[::8]) * 8 - 8
            low = max(0, low)
            while low < 64 and marks[low] < v:
                low += 1
            out.append(low / 64)
        return out

    def blur(self, values, times):
        for _ in range(times):
            rows = [values[y * self.w:(y + 1) * self.w] for y in range(self.h)]
            values = [v for row in soften(rows) for v in row]
        return values

    def preview(self, names):
        """The regions as a small block of letters, for checking them without seeing the picture."""
        across = max(1, round(self.w / 44))
        rows = [[self.owner[y * self.w + x] if self.land[y * self.w + x] else None for x in range(across // 2, self.w, across)]
                for y in range(across, self.h, across * 2)]
        key = ", ".join(f"{chr(65 + k)} = {name}" for k, name in enumerate(names))
        marks = lambda k: "." if k is None else chr(65 + k) if k < len(names) else "-"
        return key + "\n" + "\n".join("".join(marks(k) for k in row) for row in rows)

    def colors(self, colors):
        """Rows of red, green, and blue on the grid, blended a little where regions meet."""
        parts = []
        for channel in range(3):
            flat = self.blur([colors[k][channel] for k in self.owner], 2)
            parts.append([flat[y * self.w:(y + 1) * self.w] for y in range(self.h)])
        return parts


# --- painting -----------------------------------------------------------------------------------

def shadow_of_coast(land, view):
    """How far each pixel is from land, up to 40, for the pale shallows and the ripples."""
    far = [[0.0 if v > 0.02 else 99.0 for v in row] for row in land]
    for ys, xs, d in ((range(view.h), range(view.w), -1), (range(view.h - 1, -1, -1), range(view.w - 1, -1, -1), 1)):
        for y in ys:
            row = far[y]
            other = far[y + d] if 0 <= y + d < view.h else None
            side = 99.0
            for x in xs:
                v = min(row[x], side + 1)
                if other:
                    v = min(v, other[x] + 1)
                    if x:
                        v = min(v, other[x - 1] + 1.414)
                    if x < view.w - 1:
                        v = min(v, other[x + 1] + 1.414)
                row[x] = side = v
    return far


def paint(view, high, land, regions, colors):
    """The picture as PNG rows: each region's color, lit from the northwest."""
    slopes = sorted(math.hypot(high[y][x + 1] - high[y][x - 1], high[y + 1][x] - high[y - 1][x])
                    for y in range(2, view.h - 2, 7) for x in range(2, view.w - 2, 7) if land[y][x] > 0.5) or [0]
    usual = slopes[int(len(slopes) * 0.8)] / (2 * view.metres)
    # Steep places need little help. Gentle ones are stretched, with a limit so that plains stay calm.
    stretch = min(8.0, max(1.0, 0.62 / max(usual, 1e-6))) / (2 * view.metres)
    top = sorted(v for row in high[::9] for v in row[::9])[-3] or 1
    shore = shadow_of_coast(land, view)
    grid, step = regions.colors(colors), regions.step
    across = []
    for x in range(view.w):
        at = min(max((x + 0.5) / step - 0.5, 0), regions.w - 1.001)
        across.append((int(at), at - int(at)))
    alt = math.radians(48)
    up, flat = math.sin(alt), math.cos(alt) * math.sqrt(0.5)
    out = []
    for y in range(view.h):
        at = min(max((y + 0.5) / step - 0.5, 0), regions.h - 1.001)
        j, v = int(at), at - int(at)
        tints = []
        for part in grid:
            mixed = [a + (b - a) * v for a, b in zip(part[j], part[min(j + 1, regions.h - 1)])]
            tints.append([mixed[i] + (mixed[i + 1] - mixed[i]) * u for i, u in across])
        above, here, below = high[max(0, y - 1)], high[y], high[min(view.h - 1, y + 1)]
        line = bytearray()
        for x in range(view.w):
            on = land[y][x]
            r = g = b = 0.0
            if on > 0:
                dx = (here[min(x + 1, view.w - 1)] - here[max(x - 1, 0)]) * stretch
                dy = (below[x] - above[x]) * stretch
                light = (up + flat * (dx + dy)) / math.sqrt(1 + dx * dx + dy * dy) / up
                light = 0.42 + 0.58 * min(1.32, max(0.32, light))
                glow = 14 * max(0.0, here[x]) / top
                r, g, b = tints[0][x] * light + glow, tints[1][x] * light + glow, tints[2][x] * light + glow
            if on < 1:
                d = shore[y][x]
                pale = 10 * max(0.0, 1 - d / 14) - (7 if 4.4 < d < 5.6 else 5 if 9.4 < d < 10.6 else 3 if 16.4 < d < 17.6 else 0)
                r, g, b = (c * on + (w + pale) * (1 - on) for c, w in zip((r, g, b), WATER))
            # Steps of 3 cannot be seen, and make the file about a third smaller.
            line += bytes((min(255, int(r / 3 + 0.5) * 3), min(255, int(g / 3 + 0.5) * 3), min(255, int(b / 3 + 0.5) * 3)))
        out.append(line)
    return out


def write_png(rows, width):
    packed, above = bytearray(), bytes(width * 3)
    for row in rows:  # each row as its difference from the one above, which packs well
        packed.append(2)
        packed += bytes([(a - b) & 255 for a, b in zip(row, above)])
        above = row
    chunk = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    head = struct.pack(">IIBBBBB", width, len(rows), 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(bytes(packed), 9)) + chunk(b"IEND", b"")


# --- labels -------------------------------------------------------------------------------------

def text_width(text, size):
    return sum(0.3 if c in "iljtfrI.,' " else 0.86 if c in "mwMW" else 1.0 if ord(c) > 0x2E80 else 0.6 for c in text) * size


def discs(x, y, width, size, angle=0.0):
    """A label as a row of circles, which makes it easy to see whether two labels touch."""
    r, turn = size * 0.62, math.radians(angle)
    count = max(2, math.ceil(width / r))
    along = [(i / (count - 1) - 0.5) * max(0, width - r) for i in range(count)]
    return [(x + a * math.cos(turn), y + a * math.sin(turn), r) for a in along]


def touching(a, b):
    return sum(math.hypot(p[0] - q[0], p[1] - q[1]) < p[2] + q[2] for p in a for q in b)


class Labels:
    def __init__(self, view, land, regions):
        self.view, self.land, self.regions = view, land, regions
        self.taken, self.back, self.front, self.notes = [], [], [], []

    def outside(self, shape):
        return sum(not (r < x < self.view.w - r and r < y < self.view.h - r) for x, y, r in shape)

    def region(self, k, name):
        grid = self.regions
        cells = [c for c, o in enumerate(grid.owner) if o == k and grid.land[c]]
        share = len(cells) / max(1, sum(grid.land))
        if not cells:
            self.notes.append(f"{name}: no land. Check its points.")
            return share
        xs, ys = [c % grid.w for c in cells], [c // grid.w for c in cells]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        sxx, syy = sum((x - mx) ** 2 for x in xs), sum((y - my) ** 2 for y in ys)
        sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        lean = math.degrees(0.5 * math.atan2(2 * sxy, sxx - syy))
        lean = max(-58, min(58, lean))
        inside, best = set(cells), None
        words = name.split()
        halves = [[name]]
        if len(words) > 1:  # or on two lines, split as evenly as it goes
            halves.append(min(([" ".join(words[:i]), " ".join(words[i:])] for i in range(1, len(words))), key=lambda two: max(map(len, two))))
        for size in (27, 22, 18):
            for lines in halves:
                width, tall = max(text_width(t, size) for t in lines), size * 1.1
                for angle in {0.0, lean, lean / 2}:
                    turn = math.radians(angle)
                    for c in cells[::max(1, len(cells) // 110)]:
                        x, y = (c % grid.w + 0.5) * grid.step, (c // grid.w + 0.5) * grid.step
                        shape = []
                        for i in range(len(lines)):
                            off = (i - (len(lines) - 1) / 2) * tall
                            shape += discs(x - off * math.sin(turn), y + off * math.cos(turn), width, size, angle)
                        clash = sum(touching(shape, t) for t in self.taken)
                        fit = sum(int(q / grid.step) * grid.w + int(p / grid.step) in inside for p, q, _ in shape) / len(shape)
                        away = math.hypot(c % grid.w - mx, c // grid.w - my) / GRID
                        score = 10 * fit - 3 * clash - 4 * away - self.outside(shape) + size / 12 - (len(lines) - 1) * 0.6 - abs(angle) / 90
                        if best is None or score > best[0]:
                            best = score, x, y, size, lines, angle, shape, clash
        _, x, y, size, lines, angle, shape, clash = best
        self.taken.append(shape)
        if clash:
            self.notes.append(f"{name}: its label touches another.")
        rows = "".join(f'<tspan x="{x:.0f}" y="{y + (i - (len(lines) - 1) / 2) * size * 1.1 + size * 0.34:.0f}">{escape(t)}</tspan>'
                       for i, t in enumerate(lines))
        self.back.append(f'<text class="r" font-size="{size}" transform="rotate({angle:.0f} {x:.0f} {y:.0f})">{rows}</text>')
        return share

    def place(self, name, xy, kind, note="", number=None):
        x, y = xy
        size = 21 if number else 17
        mark = 16 if number else 7
        width = max(text_width(name, size), text_width(note, 16)) * 1.05
        best = None
        for turn in ((1, 0), (-1, 0), (0, -1), (0, 1), (0.75, -0.8), (-0.75, -0.8), (0.75, 0.8), (-0.75, 0.8)):
            if kind == "lake":
                turn = (0, 0) if turn == (0, 1) else turn
            for reach in (1, 1.9):
                cx = x + turn[0] * (width / 2 + mark * reach)
                cy = y + turn[1] * (size * 0.75 + mark * reach) - (9 if note else 0)
                shape = discs(cx, cy, width, size) + (discs(cx, cy + 20, width, 16) if note else [])
                clash = sum(touching(shape, t) for t in self.taken)
                score = 4 * clash + 6 * self.outside(shape) + 2 * (reach - 1) + (0.4 if turn[0] < 0 else 0.8 if turn[1] else 0)
                if best is None or score < best[0]:
                    best = score, cx, cy, shape, clash
        _, cx, cy, shape, clash = best
        self.taken.append(shape)
        if clash:
            self.notes.append(f"{name}: its label touches another. Leave out a place nearby.")
        self.front.append(f'<text class="{"s" if number else "l" if kind == "lake" else "t"}" font-size="{size}" x="{cx:.0f}" y="{cy + size * 0.35:.0f}">{escape(name)}</text>')
        if note:
            self.front.append(f'<text class="t" font-size="16" x="{cx:.0f}" y="{cy + 26:.0f}">{escape(note)}</text>')

    def marker(self, xy, kind, number=None):
        x, y = xy
        self.taken.append([(x, y, 17 if number else 6)])
        if number:
            self.front.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="16" fill="#19451a" stroke="#fff" stroke-width="3"/>'
                              f'<text x="{x:.1f}" y="{y + 6:.1f}" font-size="17" font-weight="700" fill="#fff" text-anchor="middle">{number}</text>')
        elif kind == "peak":
            self.front.append(f'<path d="M{x - 7:.1f} {y + 5:.1f}l7 -12 7 12z" class="m"/>')
        elif kind != "lake":
            self.front.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.2" class="m"/>')


STYLE = """text{font-family:-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;text-anchor:middle;paint-order:stroke;stroke-linejoin:round}
.r{font-weight:700;fill:#fff;stroke:#24352c;stroke-opacity:.62;stroke-width:4.5px;letter-spacing:.02em}
.t{font-weight:600;fill:#1c2a22;stroke:#fff;stroke-opacity:.85;stroke-width:4px}
.l{font-weight:600;font-style:italic;fill:#24515e;stroke:#fff;stroke-opacity:.85;stroke-width:4px}
.s{font-weight:700;fill:#1c2a22;stroke:#fff;stroke-opacity:.9;stroke-width:5px}
.m{fill:#fff;stroke:#24352c;stroke-width:2}
.c{font-size:11px;fill:#3c4a42;stroke:#fff;stroke-opacity:.6;stroke-width:3px;text-anchor:end}"""


def draw(spec):
    """The SVG, notes on anything worth a second look, and a preview in letters."""
    check(spec)
    view = View(spec["bounds"])
    deadline = time.monotonic() + TOTAL_SECONDS
    # The coast comes from a busy public server. It gets its few seconds, and is then left behind.
    coast, wait_until = [], time.monotonic() + COAST_SECONDS
    asking = threading.Thread(target=lambda: coast.append(coastline(view)), daemon=True)
    if not spec.get("inland"):
        asking.start()
    high = soften(heights(view, deadline))
    if asking.ident:
        asking.join(max(0, wait_until - time.monotonic()))
    lines = coast[0] if coast else None
    notes = []
    if spec.get("inland"):
        land = [[1.0] * view.w for _ in high]
    elif lines:
        land = land_from_coast(lines, high, view)
    else:
        if lines is None:
            notes.append("The coastline did not arrive, so the shore is drawn from elevation, and is rougher.")
        land = [[min(1.0, max(0.0, v)) for v in row] for row in high]
    for p in spec.get("places", []):
        if p.get("kind") == "lake" and not fill_lake(p["at"], high, land, view):
            notes.append(f"{p['name']}: its shore could not be found, so only its name is shown.")
    regions = Regions(spec, view, high, land)
    colors = [r.get("color") or PALETTE[i % len(PALETTE)] for i, r in enumerate(spec["regions"])]
    colors = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in colors] + [OUTSIDE]
    picture = base64.b64encode(write_png(paint(view, high, land, regions, colors), view.w)).decode()

    labels = Labels(view, land, regions)
    stops, places = spec.get("stops", []), spec.get("places", [])
    credit = CREDIT if lines else CREDIT.replace("Coastline © OpenStreetMap contributors. ", "")
    labels.taken.append(discs(view.w - 12 - text_width(credit, 10) / 2, view.h - 10, text_width(credit, 10), 11))
    for i, s in enumerate(stops):
        labels.marker(view.xy(s["at"]), "stop", i + 1)
    for p in places:
        labels.marker(view.xy(p["at"]), p.get("kind"))
    for i, s in enumerate(stops):
        labels.place(s["name"], view.xy(s["at"]), "stop", s.get("note", ""), i + 1)
    if not stops:
        for k, region in enumerate(spec["regions"]):
            share = labels.region(k, region["name"])
            notes.append(f"{region['name']}: {share:.0%} of the land.")
    for p in places:
        labels.place(p["name"], view.xy(p["at"]), p.get("kind"))
    route = ""
    if len(spec.get("route", [])) > 1:
        d = "M" + "L".join("%.1f %.1f" % view.xy(p) for p in spec["route"])
        route = (f'<path d="{d}" fill="none" stroke="#fff" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"/>'
                 f'<path d="{d}" fill="none" stroke="#c4501b" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round"/>')
    title = escape(spec.get("title") or "Map of the regions")
    names = escape(", ".join(r["name"] for r in spec["regions"]))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{view.w}" height="{view.h}" viewBox="0 0 {view.w} {view.h}" role="img" aria-labelledby="t d">'
           f'<title id="t">{title}</title><desc id="d">Shaded relief map showing {names}.</desc><style>{STYLE}</style>'
           f'<image width="{view.w}" height="{view.h}" href="data:image/png;base64,{picture}"/>'
           f'{route}{"".join(labels.back)}{"".join(labels.front)}'
           f'<text class="c" x="{view.w - 10}" y="{view.h - 9}">{credit}</text></svg>\n')
    return svg, notes + labels.notes, regions.preview([r["name"] for r in spec["regions"]])


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    began = time.monotonic()
    try:
        svg, notes, preview = draw(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
    except (ValueError, KeyError, TypeError) as error:
        print(f"The spec needs a fix. {error}", file=sys.stderr)
        sys.exit(1)
    except CannotDraw as reason:
        print(f"No terrain map: {reason}. Draw the flat map instead, and do not try again.", file=sys.stderr)
        sys.exit(3)
    Path(sys.argv[2]).write_text(svg, encoding="utf-8")
    print(f"wrote {sys.argv[2]} in {time.monotonic() - began:.0f} seconds ({len(svg) // 1024} KB)")
    for note in notes:
        print(f"- {note}")
    print(preview)


if __name__ == "__main__":
    main()
