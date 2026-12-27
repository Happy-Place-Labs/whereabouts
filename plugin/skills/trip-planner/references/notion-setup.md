# Notion setup

Exact steps for building a trip in Notion. Use them as written, because small changes to the wording can fail. Replace anything in {braces}. The field names and values are explained in trip-repository.md.

## 1. Create the pages and databases

Create the trip page, then the databases in this order, because each one links to those before it. Creating a database returns its data source id; use that id in the next step.

**Threads**

    CREATE TABLE ("Title" TITLE, "About" RICH_TEXT, "Question" RICH_TEXT, "Lenses" MULTI_SELECT('biophysical','ecology','social','infrastructure','threats'), "Origin" SELECT('brief','traveler','reflection'), "Status" SELECT('proposed':gray,'active':green,'paused':yellow), "Where to find it" RICH_TEXT, "Being a good guest" RICH_TEXT, "Sources" RICH_TEXT)

**Stops**

    CREATE TABLE ("Name" TITLE, "Region" SELECT, "Purpose" RICH_TEXT, "Order" NUMBER, "Arrive" DATE, "Depart" DATE, "Location" PLACE, "Firmness" SELECT('open':green,'anchored':yellow,'scheduled':red), "Status" SELECT('idea':gray,'shortlisted':blue,'planned':yellow,'booked':green,'done':purple,'skipped':red), "Getting there" RICH_TEXT, "Notes" RICH_TEXT, "Photo" FILES, "Photo credit" RICH_TEXT)

**Places**

    CREATE TABLE ("Name" TITLE, "About" RICH_TEXT, "Category" SELECT('lodging':blue,'nature':green,'recreation':yellow,'culture':orange,'food':red,'learning':purple,'wellness':pink,'shopping':brown,'entertainment':pink,'event':yellow,'transport':gray,'other':default), "Status" SELECT('idea':gray,'shortlisted':blue,'planned':yellow,'booked':green,'done':purple,'skipped':red), "Effort" SELECT('easy':green,'moderate':yellow,'strenuous':red), "Stops" RELATION('{Stops id}', DUAL 'Places'), "Threads" RELATION('{Threads id}', DUAL 'Places'), "Date" DATE, "Start time" RICH_TEXT, "Day order" NUMBER, "Minutes" NUMBER, "Location" PLACE, "Price" RICH_TEXT, "Rating" RICH_TEXT, "Link" URL, "Source" RICH_TEXT, "Checked on" DATE, "To confirm" RICH_TEXT, "Notes" RICH_TEXT, "Photo" FILES, "Photo credit" RICH_TEXT)

**Media**

    CREATE TABLE ("Title" TITLE, "Creator" RICH_TEXT, "Year" NUMBER, "Kind" SELECT('book','film','series','music','podcast','article','art','other'), "Angle" SELECT('factual','creative','mythic'), "Why" RICH_TEXT, "When" SELECT('before','during','after'), "Status" SELECT('suggested':gray,'saved':blue,'started':yellow,'finished':green,'skipped':red), "Link" URL, "Checked on" DATE, "Threads" RELATION('{Threads id}', DUAL 'Media'), "Places" RELATION('{Places id}', DUAL 'Media'), "Stops" RELATION('{Stops id}', DUAL 'Media'))

**Journal**

    CREATE TABLE ("Title" TITLE, "Date" DATE, "Photo" FILES, "Stops" RELATION('{Stops id}', DUAL 'Journal'), "Places" RELATION('{Places id}', DUAL 'Journal'), "Threads" RELATION('{Threads id}', DUAL 'Journal'))

Then add two fields by updating the data sources:

    Stops:  ADD COLUMN "Lodging" RELATION('{Places id}')
    Places: ADD COLUMN "Day" FORMULA('if(empty(prop("Date")), "", formatDate(prop("Date"), "YYYY-MM-DD, dddd"))')

