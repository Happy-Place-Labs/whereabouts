#!/usr/bin/env python3
"""Build <trip-folder>/itinerary.html from the records.

    python3 build_itinerary.py <trip-folder> [--include-private]

Needs, notes, and items to confirm stay out unless --include-private is given.
"""
import argparse
import re
import sys
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import quote

import check_trip
from check_trip import parse_date, split

CSS = """
body{font:16px/1.5 system-ui,sans-serif;max-width:44rem;margin:0 auto;padding:1rem;color:#1d1d1d}
h1{line-height:1.2}h2{border-top:2px solid #ddd;padding-top:1rem;margin-top:2rem}
table{border-collapse:collapse;width:100%}td,th{text-align:left;padding:.3rem;border-bottom:1px solid #ddd}
img{max-width:100%;border-radius:.4rem}
.meta{color:#555;font-size:.9rem}a{color:#0b57a4}
@media print{body{max-width:none;padding:0}h2{break-after:avoid}li{break-inside:avoid}}
"""


def text(value):
    return escape(value or "")


def day_label(value):
    day = parse_date(value)
    return f"{day:%a} {day.day} {day:%b}" if day else value


def stop_dates(stop):
    days = [day_label(d) for d in (stop["arrive"], stop["depart"]) if d]
    return " to ".join(days) or "dates open"


def link(url, label):
    if not re.match(r"https?://", url or ""):
        return text(label)
    return f'<a href="{escape(url)}">{text(label)}</a>'


def picture(row):
    """A web address, or a file inside the trip folder."""
    source = row["image"]
    if not re.match(r"https?://", source) and not re.fullmatch(r"[\w][\w./ -]*", source):
        return ""
    credit = f'<div class="meta">{text(row["image_credit"])}</div>' if row["image_credit"] else ""
    return f'<img src="{escape(source)}" alt="{escape(row["name"])}">{credit}'


def coords(row):
    return f"{row['lat']},{row['lng']}" if row["lat"] and row["lng"] else ""


def map_links(row):
    point = coords(row)
    if not point:
        return ""
    google = f"https://www.google.com/maps/search/?api=1&query={quote(point, safe=',')}"
    apple = f"https://maps.apple.com/?ll={quote(point, safe=',')}&q={quote(row['name'], safe='')}"
    return f"{link(google, 'Google Maps')} · {link(apple, 'Apple Maps')}"


def route_link(places):
    points = [coords(p) for p in places if coords(p)]
    if len(points) < 2:
        return ""
    url = (f"https://www.google.com/maps/dir/?api=1&origin={points[0]}"
           f"&destination={points[-1]}&travelmode=driving")
    if points[1:-1]:
        url += "&waypoints=" + "%7C".join(points[1:-1])
    return link(url, "Route for the day")


def place_item(place, private):
    details = [place["effort"], f"{place['duration_min']} min" if place["duration_min"] else "",
               place["status"] if place["status"] in ("booked", "done") else "",
               f"checked {place['checked_on']}" if place["checked_on"] else ""]
    photo = picture(place)
    lead = f"<strong>{text(place['start_time'])}</strong> " if place["start_time"] else ""
    lines = [lead + link(place["link"], place["name"])]
    meta = " · ".join(filter(None, [text(" · ".join(filter(None, details))), map_links(place)]))
    if place["about"]:
        lines.append(f"<div>{text(place['about'])}</div>")
    cost = " · ".join(filter(None, [place["price"], place["rating"]]))
    if cost:
        lines.append(f'<div class="meta">{text(cost)}</div>')
    if meta:
        lines.append(f'<div class="meta">{meta}</div>')
    if photo:
        lines.append(photo)
    if private and place["to_confirm"]:
        lines.append(f"<div>To confirm: {text(place['to_confirm'])}</div>")
    if private and place["notes"]:
        lines.append(f"<div>{text(place['notes'])}</div>")
    return f"<li>{''.join(lines)}</li>"


def day_order(place):
    order = place["day_order"]
    return (place["date"], int(order) if order.isdigit() else 999, place["start_time"])


def section(title, items, level="h3"):
    return f"<{level}>{text(title)}</{level}><ul>{''.join(items)}</ul>" if items else ""


# what the undated places are called, by how structured the stop is
MENU_TITLES = {"anchored": "If you feel like it", "scheduled": "Spare options"}


def next_stop(stop):
    """One place a spontaneous traveler might go next."""
    lines = [f"<strong>{text(stop['name'])}</strong>", picture(stop)]
    for value in (stop["getting_there"], stop["purpose"]):
        if value:
            lines.append(f"<div>{text(value)}</div>")
    return f"<li>{''.join(lines)}</li>"


