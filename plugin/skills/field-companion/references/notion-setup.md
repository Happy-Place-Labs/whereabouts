# Notion setup

Exact steps for building a trip in Notion. Use them as written, because small changes to the wording can fail. Replace anything in {braces}. The field names and values are explained in trip-repository.md.

Three things differ from the files. Values in Notion start with a capital letter, such as Food and Planned. A stop's arrive and depart dates are one field, Dates, whose start is the day they arrive and whose end is the day they leave. A visit's date and start time are also one field, Date.

When a visit has a time, always save it with the destination's offset from UTC on that day, such as `2027-05-04T09:00:00+08:00` in Bali. Without an offset, Notion assumes the reader's current time zone, and the time will be wrong when they arrive. Notion shows times in the reader's own time zone, so before they leave home, the times in the database look shifted, and can fall on the day before or after. Tell the traveler this once, and write the local time of each fixed plan in the itinerary's text.

If a trip already uses other names, such as Arrive, Depart, and Start time, or lowercase values, use the ones it has in these commands. Do not convert it unless the traveler asks.

## 1. Create the pages and databases

Create the trip page, then the databases in this order, because each one links to those before it. Creating a database returns its data source id; use that id in the next step.

**Threads**

    CREATE TABLE ("Title" TITLE, "About" RICH_TEXT, "Question" RICH_TEXT, "Lenses" MULTI_SELECT('Biophysical','Ecology','Social','Infrastructure','Threats'), "Origin" SELECT('Brief','Traveler','Reflection'), "Status" SELECT('Proposed':gray,'Active':green,'Paused':yellow), "Where to find it" RICH_TEXT, "Being a good guest" RICH_TEXT, "Sources" RICH_TEXT)

**Stops**

    CREATE TABLE ("Name" TITLE, "Region" SELECT, "Purpose" RICH_TEXT, "Order" NUMBER, "Dates" DATE, "Location" PLACE, "Firmness" SELECT('Open':green,'Anchored':yellow,'Scheduled':red), "Status" SELECT('Idea':gray,'Shortlisted':blue,'Planned':yellow,'Booked':green,'Done':purple,'Skipped':red), "Getting there" RICH_TEXT, "Notes" RICH_TEXT, "Photo" FILES, "Photo credit" RICH_TEXT)

**Places**

    CREATE TABLE ("Name" TITLE, "About" RICH_TEXT, "Category" SELECT('Lodging':blue,'Nature':green,'Recreation':yellow,'Culture':orange,'Food':red,'Learning':purple,'Wellness':pink,'Shopping':brown,'Entertainment':pink,'Event':yellow,'Transport':gray,'Other':default), "Status" SELECT('Idea':gray,'Shortlisted':blue,'Planned':yellow,'Booked':green,'Done':purple,'Skipped':red), "Effort" SELECT('Easy':green,'Moderate':yellow,'Strenuous':red), "Stops" RELATION('{Stops id}', DUAL 'Places'), "Threads" RELATION('{Threads id}', DUAL 'Places'), "Date" DATE, "Day order" NUMBER, "Minutes" NUMBER, "Location" PLACE, "Cost" NUMBER, "Cost low" NUMBER, "Cost high" NUMBER, "Cost notes" RICH_TEXT, "Rating" RICH_TEXT, "Link" URL, "Source" RICH_TEXT, "Checked on" DATE, "To confirm" RICH_TEXT, "Notes" RICH_TEXT, "Photo" FILES, "Photo credit" RICH_TEXT)

**Media**

    CREATE TABLE ("Title" TITLE, "Creator" RICH_TEXT, "Year" NUMBER, "Kind" SELECT('Book','Film','Series','Music','Podcast','Article','Art','Other'), "Angle" SELECT('Factual','Creative','Mythic'), "Why" RICH_TEXT, "When" SELECT('Before','During','After'), "Status" SELECT('Suggested':gray,'Saved':blue,'Started':yellow,'Finished':green,'Skipped':red), "Link" URL, "Checked on" DATE, "Threads" RELATION('{Threads id}', DUAL 'Media'), "Places" RELATION('{Places id}', DUAL 'Media'), "Stops" RELATION('{Stops id}', DUAL 'Media'))

