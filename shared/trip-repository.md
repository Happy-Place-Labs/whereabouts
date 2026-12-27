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
stops: id, order, name, arrive, depart, lat, lng, lodging_id, firmness, purpose, status, notes, image, image_credit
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
  - Stops: Name, Purpose, Arrive, Depart, Lodging, Status, Photo credit
  - Journal: Title, Date, Stops, Places, Threads
- In Threads, name the encounter field "Where to find it" and the relation field "Being a good guest".
- In Stops and Places, keep each image in a files property named "Photo", as an uploaded copy, and its credit in "Photo credit".
- Give Stops a gallery view named "Choose stops": Photo as the cover, large cards, then Name, Purpose, and Status, with the text wrapped. Leave out stops with the status skipped. If the Photo property cannot take an upload, put the image at the top of the stop's page and use the page content as the cover.
- Add views of Places: an overview map, a map filtered to each stop, a list by stop, a list by status, and a list of items to confirm. Add a list by stop to Media too.
- On the Itinerary page, give each stop a section with short text and its filtered map and list. Link place names to their records.
- After creating a filtered view, open or query it to check that it shows only that stop's places.
- If a tool cannot set something, such as pin colors, tell the traveler how to do it by hand.
- Before running a script, write a temporary copy of the records in the file format. Discard it afterward.

## In files

Give each trip its own folder, named for the place, and copy assets/trip-template/ into it. Keep every file name as it is, because the scripts look for them. Records are CSV files with the field names above as headers. Separate several values in a cell with semicolons. Write dates as YYYY-MM-DD. The traveler reads itinerary.html, not the CSV files.

## Keep it in sync

- Change the records first, then update the itinerary.
- There is one working itinerary. A PDF, Word file, Google Doc, or email is a snapshot; mark it "As of" with the date.
- If the traveler edits the itinerary or a snapshot, list the differences, ask which to keep, update the records, and rebuild.

## Private

Needs, notes, items to confirm, and the journal are private. Leave them out of maps and shared copies unless the traveler asks for them.