def stop_section(stop, tables, private):
    places = {p["id"]: p for p in tables["places"]}
    here = [p for p in tables["places"]
            if stop["id"] in split(p["stop_ids"]) and p["status"] != "skipped"
            and p["id"] != stop["lodging_id"]]
    rooms = [p for p in here if p["category"] == "lodging"]
    here = [p for p in here if p["category"] != "lodging"]
    out = [f'<h2 id="{escape(stop["id"])}">{text(stop["name"])}</h2>',
           f'<p class="meta">{text(stop_dates(stop))}'
           f' · {text(stop["firmness"] or "open")}</p>']
    out.append(picture(stop))
    if stop["purpose"]:
        out.append(f"<p>{text(stop['purpose'])}</p>")
    lodging = places.get(stop["lodging_id"])
    if lodging:
        out.append(section("Lodging", [place_item(lodging, private)]))
    else:
        out.append("<p><strong>Lodging:</strong> not chosen yet.</p>")
        out.append(section("Places to stay to choose from", [place_item(p, private) for p in rooms]))

    thread_ids = {t for p in here for t in split(p["thread_ids"])}
    out.append(section("Threads here", [
        f"<li><strong>{text(t['title'].rstrip('.?!'))}.</strong> {text(t['question'])}</li>"
        for t in tables["threads"] if t["id"] in thread_ids and t["status"] != "paused"]))

    fixed = sorted((p for p in here if p["date"]), key=day_order)
    if stop["firmness"] == "scheduled":
        for day in sorted({p["date"] for p in fixed}):
            todays = [p for p in fixed if p["date"] == day]
            out.append(section(day_label(day), [place_item(p, private) for p in todays]))
            route = route_link(([lodging] if lodging else []) + todays)
            if route:
                out.append(f"<p>{route}</p>")
    else:
        out.append(section("Fixed plans", [
            f"<li>{text(day_label(p['date']))}<ul>{place_item(p, private)}</ul></li>"
            for p in fixed]))

    menu = sorted((p for p in here if not p["date"]),
                  key=lambda p: p["status"] not in ("planned", "booked"))
    if menu:
        out.append(f"<h3>{MENU_TITLES.get(stop['firmness'], 'Things to do')}</h3>")
    for effort, title in (("easy", "Easy"), ("moderate", "Moderate"),
                          ("strenuous", "Strenuous"), ("", "Other options")):
        out.append(section(title, [place_item(p, private) for p in menu if p["effort"] == effort], "h4"))

    out.append(section("To read, watch, or hear", [
        f"<li>{link(m['link'], m['title'])}, {text(m['creator'])}. {text(m['why'])}</li>"
        for m in tables["media"]
        if stop["id"] in split(m["stop_ids"]) and m["status"] != "skipped"]))
    return "".join(out)


def md_section(markdown, heading):
    match = re.search(rf"^## {re.escape(heading)}[ \t]*\n(.*?)(?=^## |\Z)", markdown, re.M | re.S)
    return match.group(1).strip() if match else ""


def still_to_decide(stops, places):
    """List what is missing for each stop that is in the plan."""
    items = []
    for stop in stops:
        if stop["status"] not in ("planned", "booked"):
            continue
        if not stop["lodging_id"]:
            items.append(f"Where to stay in {stop['name']}")
        if not any(stop["id"] in split(p["stop_ids"]) and p["category"] != "lodging"
                   and p["status"] in ("shortlisted", "planned", "booked", "done") for p in places):
            items.append(f"What to do in {stop['name']}")
    return items


def build(folder, private=False, today=None):
    folder = Path(folder)
    tables, _ = check_trip.load(folder)
    profile_path = folder / "trip.md"
    profile = profile_path.read_text(encoding="utf-8") if profile_path.is_file() else ""
    title = re.search(r"^# (.+)$", profile, re.M)
    title = title.group(1) if title else folder.resolve().name
    chosen = [s for s in tables["stops"] if s["status"] != "skipped"]
    later = []
    if any(s["status"] in ("planned", "booked", "done") for s in chosen):
        # stops they liked that did not fit the route
        chosen = [s for s in chosen if s["status"] != "shortlisted" or s["arrive"]]
        later = [s for s in chosen if s["status"] == "idea" and not s["arrive"]]
        chosen = [s for s in chosen if s not in later]
    stops = sorted(chosen,
                   key=lambda s: (not s["arrive"], s["arrive"], int(s["order"]) if s["order"].isdigit() else 999))
    places = {p["id"]: p for p in tables["places"]}

    body = [f"<h1>{text(title)}</h1>",
            f'<p class="meta">As of {(today or date.today()).isoformat()}</p>']
    body.append(section("Still to decide", [
        f"<li>{text(item)}</li>" for item in still_to_decide(stops, tables["places"])]))
    if stops:
        rows = "".join(
            f'<tr><td><a href="#{escape(s["id"])}">{text(s["name"])}</a></td>'
            f"<td>{text(stop_dates(s))}</td>"
            f"<td>{text(places.get(s['lodging_id'], {}).get('name', 'not chosen'))}</td></tr>"
            for s in stops)
        body.append(f"<table><tr><th>Stop</th><th>Dates</th><th>Lodging</th></tr>{rows}</table>")
    else:
        body.append("<p>No stops chosen yet.</p>")
    count = sum(1 for p in tables["places"] if p["to_confirm"] and p["status"] != "skipped")
    if count and not private:
        body.append(f"<p>{count} item(s) still to confirm.</p>")
    body += [stop_section(s, tables, private) for s in stops]
    body.append(section("Where next?", [next_stop(s) for s in later], "h2"))

    headings = ["Open questions"] + (["Needs (private)"] if private else [])
    for heading in headings:
        content = md_section(profile, heading)
        if content:
            items = [re.sub(r"^[-*]\s+", "", line) for line in content.splitlines() if line.strip()]
            body.append(f"<h2>{text(heading)}</h2><ul>"
                        + "".join(f"<li>{text(i)}</li>" for i in items) + "</ul>")

    page = ('<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>{text(title)}</title><style>{CSS}</style></head><body>\n"
            + "\n".join(body) + "\n</body></html>\n")
    out = folder / "itinerary.html"
    out.write_text(page, encoding="utf-8")
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder")
    parser.add_argument("--include-private", action="store_true")
    args = parser.parse_args(argv)
    if not Path(args.folder).is_dir():
        parser.error(f"not a folder: {args.folder}")
    print(f"wrote {build(args.folder, args.include_private)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