"Day" is only for grouping a schedule by day. Do not group by "Date": Notion sorts dates into relative groups, such as next month.

## 2. Add the views

Each database starts with a table named "Default view". Rename it, and set its columns:

| Database | Name | Settings |
|---|---|---|
| Threads | All threads | SHOW "Title", "About", "Question", "Where to find it", "Being a good guest", "Status", "Places", "Media"; WRAP CELLS true |
| Stops | All stops | SHOW "Name", "Region", "Purpose", "Arrive", "Depart", "Lodging", "Status", "Photo credit"; WRAP CELLS true |
| Places | All places | SHOW "Name", "Category", "Stops", "Status", "About", "Date", "Start time", "Link", "Threads", "To confirm"; WRAP CELLS true |
| Media | All media | SHOW "Title", "Kind", "Why", "When", "Link", "Creator", "Threads", "Status"; WRAP CELLS true |
| Journal | All entries | SHOW "Title", "Date", "Stops", "Places", "Threads"; WRAP CELLS true |

Then add these as tabs. Each row is a separate view. Add a view when its records exist, not before.

| Database | Name | Type | Settings |
|---|---|---|---|
| Stops | Choose stops | gallery | SHOW "Name", "Purpose"; COVER "Photo" ASPECT cover; CARD SIZE large; WRAP PROPERTIES true; GROUP BY "Region" HIDE EMPTY; FILTER "Status" != "skipped" |
| Stops | Map | map | MAP BY "Location"; SHOW "Name", "Region", "Purpose"; FILTER "Status" != "skipped" |
| Stops | By date | list | SHOW "Name", "Arrive", "Depart", "Lodging", "Status"; SORT BY "Arrive" ASC; FILTER "Status" IN ("planned", "booked", "done") |
| Places | Map | map | MAP BY "Location"; SHOW "Name", "Category"; FILTER "Status" != "skipped" |
| Places | Lodging | table | SHOW "Name", "About", "Price", "Rating", "Link", "Status"; WRAP CELLS true; GROUP BY "Stops" HIDE EMPTY; FILTER "Category" = "lodging" AND "Status" != "skipped" |
| Places | Lodging map | map | MAP BY "Location"; SHOW "Name", "Price", "Rating"; FILTER "Category" = "lodging" AND "Status" != "skipped" |
| Places | Things to do | gallery | SHOW "Name", "About", "Effort", "Status"; COVER "Photo" ASPECT cover; CARD SIZE medium; WRAP PROPERTIES true; GROUP BY "Stops" HIDE EMPTY; FILTER "Category" != "lodging" AND "Status" != "skipped" |
| Places | Day by day | list | SHOW "Name", "Start time", "Stops", "Status"; GROUP BY "Day" HIDE EMPTY; SORT BY "Date" ASC, "Start time" ASC; FILTER "Date" IS NOT EMPTY AND "Status" != "skipped" |
| Places | By stop | list | SHOW "Name", "Category", "Status"; GROUP BY "Stops" HIDE EMPTY |
| Places | By status | list | SHOW "Name", "Category", "Stops"; GROUP BY "Status" HIDE EMPTY |
| Places | To confirm | table | SHOW "Name", "To confirm", "Date", "Link", "Status"; WRAP CELLS true; FILTER "To confirm" IS NOT EMPTY AND "Status" != "skipped" |
| Media | By stop | list | SHOW "Title", "Kind", "When", "Link"; GROUP BY "Stops" HIDE EMPTY; FILTER "Status" != "skipped" |
| Journal | Gallery | gallery | SHOW "Title", "Date", "Stops"; COVER "Photo" ASPECT cover; CARD SIZE medium; WRAP PROPERTIES true; SORT BY "Date" ASC; FILTER "Photo" IS NOT EMPTY |

Save each location's name, address, latitude, and longitude, because a record without them does not appear on a map.

Notion's reply leaves out a map view's filter even when it was saved. Query the view to see what it shows.

## 3. Add photos for the gallery

