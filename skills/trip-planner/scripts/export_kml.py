#!/usr/bin/env python3
"""Write KML files for Google My Maps to <trip-folder>/exports/.

    python3 export_kml.py <trip-folder> [--status shortlisted,planned,booked]

Without --status, every place and stop that is not skipped is exported.
Private fields (notes, to_confirm) are never written.
"""
import argparse
import sys
from pathlib import Path
from xml.sax.saxutils import escape

import check_trip
from check_trip import split

MAX_ROWS, MAX_BYTES, MAX_LAYERS = 2000, 5 * 1024 * 1024, 10

# KML colors are aabbggrr.
COLORS = {
    "lodging": "ffb0279c", "nature": "ff327d2e", "recreation": "ff009688",
    "culture": "ff2f2fd3", "food": "ff007cf5", "learning": "ffc06515",
    "wellness": "ffd4bc00", "shopping": "ff631ec2", "entertainment": "ffb73a67",
    "event": "ff2dc0fb", "transport": "ff8b7d60", "other": "ff757575", "stop": "ff000000",
}


def clean(text):
    """Escape text for XML and drop characters XML cannot hold."""
    return escape("".join(c for c in text if c in "\t\n" or ord(c) >= 32))


def point(row):
    try:
        return float(row["lat"]), float(row["lng"])
    except ValueError:
        return None


def placemark(name, style, lines, lat_lng):
    lat, lng = lat_lng
    return (f"<Placemark><name>{clean(name)}</name><styleUrl>#{style}</styleUrl>"
            f"<description>{clean(chr(10).join(l for l in lines if l))}</description>"
            f"<Point><coordinates>{lng},{lat}</coordinates></Point></Placemark>")


def document(name, marks):
    styles = "".join(
        f'<Style id="{key}"><IconStyle><color>{color}</color><Icon><href>'
        "http://maps.google.com/mapfiles/kml/paddle/wht-blank.png"
        "</href></Icon></IconStyle></Style>"
        for key, color in COLORS.items())
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<kml xmlns="http://www.opengis.net/kml/2.2"><Document>'
            f"<name>{clean(name)}</name>{styles}\n" + "\n".join(marks) + "\n</Document></kml>\n")


def place_mark(place, questions):
    lines = [f"Status: {place['status'] or 'idea'}",
             f"Date: {place['date']}" if place["date"] else "",
             *[questions[t] for t in split(place["thread_ids"]) if t in questions],
             place["link"]]
    return placemark(place["name"], place["category"] or "other", lines, point(place))


def export(folder, statuses=None):
    """Write the files. Return (paths written, messages for the traveler)."""
    tables, _ = check_trip.load(folder)

    def wanted(row):
        status = row["status"] or "idea"
        return status in statuses if statuses else status != "skipped"

    questions = {t["id"]: t["question"] for t in tables["threads"]}
    stops = sorted((s for s in tables["stops"] if wanted(s)),
                   key=lambda s: (int(s["order"]) if s["order"].isdigit() else 999, s["arrive"]))
    places = [p for p in tables["places"] if wanted(p)]
    by_id = {p["id"]: p for p in tables["places"]}
    missing = [p["name"] for p in places if not point(p)]
    located = [p for p in places if point(p)]

    overview = []
    for stop in stops:
        if point(stop):
            dates = " to ".join(d for d in (stop["arrive"], stop["depart"]) if d)
            overview.append(placemark(stop["name"], "stop", [dates, stop["purpose"]], point(stop)))
        else:
            missing.append(stop["name"])
        lodging = by_id.get(stop["lodging_id"])
        if lodging and lodging["status"] != "skipped":
            if point(lodging):
                overview.append(place_mark(lodging, questions))
            elif lodging["name"] not in missing:
                missing.append(lodging["name"])

    files = [("overview", "Overview", overview)]
    stop_ids = {s["id"] for s in stops}
    for stop in stops:
        marks = [place_mark(p, questions) for p in located if stop["id"] in split(p["stop_ids"])]
        if marks:
            files.append((stop["id"], stop["name"], marks))
    every_stop = {s["id"] for s in tables["stops"]}
    loose = [place_mark(p, questions) for p in located
             if not (set(split(p["stop_ids"])) & every_stop)]
    if loose:
        files.append(("unassigned", "Not tied to a stop", loose))

    out = Path(folder) / "exports"
    out.mkdir(exist_ok=True)
    for old in out.glob("*.kml"):
        old.unlink()
    written, messages = [], []
    for stem, name, marks in files:
        # ids become file names, so anything that is not a slug is refused
        if stem in stop_ids and not check_trip.SLUG.fullmatch(stem):
            messages.append(f"Skipped stop '{name}': its id is not a lowercase slug.")
            continue
        path = out / f"{stem}.kml"
        path.write_text(document(name, marks), encoding="utf-8")
        written.append(path)
        if len(marks) > MAX_ROWS or path.stat().st_size > MAX_BYTES:
            messages.append(f"{path.name} may be too large for My Maps (2,000 rows, 5 MB).")
    if len(written) > MAX_LAYERS:
        messages.append(f"{len(written)} files, but a My Maps map holds {MAX_LAYERS} layers. "
                        "Use a second map.")
    if missing:
        messages.append("Skipped for missing coordinates: " + "; ".join(missing))
    return written, messages


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder")
    parser.add_argument("--status", help="comma-separated statuses to include")
    args = parser.parse_args(argv)
    if not Path(args.folder).is_dir():
        parser.error(f"not a folder: {args.folder}")
    statuses = {s.strip() for s in args.status.split(",")} if args.status else None
    if statuses and statuses - check_trip.RECORD_STATUS:
        parser.error("unknown status: " + ", ".join(sorted(statuses - check_trip.RECORD_STATUS)))
    written, messages = export(args.folder, statuses)
    for path in written:
        print(f"wrote {path}")
    for line in messages:
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
