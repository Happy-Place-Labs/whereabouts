# Trip repository

Each trip has one home. Everything else is a copy.

## Find or create

1. Look for an existing trip in Notion, connected folders, the current project, and files in this conversation. Match on destination and dates.
2. If you find one, use it. Map its fields to those below. Ask before changing its structure.
3. If you find none, choose the first option that is available, tell the traveler where it will live, and let them change it:
   a. Notion, if connected
   b. a connected folder or project you can write files to
   c. a page in this app that can save data
   d. files they download and bring back next time
4. Create everything in one pass, unless place-briefing says to share the brief first. A temporary workspace is not a home; if that is all you have, use option d and say so.

## What it holds

- Itinerary: what the traveler reads. Built from the records.
- Trip profile: purpose, dates and arrival, people, needs (private), pace and firmness, threads and route, open questions, decisions.
- Brief: an orientation, the five lenses, and the threads, with sources linked in the text and the date checked.
- Records: places, stops, threads, media.
- Journal: dated entries in the traveler's own words.

## Fields

places: id, name, category, lat, lng, address, status, stop_ids, thread_ids, date, start_time, day_order, duration_min, effort, to_confirm, link, source, checked_on, notes, image, image_credit
stops: id, order, name, arrive, depart, lat, lng, lodging_id, firmness, purpose, status, notes, region, image, image_credit
threads: id, title, about, question, lenses, origin, status, encounter, relation, sources
media: id, title, creator, year, kind, angle, thread_ids, place_ids, stop_ids, why, when, status, link, checked_on

## Values

place category: lodging, nature, recreation, culture, food, learning, wellness, shopping, entertainment, event, transport, other
place and stop status: idea, shortlisted, planned, booked, done, skipped
effort: easy, moderate, strenuous
firmness: open, anchored, scheduled
thread lenses: biophysical, ecology, social, infrastructure, threats
thread origin: brief, traveler, reflection
thread status: proposed, active, paused
media kind: book, film, series, music, podcast, article, art, other
media angle: factual, creative, mythic
media when: before, during, after
media status: suggested, saved, started, finished, skipped

A place is anything that can be a pin. A stop is where they sleep. A stop with the status idea and no dates is somewhere they might stay. An image is a web address or a file in the trip folder, and image_credit names its maker and license. A thread is a theme that links places. One place can belong to several stops and threads. Set booked only on the traveler's word or a confirmation.

## In Notion

- Create one trip page with three pages, Brief, Itinerary, and Trip profile, and five databases, Threads, Stops, Places, Media, and Journal.
- Arrange the trip page once everything is in it, because Notion lists items in the order they were made. Put one line of introduction at the top, then the three pages in the order above, a divider, and the five databases in the order above. When you move an item, keep its exact link or tag from the page, and never remove or recreate one to reorder it.
- Relate Places to Stops and Threads, and relate Media and Journal to Stops, Places, and Threads. Allow many on both sides.
- Make each journal entry its own page, with a title, a date, and the traveler's words in the body.
- Keep a visit's date and its start time apart: a date property without a time, and "Start time" as text. Notion converts times to the reader's time zone, so a 9:00 visit would show the wrong hour abroad.
- Use a place property for location, select properties for the values above, and names in plain words, such as "To confirm".
- Set the columns of each default table view, because Notion otherwise puts them in alphabetical order. Show these, in this order, wrap the text, and hide the rest, which are for you:
  - Threads: Title, About, Question, Where to find it, Being a good guest, Status, Places, Media
  - Media: Title, Kind, Why, When, Link, Creator, Threads, Status
  - Places: Name, Category, Stops, Status, Notes, Date, Start time, Link, Threads, To confirm
  - Stops: Name, Region, Purpose, Arrive, Depart, Lodging, Status, Photo credit
  - Journal: Title, Date, Stops, Places, Threads
- In Threads, name the encounter field "Where to find it" and the relation field "Being a good guest".
- In Stops and Places, keep each image in a files property named "Photo", and its credit in a text property named "Photo credit". Create both, and a select property named "Region" in Stops, when you create the tables.
- Use only the fields listed above. If an older trip lacks one, such as Photo or Region, add it with the name given here, and do not add others.
- Add views of Places: an overview map, a map filtered to each stop, a list by stop, a list by status, and a list of items to confirm. Add a list by stop to Media too.
- Group stops by region while the traveler is choosing, and sort them by date once a route is chosen. Give Stops a list view named "By date", and Places one named "Day by day":

   Stops: SHOW "Name", "Arrive", "Depart", "Lodging", "Status"; SORT BY "Arrive" ASC; FILTER "Status" IN ("planned", "booked", "done")

   Places: SHOW "Name", "Date", "Start time", "Stops", "Status"; SORT BY "Date" ASC, "Start time" ASC; FILTER "Date" IS NOT EMPTY AND "Status" != "skipped"

- Write start times with two digits for the hour, such as 09:00, so that they sort correctly.
- Put the "By date" list at the top of the Itinerary page, so the whole trip can be seen at a glance. Notion adds a new view at the end of a page, so add this one before the sections, or move it up. Leave out "Day by day" if the trip has no dated places.
- On the Itinerary page, give each stop a section, in date order, with short text and its filtered map and list. Link place names to their records.
- After creating a filtered view, open or query it to check that it shows only that stop's places.
- If a tool cannot set something, such as pin colors, tell the traveler how to do it by hand.
- Before running a script, write a temporary copy of the records in the file format. Discard it afterward.

### Make the gallery

1. Upload each photo to Notion from its direct address, or from a file. Uploads expire within about an hour, so attach each one soon after.
2. Attach it to the stop's Photo property as a file upload, using the upload's id. A web address or a link to a page will not show as a cover.
3. Create one gallery view of Stops named "Choose stops". Show Name and Purpose, use Photo as the cover, make the cards large, wrap the text, group by Region, and leave out skipped stops. In Notion's view settings:

   SHOW "Name", "Purpose"; COVER "Photo" ASPECT cover; CARD SIZE large; WRAP PROPERTIES true; GROUP BY "Region" HIDE EMPTY; FILTER "Status" != "skipped"

4. Add a map view of Stops named "Map", so they can see how far apart the stops are. Save each stop's name, address, latitude, and longitude in its Location property first, because a stop without them does not appear:

   MAP BY "Location"; SHOW "Name", "Region", "Purpose"; FILTER "Status" != "skipped"

   Notion may not report whether a map view kept its filter. When a stop is skipped, query the view. If the stop still appears, tell the traveler how to add the filter by hand.

5. Query the views, and check that every stop has a photo, a pitch, a region, and a location before you share the link. If a photo is missing after two tries, share the gallery without it and link to photos in the stop's notes.

## In files

Give each trip its own folder, named for the place, and copy assets/trip-template/ into it. Keep every file name as it is, because the scripts look for them. Records are CSV files with the field names above as headers. Separate several values in a cell with semicolons. Write dates as YYYY-MM-DD. Save photos in a folder named photos, and put their paths in the image field. The traveler reads itinerary.html, and stops.html while choosing stops, not the CSV files.

## Keep it in sync

- Change the records first, then update the itinerary.
- There is one working itinerary. A PDF, Word file, Google Doc, or email is a snapshot; mark it "As of" with the date.
- If the traveler edits the itinerary or a snapshot, list the differences, ask which to keep, update the records, and rebuild.

## Private

Needs, notes, items to confirm, and the journal are private. Leave them out of maps and shared copies unless the traveler asks for them.
