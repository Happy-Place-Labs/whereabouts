# Maps

Maps have three jobs. Use a real map for each. Do not draw a schematic instead, except for the region map in a brief, which uses real boundary data, and stops or a route drawn on top of it.

1. Understand: found maps, images, and videos of terrain, water, and history, credited and linked.
2. Plan: an interactive map with routes and times. Use Notion map views to browse places, and Mapbox to test routes. Without Notion, or if they prefer one map for everything, use Mapbox for both: show the saved places for a stop with a color per category, let them narrow by status, thread, or effort, find more nearby, then draw the route on the same map. A map in the conversation is not saved, so write every place they keep or drop to the records, and redraw from the records next time.
3. Get around: places in Google Maps or Apple Maps on their phone.

## Show the stops

When you pitch stops, show them all on one map in the conversation, so that the traveler can see where each one is and how far apart they are.

- With Mapbox, or another tool that draws maps in the conversation, use it. Label each stop with its name, color it by region, and add a legend of the regions. Use the region colors from the brief's map if you have them. Do not number the stops or join them with lines, because there is no route yet.
- Without one, mark the stops on the region map from the brief, placed from their coordinates. If you drew it with scripts/draw_map.py, run that again with the stops as places.
- Without a map tool, take coordinates from a page about the place, such as its official site or Wikipedia. Do not estimate them. Save the place without coordinates if you find none, and tell the traveler once that some places have no pin yet.
- If this app cannot show a map, link to the map view in Notion if there is one, or to each stop in Google Maps.

## Show a route

Show a route as a picture whenever you suggest or change one.

- With Mapbox, or another tool that draws maps in the conversation, use it. Show one map for each route, with the driving route drawn, a numbered marker for each stop, and a legend with each stop's name and nights. Look up the time for each leg on its own, because a request for the whole route may return only the total.
- Without one, draw it yourself. If the brief's map came from scripts/draw_map.py, run it again with the stops and the route. See references/region-map.md. Otherwise, start from the region map in the brief, which already has a real outline and the same names. Place each stop from its coordinates, number the stops in order, write the nights beside each, and join them with a line. Label only the stops and one or two landmarks. Use the same scale and view for every route, so they can be compared.
- Say in the caption that the lines show the order of stops, not the roads, unless a map tool drew the roads.
- If this app cannot show an image or drawing in the conversation, write the route as one line: "Oaxaca City (6 nights) → San José del Pacífico (2) → Mazunte (6)".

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