1. Upload each photo to Notion from its direct address, or from a file. Uploads expire within about an hour, so attach each one soon after.
2. Attach it to the record's Photo field as a file upload, using the upload's id. A web address or a link to a page will not show as a cover. Put its credit in "Photo credit".
3. Before you share "Choose stops", query it, and check that every stop has a photo, a pitch, a region, and a location. If a photo is missing after two tries, share the gallery without it and link to photos in the stop's notes.

## 4. Build the itinerary

Build the page from views of the records, so that a change to a record shows at once. Write only what a view cannot show. Start every itinerary this way, whatever its structure:

1. The dates, then "Still to decide", a short list.
2. "The route": the "By date" list and a map of the same stops.
3. A section for each stop, in date order. Its heading has the number, name, and dates. Its text says how many nights and where they sleep, how to get there and how long it takes, and one or two sentences on the plan. If lodging is not chosen, say so and link to the "Lodging" view. Below that goes the stop's map, then the layout for its structure.
4. "Going home".

### The layouts

Choose the layout from the stop's Firmness. Stops in one trip can differ.

| Structure | Under the stop's map |
|---|---|
| Spontaneous | "Things to do", the menu. Under the last planned stop, add "Where next?" |
| Open | "Things to do", the menu |
| Anchored | "Fixed plans", then "If you feel like it", the menu without dated places |
| Scheduled | "Day by day", then "Spare options", the menu without dated places |

Spontaneous describes the whole trip, so its stops are saved as open.

### The views

Each view belongs to one stop. In the filters, {stop} is the address of the stop's page, because its name does not work. Add the stop's name to the view's name, such as "Map: Ubud".

| View | Type | Settings |
|---|---|---|
| Map | map | MAP BY "Location"; SHOW "Name", "Category"; FILTER "Stops" = "{stop}" AND "Status" != "skipped" AND ("Category" != "lodging" OR "Status" IN ("planned", "booked", "done")) |
| Menu | list | SHOW "Name", "About", "Effort", "Status"; GROUP BY "Category" HIDE EMPTY; FILTER "Stops" = "{stop}" AND "Category" != "lodging" AND "Status" != "skipped" |
| Menu without dated places | list | The same as the menu, with AND "Date" IS EMPTY at the end of the filter |
| Fixed plans | list | SHOW "Name", "Date", "Start time", "About", "Status"; SORT BY "Date" ASC, "Start time" ASC; FILTER "Stops" = "{stop}" AND "Category" != "lodging" AND "Status" != "skipped" AND "Date" IS NOT EMPTY |
| Day by day | list | SHOW "Name", "Start time", "About", "Status"; GROUP BY "Day" HIDE EMPTY; SORT BY "Date" ASC, "Start time" ASC; FILTER, the same as fixed plans |
| Where next | gallery, of Stops | SHOW "Name", "Getting there", "Purpose"; COVER "Photo" ASPECT cover; CARD SIZE medium; WRAP PROPERTIES true; FILTER "Status" = "idea" |

The map shows the chosen lodging but not the other options.

### Place them on the page

1. Write the page's text and headings first.
2. Create the views one after another, in the order they appear on the page, with the Itinerary page as their parent and the data source title hidden. Notion adds each one at the end of the page.
3. Fetch the page. The new database tags are at the end, in the order you made them.
4. In one edit, move each tag under its heading. Keep every tag exactly as it is.
5. Query each view, and check that it shows only what it should.

Do not add an empty view. When a stop gets its first places, add its views then.

### Change a stop's layout

Update the stop's Firmness, then change its headings and views. The places stay the same. Change the views that are there instead of making new ones: rename the view, then use CLEAR FILTER, CLEAR GROUP BY, or CLEAR SORT before the new settings. Add a view only if the new layout needs one more.

Notion treats removing a view from a page as a deletion. If one is left over, ask before you remove it. Never allow Notion to delete content without a yes.
