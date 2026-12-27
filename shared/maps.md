# Maps

Maps have three jobs. Use a real map for each. Do not draw a schematic instead, except for the region map in a brief, which uses real boundary data.

1. Understand: found maps, images, and videos of terrain, water, and history, credited and linked.
2. Plan: an interactive map with routes and times. Use Notion map views to browse places, and Mapbox to test routes. Without Notion, or if they prefer one map for everything, use Mapbox for both: show the saved places for a stop with a color per category, let them narrow by status, thread, or effort, find more nearby, then draw the route on the same map. A map in the conversation is not saved, so write every place they keep or drop to the records, and redraw from the records next time.
3. Get around: places in Google Maps or Apple Maps on their phone.

## Links

Place, Google: https://www.google.com/maps/search/?api=1&query=<lat>,<lng>
Place, Apple: https://maps.apple.com/?ll=<lat>,<lng>&q=<name>
Route, Google: https://www.google.com/maps/dir/?api=1&origin=<lat>,<lng>&destination=<lat>,<lng>&waypoints=<lat>,<lng>%7C<lat>,<lng>&travelmode=driving

URL-encode names. Give a route link for each planned day so they can see what lies along the way.

## Put the trip in Google Maps

Run scripts/export_kml.py if this skill has it. Otherwise write one file per stop from this template:

<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
  <Document>
    <name>Stop name</name>
    <Placemark>
      <name>Place name</name>
      <description>Status, date, thread question, link</description>
      <Point><coordinates>LONGITUDE,LATITUDE</coordinates></Point>
    </Placemark>
  </Document>
</kml>

Longitude comes first. Escape &, <, and > in text. Leave out private fields. Say which places were skipped for lack of coordinates.

Then tell the traveler:

1. On a computer, open mymaps.google.com and create a map.
2. Import each file as its own layer. A map holds up to 10 layers.
3. On the phone, open Google Maps, then Saved, then Maps.

This is a one-way copy. After changes, export again and replace the layer. Apple Maps has no equivalent import that we know of, so give Apple Maps users a link for each place.