**Journal**

    CREATE TABLE ("Title" TITLE, "Date" DATE, "Photo" FILES, "Stops" RELATION('{Stops id}', DUAL 'Journal'), "Places" RELATION('{Places id}', DUAL 'Journal'), "Threads" RELATION('{Threads id}', DUAL 'Journal'))

Then add two fields by updating the data sources:

    Stops:  ADD COLUMN "Lodging" RELATION('{Places id}')
    Places: ADD COLUMN "Day" FORMULA('if(empty(prop("Date")), "", formatDate(prop("Date"), "YYYY-MM-DD, dddd"))')

Then add the cost fields that depend on these, first Places and then Stops:

    Places: ADD COLUMN "Counted cost" FORMULA('if(prop("Status") == "Planned" or prop("Status") == "Booked" or prop("Status") == "Done", prop("Cost"), 0)')
    Stops:  ADD COLUMN "Cost" ROLLUP('Places', 'Counted cost', 'sum')

"Counted cost" keeps options they have not chosen out of totals. If their currency is one Notion can format, such as dollar or euro, set it on the number fields, as in NUMBER FORMAT 'euro'. Link a place that has a cost to one stop only, or to none, such as a flight, so that it is not counted twice.

"Day" is only for grouping a schedule by day. Do not group by "Date": Notion sorts dates into relative groups, such as next month.

## 2. Add the views

Each database starts with a table named "Default view". Rename it, and set its columns:

| Database | Name | Settings |
|---|---|---|
| Threads | All threads | SHOW "Title", "About", "Question", "Where to find it", "Being a good guest", "Status", "Places", "Media"; WRAP CELLS true |
| Stops | All stops | SHOW "Name", "Region", "Purpose", "Dates", "Lodging", "Status", "Photo credit"; WRAP CELLS true |
| Places | All places | SHOW "Name", "Category", "Stops", "Status", "About", "Date", "Link", "Threads", "To confirm"; WRAP CELLS true |
| Media | All media | SHOW "Title", "Kind", "Why", "When", "Link", "Creator", "Threads", "Status"; WRAP CELLS true |
| Journal | All entries | SHOW "Title", "Date", "Stops", "Places", "Threads"; WRAP CELLS true |

Then add these as tabs. Each row is a separate view. Add a view when its records exist, not before.

| Database | Name | Type | Settings |
|---|---|---|---|
| Stops | Choose stops | gallery | SHOW "Name", "Purpose"; COVER "Photo" ASPECT cover; CARD SIZE large; WRAP PROPERTIES true; GROUP BY "Region" HIDE EMPTY; FILTER "Status" != "Skipped" |
| Stops | Map | map | MAP BY "Location"; SHOW "Name", "Region", "Purpose"; FILTER "Status" != "Skipped" |
| Stops | By date | table | SHOW "Name", "Dates", "Lodging", "Getting there", "Status"; WRAP CELLS true; SORT BY "Dates" ASC; FILTER "Status" IN ("Planned", "Booked", "Done") |
| Places | Map | map | MAP BY "Location"; SHOW "Name", "Category"; FILTER "Status" != "Skipped" |
| Places | Lodging | table | SHOW "Name", "About", "Cost", "Cost notes", "Rating", "Link", "Status"; WRAP CELLS true; GROUP BY "Stops" HIDE EMPTY; FILTER "Category" = "Lodging" AND "Status" != "Skipped" |
| Places | Lodging map | map | MAP BY "Location"; SHOW "Name", "Cost", "Rating"; FILTER "Category" = "Lodging" AND "Status" != "Skipped" |
| Places | Things to do | gallery | SHOW "Name", "About", "Effort", "Status"; COVER "Photo" ASPECT cover; CARD SIZE medium; WRAP PROPERTIES true; GROUP BY "Stops" HIDE EMPTY; FILTER "Category" != "Lodging" AND "Status" != "Skipped" |
| Places | Day by day | list | SHOW "Name", "Date", "Stops", "Status"; GROUP BY "Day" HIDE EMPTY; SORT BY "Date" ASC; FILTER "Date" IS NOT EMPTY AND "Status" != "Skipped" |
| Places | By stop | list | SHOW "Name", "Category", "Status"; GROUP BY "Stops" HIDE EMPTY |
| Places | By status | list | SHOW "Name", "Category", "Stops"; GROUP BY "Status" HIDE EMPTY |
| Places | To confirm | table | SHOW "Name", "To confirm", "Date", "Link", "Status"; WRAP CELLS true; FILTER "To confirm" IS NOT EMPTY AND "Status" != "Skipped" |
| Media | By stop | list | SHOW "Title", "Kind", "When", "Link"; GROUP BY "Stops" HIDE EMPTY; FILTER "Status" != "Skipped" |
| Journal | Gallery | gallery | SHOW "Title", "Date", "Stops"; COVER "Photo" ASPECT cover; CARD SIZE medium; WRAP PROPERTIES true; SORT BY "Date" ASC; FILTER "Photo" IS NOT EMPTY |

