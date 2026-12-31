import contextlib
import csv
import io
import shutil
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "plugin" / "skills" / "trip-planner" / "scripts"))
import build_budget  # noqa: E402
import build_gallery  # noqa: E402
import build_itinerary  # noqa: E402
import check_trip  # noqa: E402
import export_kml  # noqa: E402

KML = "{http://www.opengis.net/kml/2.2}"


class TripCase(unittest.TestCase):
    """Each test works on its own copy of the sample trip."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.trip = Path(temp.name) / "trip"
        shutil.copytree(ROOT / "tests" / "sample-trip", self.trip,
                        ignore=shutil.ignore_patterns("exports", "itinerary.html", "budget.html"))

    def change(self, table, row_id, **values):
        path = self.trip / f"{table}.csv"
        with path.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        next(r for r in rows if r["id"] == row_id).update(values)
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)

    def errors(self):
        return "\n".join(check_trip.check(self.trip)[0])

    def warnings(self):
        return "\n".join(check_trip.check(self.trip)[1])


class CheckTest(TripCase):
    def test_sample_is_clean(self):
        self.assertEqual(check_trip.check(self.trip), ([], []))

    def test_template_is_clean(self):
        self.assertEqual(check_trip.check(ROOT / "shared" / "trip-template"), ([], []))

    def test_errors(self):
        cases = [
            ("places", "tirta-empul", {"category": "temple"}, "not an allowed value"),
            ("places", "tirta-empul", {"thread_ids": "nope"}, "unknown id 'nope'"),
            ("places", "tirta-empul", {"lat": "91"}, "out of range"),
            ("places", "tirta-empul", {"lng": "nan"}, "out of range"),
            ("places", "tirta-empul", {"date": "4 May"}, "not a YYYY-MM-DD date"),
            ("places", "tirta-empul", {"date": "2027-02-30"}, "not a YYYY-MM-DD date"),
            ("places", "tirta-empul", {"id": "trunyan"}, "duplicate id"),
            ("places", "tirta-empul", {"id": "Tirta Empul"}, "not a lowercase slug"),
            ("stops", "ubud", {"depart": "2027-05-01"}, "departs before it arrives"),
            ("threads", "after-the-flood", {"lenses": "ecology;money"}, "'money'"),
        ]
        for table, row_id, values, expected in cases:
            with self.subTest(values=values):
                saved = (self.trip / f"{table}.csv").read_bytes()
                self.change(table, row_id, **values)
                self.assertIn(expected, self.errors())
                (self.trip / f"{table}.csv").write_bytes(saved)

    def test_missing_file_and_column(self):
        (self.trip / "journal.md").unlink()
        (self.trip / "media.csv").write_text("id,title\n")
        self.assertIn("missing file: journal.md", self.errors())
        self.assertIn("missing columns: creator", self.errors())

    def test_warnings(self):
        self.change("stops", "lake-batur", arrive="2027-05-06")
        self.change("places", "tirta-empul", date="2027-06-01", checked_on="", lat="", lng="")
        self.change("threads", "where-the-shore-went", status="active")
        self.change("places", "candidasa-shore", thread_ids="")
        self.change("media", "earth-dance", thread_ids="")
        found = self.warnings()
        for expected in ("no stop for the night of 2027-05-05", "outside its stop's dates",
                         "no checked_on", "no coordinates", "active thread with no linked place",
                         "not linked to a thread, place, or stop"):
            self.assertIn(expected, found)

    def test_overlap(self):
        self.change("stops", "lake-batur", arrive="2027-05-04")
        self.assertIn("overlap", self.warnings())

    def test_exit_code(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check_trip.main([str(self.trip)]), 0)
            (self.trip / "trip.md").unlink()
            self.assertEqual(check_trip.main([str(self.trip)]), 1)


class BudgetTest(TripCase):
    def page(self):
        return build_budget.build(self.trip).read_text(encoding="utf-8")

    def test_totals(self):
        totals = build_budget.summarize(self.trip)
        # lodging 90 + 80 + 150, and 7 nights at 60
        self.assertEqual((totals["total"], totals["low"], totals["high"]), (740, 730, 760))
        self.assertEqual(totals["allowance"], 420)
        self.assertEqual(totals["stops"]["ubud"], 90)
        self.assertEqual(totals["unpriced"], 4)
        page = self.page()
        self.assertIn("USD 740", page)
        self.assertIn("USD 160 left", page)

    def test_only_chosen_places_count(self):
        self.change("places", "sample-lodging-ubud", status="shortlisted")
        self.assertEqual(build_budget.summarize(self.trip)["total"], 650)
        self.change("places", "sample-lodging-ubud", status="booked")
        totals = build_budget.summarize(self.trip)
        self.assertEqual((totals["total"], totals["booked"]), (740, 90))

    def test_over_budget(self):
        self.change("places", "tirta-empul", cost="200")
        self.assertIn("USD 40 over", self.page())
        self.change("places", "tirta-empul", cost="150")
        self.assertIn("the high end goes over", self.page())

    def test_places_outside_shown_stops(self):
        self.change("places", "tirta-empul", cost="500", stop_ids="")
        totals = build_budget.summarize(self.trip)
        self.assertEqual(totals["stops"][""], 500)
        self.change("places", "tirta-empul", stop_ids="ubud;candidasa")
        self.assertEqual(build_budget.summarize(self.trip)["total"], 1240)

    def test_no_budget(self):
        (self.trip / "trip.md").write_text("# Trip\n", encoding="utf-8")
        page = self.page()
        self.assertNotIn("Target", page)
        self.assertNotIn(" left", page)
        self.assertIn("no currency", self.warnings())

    def test_checks(self):
        self.change("places", "tirta-empul", cost="$5")
        self.assertIn("not a plain number", self.errors())
        self.change("places", "tirta-empul", cost="5", cost_low="9")
        self.assertIn("out of order", self.errors())
        self.change("places", "tirta-empul", cost="", cost_low="9")
        self.assertIn("not counted", self.warnings())

    def test_older_trips_with_price(self):
        path = self.trip / "places.csv"
        path.write_text("id,name,category,lat,lng,address,status,stop_ids,thread_ids,date,start_time,"
                        "day_order,duration_min,effort,to_confirm,link,source,checked_on,notes,price\n"
                        "inn,Inn,lodging,,,,planned,ubud,,,,,,,,,,,,$42 a night\n", encoding="utf-8")
        self.assertEqual(check_trip.load(self.trip)[0]["places"][0]["cost_notes"], "$42 a night")

    def test_itinerary_shows_costs_but_no_totals(self):
        page = build_itinerary.build(self.trip).read_text(encoding="utf-8")
        self.assertIn("USD 80 (likely 70 to 100)", page)
        self.assertNotIn("USD 740", page)
        self.assertNotIn("900", page)


class ExportTest(TripCase):
    def files(self):
        return {p.name: p.read_text(encoding="utf-8") for p in (self.trip / "exports").glob("*.kml")}

    def test_files_and_coordinate_order(self):
        export_kml.export(self.trip)
        files = self.files()
        self.assertEqual(set(files), {"overview.kml", "ubud.kml", "lake-batur.kml",
                                      "candidasa.kml", "unassigned.kml"})
        for text in files.values():
            for node in ET.fromstring(text).iter(f"{KML}coordinates"):
                lng, lat = map(float, node.text.split(","))
                self.assertTrue(114 < lng < 116 and -9 < lat < -8, node.text)

    def test_private_fields_left_out(self):
        self.change("places", "tirta-empul", notes="SECRET-NOTE", to_confirm="SECRET-NEED")
        export_kml.export(self.trip)
        self.assertNotIn("SECRET", "".join(self.files().values()))

    def test_escaping(self):
        self.change("places", "tirta-empul", name='Fish & <chips> "here"')
        export_kml.export(self.trip)
        names = [n.text for n in ET.fromstring(self.files()["ubud.kml"]).iter(f"{KML}name")]
        self.assertIn('Fish & <chips> "here"', names)

    def test_missing_coordinates_are_listed(self):
        self.change("places", "tirta-empul", lat="", lng="")
        _, messages = export_kml.export(self.trip)
        self.assertIn("Tirta Empul", "\n".join(messages))

    def test_status_filter_and_old_files(self):
        export_kml.export(self.trip)
        export_kml.export(self.trip, {"booked"})
        self.assertEqual(set(self.files()), {"overview.kml"})


class ItineraryTest(TripCase):
    def page(self, **options):
        return build_itinerary.build(self.trip, **options).read_text(encoding="utf-8")

    def test_private_fields_left_out_by_default(self):
        self.change("places", "tirta-empul", notes="SECRET-NOTE", to_confirm="SECRET-NEED")
        page = self.page()
        self.assertNotIn("SECRET", page)
        self.assertNotIn("vegetarian", page.lower())
        self.assertIn("SECRET-NEED", self.page(private=True))

    def test_firmness(self):
        page = self.page()
        sections = page.split("<h2 ")
        batur = next(s for s in sections if s.startswith('id="lake-batur"'))
        candidasa = next(s for s in sections if s.startswith('id="candidasa"'))
        self.assertIn("Thu 6 May", batur)
        self.assertIn("Route for the day", batur)
        self.assertNotIn("Fixed plans", candidasa)
        self.assertNotIn("Route for the day", candidasa)

    def test_photos(self):
        self.change("stops", "ubud", image="https://example.org/a.jpg", image_credit="A & B, CC BY")
        self.change("stops", "candidasa", image="javascript:alert(1)", image_credit="x")
        page = self.page()
        self.assertIn('<img src="https://example.org/a.jpg" alt="Ubud">', page)
        self.assertIn("A &amp; B, CC BY", page)
        self.assertNotIn("javascript:", page)

    def test_each_stop_has_both_views(self):
        for firmness, first in (("open", "Things to do"), ("anchored", "Schedule"),
                                ("scheduled", "Schedule")):
            with self.subTest(firmness=firmness):
                self.change("stops", "ubud", firmness=firmness)
                ubud = self.page().split('<h2 id="ubud">')[1].split("<h2")[0]
                self.assertIn(f'id="view-ubud-a" checked><label for="view-ubud-a">{first}<', ubud)
                self.assertIn('<label for="view-ubud-b">', ubud)
                self.assertEqual(ubud.count("Tirta Empul</a>") or ubud.count("Tirta Empul<"), 2)

    def test_things_to_do_sorted_by_category(self):
        self.change("places", "tirta-empul", category="other")
        ubud = self.page().split('<h2 id="ubud">')[1].split("<h2")[0]
        menu = ubud.split('<table class="menu">')[1].split("</table>")[0]
        shown = [cell.split("<")[0].lower() for cell in menu.split("<tr><td>")[1:]]
        self.assertEqual(shown, sorted(shown, key=check_trip.CATEGORIES.index))
        self.assertEqual(shown[-1], "other")

    def test_undated_places_follow_the_schedule(self):
        self.change("stops", "ubud", firmness="scheduled")
        self.change("places", "tirta-empul", date="", start_time="")
        ubud = self.page().split('<h2 id="ubud">')[1].split("<h2")[0]
        self.assertIn("Tirta Empul", ubud.split("<h4>No date yet</h4>")[1].split("</ul>")[0])

    def test_where_next(self):
        self.assertNotIn("Where next?", self.page())
        self.change("stops", "candidasa", status="idea", arrive="", depart="",
                    getting_there="Two hours by car")
        page = self.page()
        self.assertIn("Two hours by car", page.split("<h2>Where next?</h2>")[1])
        self.assertNotIn('<h2 id="candidasa">', page)

    def test_open_decisions_and_lodging_options(self):
        self.change("stops", "ubud", status="planned", lodging_id="")
        self.change("places", "sample-lodging-ubud", about="Beside a rice field",
                    cost_notes="$42 a night", rating="4.5 from 10 reviews")
        page = self.page()
        self.assertIn("<li>Where to stay in Ubud</li>", page)
        self.assertNotIn("What to do in Ubud", page)
        options = page.split("Places to stay to choose from")[1].split("</ul>")[0]
        for expected in ("Sample guesthouse, Ubud", "Beside a rice field", "$42 a night"):
            self.assertIn(expected, options)
        self.change("stops", "ubud", lodging_id="sample-lodging-ubud")
        self.assertNotIn("Where to stay in Ubud", self.page())

    def test_gallery(self):
        (self.trip / "photos").mkdir()
        (self.trip / "photos" / "a.jpg").write_bytes(b"photo")
        self.change("stops", "ubud", status="idea", region="Hills & rice", image="photos/a.jpg",
                    image_credit="A, CC BY")
        self.change("stops", "candidasa", status="skipped")
        page = build_gallery.build(self.trip).read_text(encoding="utf-8")
        self.assertIn('src="data:image/jpeg;base64,cGhvdG8="', page)
        self.assertIn("<h2>Hills &amp; rice</h2>", page)
        self.assertIn("Photo: A, CC BY", page)
        self.assertNotIn("<h3>Candidasa", page)

    def test_gallery_of_places(self):
        self.change("places", "sample-lodging-ubud", about="Beside a rice field", cost_notes="$42 a night")
        rooms = build_gallery.build(self.trip, lodging="ubud")
        things = build_gallery.build(self.trip, things="ubud")
        self.assertEqual((rooms.name, things.name), ("lodging-ubud.html", "things-to-do-ubud.html"))
        rooms, things = (p.read_text(encoding="utf-8") for p in (rooms, things))
        for expected in ("Sample guesthouse, Ubud", "Beside a rice field", "$42 a night"):
            self.assertIn(expected, rooms)
        self.assertNotIn("Tirta Empul", rooms)
        self.assertIn("Tirta Empul", things)
        self.assertNotIn("Sample guesthouse", things)
        self.change("places", "tirta-empul", status="skipped")
        self.assertNotIn("Tirta Empul", build_gallery.build(self.trip, things="ubud").read_text())
        with self.assertRaises(ValueError):
            build_gallery.build(self.trip, lodging="../elsewhere")

    def test_gallery_reads_photos_only_from_the_trip(self):
        (self.trip.parent / "secret.jpg").write_bytes(b"secret")
        for value in ("../secret.jpg", "javascript:alert(1)", "trip.md"):
            self.assertEqual(build_gallery.photo_source(self.trip, value), "")

    def test_stops_that_did_not_fit_are_left_out(self):
        self.change("stops", "ubud", status="planned")
        self.change("stops", "candidasa", status="shortlisted", arrive="", depart="")
        self.assertNotIn('<h2 id="candidasa">', self.page())

    def test_older_trips_without_photo_columns(self):
        path = self.trip / "stops.csv"
        with path.open(newline="", encoding="utf-8") as handle:
            rows = [row[:-3] for row in csv.reader(handle)]
        with path.open("w", newline="", encoding="utf-8") as handle:
            csv.writer(handle).writerows(rows)
        self.assertEqual(check_trip.check(self.trip)[0], [])
        self.assertIn("Ubud", self.page())

    def test_stops_without_dates_come_last(self):
        self.change("stops", "ubud", arrive="", depart="", status="planned")
        page = self.page()
        self.assertGreater(page.index('<h2 id="ubud"'), page.index('<h2 id="candidasa"'))
        self.assertIn("dates open", page)

    def test_escaping_and_unsafe_links(self):
        self.change("places", "tirta-empul", name="<script>x</script>", link="javascript:alert(1)")
        page = self.page()
        self.assertNotIn("<script>", page)
        self.assertNotIn("javascript:", page)


if __name__ == "__main__":
    unittest.main()
