#!/usr/bin/env python3
"""Write a page of photo cards for the options a traveler is choosing between.

    python3 build_gallery.py <trip folder>                      stops.html
    python3 build_gallery.py <trip folder> --lodging <stop id>  lodging-<stop id>.html
    python3 build_gallery.py <trip folder> --things <stop id>   things-to-do-<stop id>.html

The first shows stops with the status idea or shortlisted, grouped by region. The others
show one stop's places that are not skipped. Photos saved in the trip folder are placed
inside the page, so it can be moved or published as one file.
"""
import argparse
import base64
import mimetypes
import re
from pathlib import Path

import check_trip
from build_itinerary import escape, link, map_links, split, text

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


def card(folder, record, title, lines):
    source = photo_source(folder, record["image"])
    photo = f'<img src="{escape(source)}" alt="{escape(record["name"])}">' if source else ""
    credit = f'<p class="meta">Photo: {text(record["image_credit"])}</p>' if photo and record["image_credit"] else ""
    links = map_links(record)
    return (f'<article class="card">{photo}<div><h3>{title}</h3>' + "".join(lines)
            + (f'<p class="meta">{links}</p>' if links else "") + credit + "</div></article>")


def stop_card(folder, stop):
    return card(folder, stop, text(stop["name"]), [f'<p>{text(stop["purpose"])}</p>'])


def place_card(folder, place):
    currency = check_trip.budget_settings(folder).get("currency", "")
    details = [check_trip.cost_text(place, currency), place["cost_notes"], place["rating"], place["effort"],
               f"{place['duration_min']} min" if place["duration_min"] else ""]
    details = " · ".join(filter(None, details))
    lines = [f'<p>{text(place["about"])}</p>' if place["about"] else "",
             f'<p class="meta">{text(details)}</p>' if details else ""]
    return card(folder, place, link(place["link"], place["name"]), lines)


def write(folder, name, title, groups, make_card):
    body = "".join((f"<h2>{text(group)}</h2>" if group else "")
                   + '<div class="cards">' + "".join(make_card(folder, r) for r in records) + "</div>"
                   for group, records in groups.items())
    page = ('<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>{text(title)}</title><style>{CSS}</style></head><body>\n"
            f"<h1>{text(title)}</h1><p>Look through these, then answer in the conversation.</p>\n"
            + (body or "<p>Nothing to choose from yet.</p>") + "\n</body></html>\n")
    out = folder / name
    out.write_text(page, encoding="utf-8")
    return out


def build(folder, lodging="", things=""):
    folder = Path(folder)
    tables, _ = check_trip.load(folder)
    groups = {}
    if not (lodging or things):
        for stop in tables["stops"]:
            if stop["status"] in ("idea", "shortlisted"):
                groups.setdefault(stop["region"], []).append(stop)
        return write(folder, "stops.html", "Stops to choose from", groups, stop_card)
    stop = next((s for s in tables["stops"] if s["id"] == (lodging or things)), None)
    if stop is None:
        raise ValueError(f"no stop with the id {lodging or things}")
    for place in tables["places"]:
        is_lodging = place["category"] == "lodging"
        if stop["id"] in split(place["stop_ids"]) and place["status"] != "skipped" \
                and is_lodging == bool(lodging):
            groups.setdefault("" if lodging else place["category"].capitalize(), []).append(place)
    if lodging:
        return write(folder, f"lodging-{stop['id']}.html", f"Places to stay in {stop['name']}",
                     groups, place_card)
    return write(folder, f"things-to-do-{stop['id']}.html", f"Things to do in {stop['name']}",
                 groups, place_card)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder")
    which = parser.add_mutually_exclusive_group()
    which.add_argument("--lodging", default="", metavar="STOP")
    which.add_argument("--things", default="", metavar="STOP")
    args = parser.parse_args(argv)
    if not Path(args.folder).is_dir():
        parser.error(f"not a folder: {args.folder}")
    try:
        print(f"wrote {build(args.folder, args.lodging, args.things)}")
    except ValueError as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