If an older trip has a "Price" field, it holds cost notes. Ask before adding the cost fields or renaming it.

Save each location's name, address, latitude, and longitude, because a record without them does not appear on a map.

Notion's reply leaves out a map view's filter even when it was saved. Query the view to see what it shows.

## 3. Add photos for the gallery

1. Upload each photo to Notion from its direct address, or from a file. Uploads expire within about an hour, so attach each one soon after.
2. Attach it to the record's Photo field as a file upload, using the upload's id. A web address or a link to a page will not show as a cover. Put its credit in "Photo credit".
3. Before you share "Choose stops", query it, and check that every stop has a photo, a pitch, a region, and a location. If a photo is missing after two tries, share the gallery without it and link to photos in the stop's notes.

## 4. Build the itinerary

The page should read like a letter from a friend who has planned the trip: mostly text, with one block of records for each stop. Every embedded block brings its own toolbar and title, so use as few as you can.

Put these on the page, with a divider before each stop and before "Going home":

1. The dates in bold, then one or two sentences on the shape of the trip.
2. A callout, "Still to decide", with a short list. Remove it when nothing is left.
3. The route block.
4. A section for each stop, in date order:
   - A heading with its number and name.
   - A bold line with its dates, nights, and lodging, with a mention of the lodging's page. If lodging is not chosen, say so.
   - A paragraph on what the stay will be like and how the days fit together. Name anything fixed, and say what to do in good weather and bad.
   - "Getting there:", in bold, and how long it takes.
   - "Threads to follow", in bold, then a line for each active thread they can follow here: a mention of its page, its question, and where to look for it.
   - "To read, watch, or hear", in bold, then a line for each media item linked to this stop: a mention of its page, what it is, and when it would suit them.
   - The stop's block.
5. "Going home", with the date and how to get there.

Write a mention as `<mention url="{page}"/>`. It keeps showing the page's current name. The rest of the text does not update by itself, so revise it whenever the plan changes. Leave out anything that has nothing in it yet.

### The blocks

Each block has tabs, so a map is one tap away and does not fill the page. Do not put a heading above a block, because its first tab already names it. In the filters, {stop} is the address of the stop's page, because its name does not work.

The route block shows Stops:

| Tab | Type | Settings |
|---|---|---|
| Dates | table | SHOW "Name", "Dates", "Lodging", "Getting there"; WRAP CELLS true; WIDTH "Name" 160, "Dates" 200, "Lodging" 150, "Getting there" 200; SORT BY "Dates" ASC; FILTER "Status" IN ("Planned", "Booked", "Done") |
| Map | map | MAP BY "Location"; SHOW "Name", "Dates"; FILTER "Status" IN ("Planned", "Booked", "Done") |

Each stop's block shows Places, with the same three tabs for every stop. Only the first tab changes, because that is the one they see. Stops in one trip can differ, and a traveler can start with the menu and look at the schedule as they add dates.

| Structure | Tabs, in order |
|---|---|
| Spontaneous or open | Things to do, Schedule, Map |
| Anchored or scheduled | Schedule, Things to do, Map |

