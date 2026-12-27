#!/usr/bin/env python3
"""Write stops.html, a page of photo cards for the stops a traveler is choosing between.

    python3 build_gallery.py <trip folder>

Shows stops with the status idea or shortlisted, grouped by region. Photos saved in the
trip folder are placed inside the page, so it can be moved or published as one file.
"""
import argparse
import base64
import mimetypes
import re
from pathlib import Path

import check_trip
from build_itinerary import escape, map_links, text

CSS = """
body{font:16px/1.5 system-ui,sans-serif;max-width:70rem;margin:0 auto;padding:1rem;color:#1d1d1d;background:#fff}
h1,h2,h3{line-height:1.2}h2{margin-top:2rem}h3{margin:0 0 .3rem}a{color:#0b57a4}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,18rem),1fr));gap:1rem}
.card{border:1px solid #ddd;border-radius:.6rem;overflow:hidden}.card div{padding:.8rem 1rem}
.card img{display:block;width:100%;aspect-ratio:3/2;object-fit:cover}
.card p{margin:0 0 .5rem}.meta{color:#555;font-size:.85rem}
"""


def photo_source(folder, value):
    """Return an address for the photo, with a file in the trip folder placed inline."""
    if re.match(r"https?://", value):
        return value
    kind = mimetypes.guess_type(value)[0] or ""
    path = (folder / value).resolve()
    if not value or not kind.startswith("image/") or not path.is_relative_to(folder.resolve()) \
            or not path.is_file():
        return ""
    return f"data:{kind};base64,{base64.b64encode(path.read_bytes()).decode()}"


def card(folder, stop):
    source = photo_source(folder, stop["image"])
    photo = f'<img src="{escape(source)}" alt="{escape(stop["name"])}">' if source else ""
    credit = f'<p class="meta">Photo: {text(stop["image_credit"])}</p>' if photo and stop["image_credit"] else ""
    links = map_links(stop)
    return (f'<article class="card">{photo}<div><h3>{text(stop["name"])}</h3>'
            f'<p>{text(stop["purpose"])}</p>'
            + (f'<p class="meta">{links}</p>' if links else "") + credit + "</div></article>")


def build(folder):
    folder = Path(folder)
    tables, _ = check_trip.load(folder)
    regions = {}
    for stop in tables["stops"]:
        if stop["status"] in ("idea", "shortlisted"):
            regions.setdefault(stop["region"], []).append(stop)
    body = "".join((f"<h2>{text(region)}</h2>" if region else "")
                   + '<div class="cards">' + "".join(card(folder, s) for s in stops) + "</div>"
                   for region, stops in regions.items())
    page = ('<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>Stops to choose from</title><style>{CSS}</style></head><body>\n"
            "<h1>Stops to choose from</h1><p>Look through these, then answer in the conversation.</p>\n"
            + (body or "<p>No stops to choose from yet.</p>") + "\n</body></html>\n")
    out = folder / "stops.html"
    out.write_text(page, encoding="utf-8")
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder")
    args = parser.parse_args(argv)
    if not Path(args.folder).is_dir():
        parser.error(f"not a folder: {args.folder}")
    print(f"wrote {build(args.folder)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
