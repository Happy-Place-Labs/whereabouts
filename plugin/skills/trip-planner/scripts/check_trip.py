#!/usr/bin/env python3
"""Check the records in a trip folder. Exits 1 on any error.

    python3 check_trip.py <trip-folder>
"""
import csv
import re
import sys
from datetime import date, timedelta
from pathlib import Path

# added after the first release, so older trips may not have them
OPTIONAL = {"about", "cost", "cost_low", "cost_high", "cost_notes", "rating", "region", "getting_there", "image", "image_credit"}
DOCS = ("trip.md", "brief.md", "journal.md")

COLUMNS = {
    "places": "id name category lat lng address status stop_ids thread_ids date start_time "
              "day_order duration_min effort to_confirm link source checked_on notes "
              "about cost cost_low cost_high cost_notes rating image image_credit",
    "stops": "id order name arrive depart lat lng lodging_id firmness purpose status notes "
             "region getting_there image image_credit",
    "threads": "id title about question lenses origin status encounter relation sources",
    "media": "id title creator year kind angle thread_ids place_ids stop_ids why when status "
             "link checked_on",
}
COLUMNS = {name: fields.split() for name, fields in COLUMNS.items()}


def words(text):
    return set(text.split())


# in the order the itinerary sorts them
CATEGORIES = ("lodging nature recreation culture food learning wellness shopping "
              "entertainment event transport other").split()
RECORD_STATUS = words("idea shortlisted planned booked done skipped")

# table -> column -> allowed values
ALLOWED = {
    "places": {
        "category": set(CATEGORIES),
        "status": RECORD_STATUS,
        "effort": words("easy moderate strenuous"),
    },
    "stops": {"status": RECORD_STATUS, "firmness": words("open anchored scheduled")},
    "threads": {
        "lenses": words("biophysical ecology social infrastructure threats"),
        "origin": words("brief traveler reflection"),
        "status": words("proposed active paused"),
    },
    "media": {
        "kind": words("book film series music podcast article art other"),
        "angle": words("factual creative mythic"),
        "when": words("before during after"),
        "status": words("suggested saved started finished skipped"),
    },
}

# table -> column -> table it points to
LINKS = {
    "places": {"stop_ids": "stops", "thread_ids": "threads"},
    "stops": {"lodging_id": "places"},
    "media": {"thread_ids": "threads", "place_ids": "places", "stop_ids": "stops"},
}

DATES = {"places": ("date", "checked_on"), "stops": ("arrive", "depart"), "media": ("checked_on",)}
SLUG = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
COST_COLUMNS = ("cost", "cost_low", "cost_high")
AMOUNT = re.compile(r"\d+(\.\d+)?")


def split(cell):
    return [part.strip() for part in (cell or "").split(";") if part.strip()]


def parse_date(text):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text or ""):
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


def amount(text):
    """A cost as a number, or None if it is blank or not a plain number."""
    return float(text) if AMOUNT.fullmatch(text or "") else None


def money(value, currency=""):
    number = f"{value:,.0f}" if value == round(value) else f"{value:,.2f}"
    return f"{currency} {number}".strip()


def cost_text(place, currency=""):
    """The estimate, with its range if it has one. Empty if there is no estimate."""
    cost = amount(place["cost"])
    if cost is None:
        return ""
    if cost == 0:
        return "Free"
    low, high = (amount(place[c]) for c in ("cost_low", "cost_high"))
    low, high = cost if low is None else low, cost if high is None else high
    spread = f" (likely {money(low)} to {money(high)})" if low != high else ""
    return money(cost, currency) + spread


def budget_settings(folder):
    """The "Name: value" lines under Budget in trip.md, with lowercase names."""
    path = Path(folder) / "trip.md"
    profile = path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""
    match = re.search(r"^## Budget[ \t]*\n(.*?)(?=^## |\Z)", profile, re.M | re.S)
    lines = match.group(1).splitlines() if match else []
    pairs = (line.lstrip("-* ").partition(":") for line in lines)
    return {name.strip().lower(): value.strip() for name, colon, value in pairs if colon and value.strip()}


def load(folder):
    """Return (tables, errors). A table holds one dict per row, with every column present."""
    folder = Path(folder)
    tables, errors = {}, []
    for name in DOCS:
        if not (folder / name).is_file():
            errors.append(f"missing file: {name}")
    for table, columns in COLUMNS.items():
        tables[table] = []
        path = folder / f"{table}.csv"
        if not path.is_file():
            errors.append(f"missing file: {path.name}")
            continue
        try:
            with path.open(newline="", encoding="utf-8-sig") as handle:
                reader = csv.DictReader(handle)
                missing = [c for c in columns if c not in OPTIONAL
                           and c not in (reader.fieldnames or [])]
                if missing:
                    errors.append(f"{path.name}: missing columns: {', '.join(missing)}")
                for number, row in enumerate(reader, start=2):
                    if None in row:
                        errors.append(f"{path.name} row {number}: more cells than columns")
                    record = {c: (row.get(c) or "").strip() for c in columns} | {"_row": number}
                    if table == "places":  # older trips kept this text in "price"
                        record["cost_notes"] = record["cost_notes"] or (row.get("price") or "").strip()
                    tables[table].append(record)
        except (UnicodeDecodeError, csv.Error) as problem:
            errors.append(f"{path.name}: cannot read: {problem}")
    return tables, errors