| Tab | Type | Settings |
|---|---|---|
| Things to do | table | SHOW "Category", "Name", "About", "Date"; WRAP CELLS true; WIDTH "Category" 110, "Name" 190, "About" 280, "Date" 190; SORT BY "Category" ASC, "Date" ASC, "Status" DESC; FILTER "Stops" = "{stop}" AND "Category" != "Lodging" AND "Status" != "Skipped" |
| Schedule | table | SHOW "Date", "Name", "About", "Category"; WRAP CELLS true; WIDTH "Date" 190, "Name" 190, "About" 280, "Category" 100; SORT BY "Date" ASC, "Status" DESC; FILTER, the same |
| Map | map | MAP BY "Location"; SHOW "Name", "Category"; FILTER "Stops" = "{stop}" AND "Status" != "Skipped" AND ("Category" != "Lodging" OR "Status" IN ("Planned", "Booked", "Done")) |

Things to do is a menu, sorted by category. Schedule runs in order of time, with places that have no date at the end, must-dos first. The map shows the chosen lodging but not the other options. Leave the map out until at least two places have a location.

Spontaneous describes the whole trip, so its stops are saved as open. After the last planned stop, add a section called "Where next?" with a block of Stops:

| Tab | Type | Settings |
|---|---|---|
| Ideas | gallery | SHOW "Name", "Getting there", "Purpose"; COVER "Photo" ASPECT cover; CARD SIZE medium; WRAP PROPERTIES true; FILTER "Status" = "Idea" |

If those stops have no photos, use a table without the cover settings, because empty covers take up the page.

### Place them on the page

1. Create the first tab of each block, in page order, with the Itinerary page as the parent and the data source title hidden. Notion adds each block at the end of the page.
2. Fetch the page. The new database tags are at the end, in the order you made them.
3. Add the other tabs to each block, with the address in its tag as the database.
4. In one edit, write the page's text and move each tag into its section. Keep every tag exactly as it is.
5. Query each view, and check that it shows only what it should.

### Change a stop's layout

Update the stop's Firmness and its text. The places stay the same. To put the other tab first, swap the two tables: give each one the other's name and settings. Do not make new tabs.

If they start giving dates to most places at an open stop, offer once to put the schedule first.

Notion treats removing a block from a page as a deletion. If one is left over, ask before you remove it. Never allow Notion to delete content without a yes.

## 5. Build the Budget page

Make a page called "Budget" under the trip page when planning starts, and place it after Itinerary. Add it to an older trip the first time you record a cost there, after asking about its fields as step 2 describes.

Put these on it, in order:

1. One line: "Private to you. Estimates, not quotes." and the date.
2. The summary, one item to a line: estimated total and its range, target and whether it is firm, what is left or how far over, booked or done, still to book or pay, the daily allowance and its number of nights, how many items have no cost yet, and the exchange rate with its source and date. Leave out what does not apply.
3. A heading, "Planned and booked costs", and the total chart.
4. A heading, "By stop", and a table of Stops.
5. A heading, "By category", and a table of Places.

| Block | Database | Type | Settings |
|---|---|---|---|
| Total | Places | chart | CHART number AGGREGATE sum ON "Counted cost" |
| By stop | Stops | table | SHOW "Name", "Dates", "Cost"; SORT BY "Dates" ASC; FILTER "Status" IN ("Planned", "Booked", "Done") |
| By category | Places | table | SHOW "Name", "Cost", "Status", "Stops", "Cost low", "Cost high", "Cost notes"; WRAP CELLS true; GROUP BY "Category" HIDE EMPTY; FILTER "Status" IN ("Planned", "Booked", "Done") |

Create each block as in "Place them on the page" above, with the Budget page as the parent and the data source title hidden. Then write the text and move each tag under its heading in one edit.

The chart leaves out the daily allowance, so say that beside it. Some Notion plans limit charts. If it cannot be added, leave out its heading and carry on, because the summary has the total.

The blocks follow the records. The summary does not, so rewrite it after any change that affects cost. To get its figures, write a temporary copy of the records and profile in the file format and run scripts/build_budget.py. "By stop" leaves out costs that belong to no stop, such as flights, which "By category" shows.

