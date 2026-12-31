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
- Trip profile: purpose, dates and arrival, people, needs (private), budget (private), pace and firmness, threads and route, open questions, decisions.
- Brief: an orientation, the five lenses, and the threads, with sources linked in the text and the date checked.
- Records: places, stops, threads, media.
- Budget: the totals by stop and category. Built from the records and the settings in the profile.
- Journal: dated entries in the traveler's own words.

## Fields

places: id, name, category, lat, lng, address, status, stop_ids, thread_ids, date, start_time, day_order, duration_min, effort, to_confirm, link, source, checked_on, notes, about, cost, cost_low, cost_high, cost_notes, rating, image, image_credit
stops: id, order, name, arrive, depart, lat, lng, lodging_id, firmness, purpose, status, notes, region, getting_there, image, image_credit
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

A place is anything that can be a pin, or anything with a cost, such as a flight or a car hire. cost, cost_low, and cost_high are plain numbers in the traveler's currency, for the whole group. cost is the best estimate, 0 means free, and blank means not known. cost_notes says how it was worked out. A stop's cost is the total of its places that are planned, booked, or done, and is never typed in. Older trips may have a price field, which holds cost notes. A stop is where they sleep. A stop with the status idea and no dates is somewhere they might go next, and getting_there says how long it takes from where they are. An image is a web address or a file in the trip folder, and image_credit names its maker and license. A thread is a theme that links places. One place can belong to several stops and threads. Set booked only on the traveler's word or a confirmation.

## In Notion

Follow references/notion-setup.md, which has the exact steps for the databases, views, photos, and itinerary.

- Create one trip page with three pages, Brief, Itinerary, and Trip profile, a fourth, Budget, once planning starts, and five databases, Threads, Stops, Places, Media, and Journal.
- Arrange the trip page once everything is in it, because Notion lists items in the order they were made. Put one line of introduction at the top, then the pages in the order above, with Budget after Itinerary, a divider, and the five databases in the order above. When you move an item, keep its exact link or tag from the page, and never remove or recreate one to reorder it.
- Use only the fields in the setup. If an older trip lacks a field or a view, add it with the name given there, and do not add others.
- Keep the text for travelers in About, the amounts in Cost, Cost low, and Cost high, how they were worked out in Cost notes, and the rating in Rating, such as "4.5 from 10 reviews, Tripadvisor". For example, Cost 126 with Cost notes "$42 a night before taxes, March 1 to 3". Notes are private.
- Make each journal entry its own page, with a title, a date, and the traveler's words in the body. If they share photos, put their favorite, or the first, in the Photo field, so that it becomes the entry's cover. Put the rest in the body.
- Save a visit's start time in its Date field, with the destination's offset from UTC. See references/notion-setup.md.
- If a tool cannot set something, such as pin colors, tell the traveler how to do it by hand.
- Before running a script, write a temporary copy of the records in the file format, with lowercase values and separate arrive and depart dates. Discard it afterward.

## In files

Give each trip its own folder, named for the place, and copy assets/trip-template/ into it. Keep every file name as it is, because the scripts look for them. Records are CSV files with the field names above as headers. Separate several values in a cell with semicolons. Write dates as YYYY-MM-DD. Save photos in a folder named photos, and put their paths in the image field. Journal photos go there too, linked from their entry in journal.md. The traveler uses the conversation and itinerary.html, not the CSV files, so do not send them to a CSV or ask them to edit one. Make a page of choices with scripts/build_gallery.py when photos or details would help them decide: one for stops, and one for lodging or things to do at each stop.

## Keep it in sync

- Change the records first, then update the itinerary.
- There is one working itinerary. A PDF, Word file, Google Doc, or email is a snapshot; mark it "As of" with the date.
- If the traveler edits the itinerary or a snapshot, list the differences, ask which to keep, update the records, and rebuild.

## Private

Needs, the budget and its totals, notes, items to confirm, and the journal are private. Leave them out of maps and shared copies unless the traveler asks for them.