def check(folder):
    """Return (errors, warnings)."""
    tables, errors = load(folder)
    warnings = []

    ids = {}
    for table, rows in tables.items():
        seen = ids[table] = set()
        for row in rows:
            where = f"{table}.csv row {row['_row']}"
            if not SLUG.fullmatch(row["id"]):
                errors.append(f"{where}: id '{row['id']}' is not a lowercase slug")
            elif row["id"] in seen:
                errors.append(f"{where}: duplicate id '{row['id']}'")
            seen.add(row["id"])

    for table, rows in tables.items():
        for row in rows:
            where = f"{table}.csv {row['id'] or row['_row']}"
            for column, allowed in ALLOWED[table].items():
                values = split(row[column]) if column == "lenses" else [row[column]]
                for value in values:
                    if value and value not in allowed:
                        errors.append(f"{where}: {column} '{value}' is not an allowed value")
            for column, target in LINKS.get(table, {}).items():
                for value in split(row[column]):
                    if value not in ids[target]:
                        errors.append(f"{where}: {column} points to unknown id '{value}'")
            for column in DATES.get(table, ()):
                if row[column] and not parse_date(row[column]):
                    errors.append(f"{where}: {column} '{row[column]}' is not a YYYY-MM-DD date")
            if "lat" in row:
                errors.extend(check_point(where, row))
                # a flight or a levy has a cost but no pin
                pinless = row.get("category") in ("transport", "other") and row.get("cost")
                if not (row["lat"] and row["lng"]) and not pinless:
                    warnings.append(f"{where}: no coordinates")
            if table in ("places", "stops") and row["image"] and not row["image_credit"]:
                warnings.append(f"{where}: image has no credit")
            if table == "places":
                if row["start_time"] and not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d",
                                                          row["start_time"]):
                    errors.append(f"{where}: start_time '{row['start_time']}' is not HH:MM")
                for column in ("day_order", "duration_min"):
                    if row[column] and not re.fullmatch(r"\d+", row[column]):
                        errors.append(f"{where}: {column} '{row[column]}' is not a whole number")
                errors.extend(check_cost(where, row))
                if any(row[c] for c in COST_COLUMNS[1:]) and not row["cost"]:
                    warnings.append(f"{where}: has a cost range but no cost, so it is not counted")
                if row["date"] and not row["checked_on"]:
                    warnings.append(f"{where}: has a date but no checked_on")

    check_budget(folder, tables["places"], errors, warnings)
    check_stops(tables["stops"], errors, warnings)
    check_places_in_stops(tables, warnings)

    linked = {t for p in tables["places"] for t in split(p["thread_ids"])}
    for thread in tables["threads"]:
        if thread["status"] == "active" and thread["id"] not in linked:
            warnings.append(f"threads.csv {thread['id']}: active thread with no linked place")
    for item in tables["media"]:
        if not any(split(item[c]) for c in ("thread_ids", "place_ids", "stop_ids")):
            warnings.append(f"media.csv {item['id']}: not linked to a thread, place, or stop")
    return errors, warnings


def check_point(where, row):
    for column, limit in (("lat", 90), ("lng", 180)):
        if not row[column]:
            continue
        try:
            value = float(row[column])
        except ValueError:
            yield f"{where}: {column} '{row[column]}' is not a number"
            continue
        if not -limit <= value <= limit:  # also rejects nan and inf
            yield f"{where}: {column} {row[column]} is out of range"


def check_cost(where, row):
    for column in COST_COLUMNS:
        if row[column] and amount(row[column]) is None:
            yield f"{where}: {column} '{row[column]}' is not a plain number"
    low, cost, high = (amount(row[c]) for c in ("cost_low", "cost", "cost_high"))
    ordered = [value for value in (low, cost, high) if value is not None]
    if ordered != sorted(ordered):
        yield f"{where}: cost_low, cost, and cost_high are out of order"


def check_budget(folder, places, errors, warnings):
    settings = budget_settings(folder)
    for name in ("target", "daily allowance"):
        if name in settings and amount(settings[name]) is None:
            errors.append(f"trip.md: budget {name} '{settings[name]}' is not a plain number")
    if "currency" not in settings and (settings or any(p["cost"] for p in places)):
        warnings.append("trip.md: there are costs or a budget but no currency under Budget")


def check_stops(stops, errors, warnings):
    dated = []
    for stop in stops:
        arrive, depart = parse_date(stop["arrive"]), parse_date(stop["depart"])
        if stop["status"] == "skipped" or not (arrive and depart):
            continue
        if depart < arrive:
            errors.append(f"stops.csv {stop['id']}: departs before it arrives")
        else:
            dated.append((arrive, depart, stop["id"]))
    covered_until, last = None, None
    for arrive, depart, stop_id in sorted(dated):
        if covered_until and arrive < covered_until:
            warnings.append(f"stops.csv: {last} and {stop_id} overlap")
        elif covered_until and arrive > covered_until:
            night = covered_until
            while night < arrive:
                warnings.append(f"stops.csv: no stop for the night of {night}")
                night += timedelta(days=1)
        if not covered_until or depart > covered_until:
            covered_until, last = depart, stop_id


def check_places_in_stops(tables, warnings):
    stops = {s["id"]: s for s in tables["stops"]}
    for place in tables["places"]:
        day = parse_date(place["date"])
        linked = [stops[i] for i in split(place["stop_ids"]) if i in stops]
        if not day or not linked or place["status"] not in ("planned", "booked"):
            continue
        ranges = [(parse_date(s["arrive"]), parse_date(s["depart"])) for s in linked]
        ranges = [(a, d) for a, d in ranges if a and d]
        if ranges and not any(a <= day <= d for a, d in ranges):
            warnings.append(f"places.csv {place['id']}: {day} is outside its stop's dates")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1 or not Path(argv[0]).is_dir():
        print("usage: check_trip.py <trip-folder>", file=sys.stderr)
        return 2
    errors, warnings = check(argv[0])
    for line in errors:
        print(f"ERROR   {line}")
    for line in warnings:
        print(f"WARNING {line}")
    print(f"{len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
