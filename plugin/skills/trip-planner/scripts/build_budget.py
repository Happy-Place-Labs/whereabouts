#!/usr/bin/env python3
"""Build <trip-folder>/budget.html from the records. The page is private to the traveler.

    python3 build_budget.py <trip-folder>

The total counts places that are planned, booked, or done, plus the daily allowance for
each night. The settings come from the Budget section of trip.md.
"""
import argparse
from datetime import date
from pathlib import Path

import check_trip
from build_itinerary import CSS, link, text
from check_trip import amount, money, parse_date, split

COUNTED = ("planned", "booked", "done")


def summarize(folder):
    """Add up the trip. A place with several stops counts once, under the first one."""
    tables, _ = check_trip.load(folder)
    settings = check_trip.budget_settings(folder)
    stops = [s for s in tables["stops"] if s["status"] in COUNTED]
    nights = 0
    for stop in stops:
        arrive, depart = parse_date(stop["arrive"]), parse_date(stop["depart"])
        if arrive and depart and depart > arrive:
            nights += (depart - arrive).days
    allowance = (amount(settings.get("daily allowance")) or 0) * nights

    names = {s["id"]: s["name"] for s in stops}
    result = {"settings": settings, "nights": nights, "allowance": allowance, "names": names,
              "total": allowance, "low": allowance, "high": allowance, "booked": 0, "unpriced": 0,
              "stops": {}, "categories": {}, "places": []}
    for place in tables["places"]:
        if place["status"] not in COUNTED:
            continue
        stop_id = next((i for i in split(place["stop_ids"]) if i in names), "")
        result["places"].append((stop_id, place))
        cost = amount(place["cost"])
        if cost is None:
            result["unpriced"] += 1
            continue
        low, high = amount(place["cost_low"]), amount(place["cost_high"])
        result["total"] += cost
        result["low"] += cost if low is None else low
        result["high"] += cost if high is None else high
        if place["status"] in ("booked", "done"):
            result["booked"] += cost
        for group, key in (("stops", stop_id), ("categories", place["category"])):
            result[group][key] = result[group].get(key, 0) + cost
    return result


def table(headings, rows):
    head = "".join(f"<th>{text(h)}</th>" for h in headings)
    body = "".join("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows)
    return f"<table><tr>{head}</tr>{body}</table>"


def overview(totals):
    settings, total = totals["settings"], totals["total"]
    currency = settings.get("currency", "")
    estimate = money(total, currency)
    if totals["low"] != totals["high"]:
        estimate += f" (likely {money(totals['low'])} to {money(totals['high'])})"
    rows = [("Estimated total", estimate),
            ("Booked or done", money(totals["booked"], currency)),
            ("Still to book or pay", money(total - totals["booked"] - totals["allowance"], currency))]
    if totals["allowance"]:
        rows.append((f"Daily allowance, {totals['nights']} nights", money(totals["allowance"], currency)))
    target = amount(settings.get("target"))
    if target is not None:
        limit = settings.get("limit", "")
        rows.append(("Target", money(target, currency) + (f", {limit}" if limit else "")))
        if total > target:
            rows.append(("Against target", f"{money(total - target, currency)} over"))
        else:
            left = f"{money(target - total, currency)} left"
            if totals["high"] > target:
                left += ", but the high end goes over"
            rows.append(("Against target", left))
    return table(("", ""), [(text(name), f"<strong>{text(value)}</strong>") for name, value in rows])


def build(folder, today=None):
    folder = Path(folder)
    totals = summarize(folder)
    currency = totals["settings"].get("currency", "")
    body = ["<h1>Budget</h1>",
            f'<p class="meta">As of {(today or date.today()).isoformat()}. Private to you. '
            "Estimates, not quotes.</p>", overview(totals)]
    if totals["unpriced"]:
        body.append(f"<p>{totals['unpriced']} planned item(s) have no cost yet, "
                    "so the total is short by that much.</p>")
    if not totals["allowance"]:
        body.append("<p>No daily allowance is set, so everyday meals and local rides are not included.</p>")
    if totals["settings"].get("rate"):
        body.append(f'<p class="meta">Exchange rate: {text(totals["settings"]["rate"])}</p>')

    names = totals["names"] | {"": "Not tied to a stop"}
    by_stop = [(text(names[i]), text(money(totals["stops"][i], currency)))
               for i in names if i in totals["stops"]]
    if by_stop:
        body.append("<h2>By stop</h2>" + table(("Stop", "Cost"), by_stop))
    by_category = [(text(c.capitalize()), text(money(totals["categories"][c], currency)))
                   for c in check_trip.CATEGORIES if c in totals["categories"]]
    if by_category:
        body.append("<h2>By category</h2>" + table(("Category", "Cost"), by_category))
    items = [(link(p["link"], p["name"]) + f'<div class="meta">{text(p["cost_notes"])}</div>',
              text(p["status"]), text(check_trip.cost_text(p, currency) or "not known"))
             for _, p in sorted(totals["places"], key=lambda pair: list(names).index(pair[0]))]
    if items:
        body.append("<h2>What is counted</h2>" + table(("Item", "Status", "Cost"), items))

    page = ('<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>Budget</title><style>{CSS}</style></head><body>\n"
            + "\n".join(body) + "\n</body></html>\n")
    out = folder / "budget.html"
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
