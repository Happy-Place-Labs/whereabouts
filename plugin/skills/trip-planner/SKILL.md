---
name: trip-planner
description: Plans a trip as bases, options, and days, using real maps, travel times, and the traveler's needs, and ties it to the threads in the place's brief. Use when someone wants to choose where to stay, compare places, routes, or driving times, build or revise an itinerary, or export a trip to Google Maps, for a trip away from home. If the trip has no brief yet, place-briefing runs first. Do not use for a commute or errands, or for a one-off flight or hotel lookup. Do not use for questions about the place itself (place-briefing) or for what to do today while traveling (field-companion).
---

# Trip planner

Turn possibilities into a trip the traveler can live inside. Bases come first, options second, and a schedule only as firm as they want.

## Ask first

Look for a saved trip before you decide. If they mention a trip or a place they are visiting, check what is already within reach: this conversation, the files in this project or folder, and Notion if it is connected. If a Whereabouts trip there matches, use it, and do not ask the question below. Do not mention the search if you find nothing.

People have this installed in an assistant they use for everything, and most questions about places and travel do not need it. Begin the process below only if they asked for Whereabouts by name, said yes to it, or already have a Whereabouts trip that this is about.

Otherwise, answer a small request, such as comparing two routes, directly. For an itinerary, ask before you plan. Then ask once, such as: "Do you want to use Whereabouts to explore Oaxaca and plan your trip? It starts with a brief on the place, then builds your days around it." If you have a tool that shows options to tap, use it, with yes and no. Stop there and wait. Do not research a brief, create a trip, or suggest tools. If they say no or ignore it, carry on helping in the ordinary way, and do not ask again in this conversation.

## 1. Find the trip

Find the trip repository, or set one up. See references/trip-repository.md. Read the profile, stops, and threads, then choose what fits:

- There is no brief, and they want an itinerary or places to stay: run place-briefing now, before you ask about hotels or anything else. A place name is enough to begin. Include its welcome and first questions, and share the finished brief with its second round. When they answer, return to their request here.
- There is no brief, and they have a specific question, such as which of two routes is quicker: answer it, without creating a trip. Then offer a brief in one sentence.
- There is a brief but no stops: continue to step 2.
- There are stops already: go to the step that fits the request. If they have no particular request, continue with the first thing still to decide. For any change, use step 8. If they want to choose stops again partway through, go to step 3: keep what is saved, and pitch the stops they already have along with new ones.

Check which tools are connected and use them. If any are missing and have not been offered, offer them once, after they answer the questions in step 2 and before you pitch stops, so that the rest of the plan can use them. Explain what each would do for this trip before you show a card to connect them. See references/tools-and-fallbacks.md.

- Notion: holds the trip as linked databases with map views. Fallback: files in a connected folder or project, then a page in this app, then downloads.
- Mapbox: shows places on an interactive map, and gives routes, travel times, and stop order. Fallback: Google Maps directions links, with no times stated.
- Expedia: finds hotels and flights. Fallback: web search and the provider's own site.
- Tripadvisor: gives hotel details, reviews, and comparisons. Fallback: web search, naming where each rating came from.

## 2. Complete the profile

Read the profile first, and skip what is already answered. For a narrow request, such as comparing two routes, ask only what it needs. See references/asking-questions.md for how to ask.

Begin with the third round of questions:

- How planned should it be? Offer all four: spontaneous, with a place to start, then ideas for where to go next; open, with every place to stay chosen and a list to choose from each day; anchored, with one or two fixed things on some days; or scheduled, with set times.
- How energetic? Relaxed, balanced, or full days. If people in the group differ, let them say so.
- How often are you happy to move? Stay put, with day trips; move once or twice; move every few nights; or decide as I go. The number of bases follows from this and the stops they choose.

In the same message, ask in words how many nights they have, if you do not know, and whether there is anything about food, health, or access to plan around. Ask about budget and currency in its own sentence, and say it is fine to skip it; see references/costs.md. Then pitch stops. Ask about the rest below only when the answer would change what you do next:

- Dates, and arrival and departure points. Look up the weather, crowds, closures, and ceremonies for those dates in each region, because the brief describes the whole year
- Who is going, and where their energy or interests differ
- Whether threads should shape the route, or enrich a route chosen for other reasons

## 3. Pitch stops

People choose places, not routes, so help them fall for some stops before you connect them. Pitch five to eight, more than they have time for, drawn from the regions and threads they chose and checked against their dates. Include one they would not expect. If the whole trip fits in one place, pitch neighborhoods to stay in and day trips instead. If they have already named a stop, include it, and do not make them choose it again.

Pitch each one in about 60 words, with a photo:

- Its name, where it is on the region map, and what it is in a few plain words
- What it is like to be there: what they would wake up to, eat, hear, and do
- Which of their threads they could follow there
- How many nights it deserves, or whether it works better as a visit
- Who might not like it, or what makes it hard

Choose photos that show what it is like to be there, not only its most famous sight. See references/images.md for keeping a copy and giving credit. If you can run helpers in parallel, have them find the photos while you research the stops.

Save each pitch as a stop with the status idea: the pitch as its purpose, with its region, coordinates, photo, and photo credit. A card with a photo and no pitch is not finished. Then show the stops in one place, using the first of these that works:

1. **Notion:** a gallery of photo cards. Follow references/notion-setup.md.
2. **A page in this app, or a file:** save the records and photos in the trip folder, run scripts/build_gallery.py, and publish or share the page it makes. If you cannot run scripts, make a page with the same cards.
3. **The conversation:** one stop at a time, with its name, its photo or a link to photos, and its pitch.

Send photos only with the name and pitch of the stop they show. Do not send a group of photos on its own, and do not show the results of an image search in place of a pitch.

In the message, show all the stops on one map in the conversation. See "Show the stops" in references/maps.md. Then link to the gallery or page, and name each stop with a few words on what it is, so that they can still choose if the photos do not load. The gallery is for looking, and the conversation is for deciding: do not add checkboxes, votes, or other fields for choosing. If they mark choices there anyway, read them, and confirm them here.

Then ask two questions, each allowing several answers, with the same stops in both:

- Where would you love to stay?
- Which would you like to see without staying?

Anything they leave out is a no for now. The pitches are in the gallery, page, or message, so an option needs only the stop's name and a few words. If there are more stops than one question can hold, split them by region.

- **Stay:** set the stop to shortlisted.
- **See:** save it as a place with the status shortlisted, and set the stop to skipped, so that it can become a day trip or a break on a drive.
- **No:** set the stop to skipped. Do not pitch it again unless their plans change.

If they choose fewer than the trip needs, build with those and suggest one more only if the route needs it. If they want to see more, pitch a few others.

## 4. Shape routes

Build routes only from the stops they chose. A route tests what fits: the nights, the driving, and the order. Propose two or three that differ in a way they would notice, such as fewer moves or more coast. If only one makes sense, show that one and say why.

1. Say in one sentence which route you would pick, and why.
2. Show a map of each route in the conversation, with its stops numbered in order and the nights at each. See "Show a route" in references/maps.md. Do not put routes in a table.
3. Under each map, give the route a plain name, its stops with their nights, and the places they wanted to see, each as a day trip from a stop or a break on a drive. Then give the hardest travel day, with a time you have looked up, and the main trade-off in one sentence.
4. Say what did not fit, and why. Offer it as a visit if that would work: "Apoala adds a long drive for one night, so I've made it a day trip." Never drop something they chose without saying so.
5. Add only what would change the choice, such as a holiday that fills the coast. Put other travel times, food, and advice in the trip's records, and mention them when they matter.
6. Ask which route they want, as a question. In each option, give the route's name, its stops in order, and its main trade-off. Include "Mix or change these".

Save the chosen route: set its stops to planned, with their order, dates, and nights, and link each place to the stop it is visited from. Keep the stops they liked but could not fit as shortlisted. In Notion, show the chosen stops as a list by date from now on, and keep the gallery for choosing.

If they want the trip spontaneous, do not propose full routes. From the stops they chose, suggest the best one to start with, and save it as planned with its dates. Keep the others as ideas without dates. For each, say how long it takes to get there from the first base and from the others, with times you have looked up, and save that with the stop. Say plainly if beds, buses, or permits sell out on their dates, name what is worth booking ahead, and leave the choice to them. Remind them of any fixed return, and which places are close enough to it for a last night.

## 5. Start the itinerary, then go stop by stop

Write the first itinerary as soon as they choose a route or a first stop: the stops, dates, and drives, with a short list at the top of what is still to decide. Share the link. From then on, update it after every decision, so that it is always the current plan. In Notion, follow "Build the itinerary" in references/notion-setup.md.

Then lead them through the rest. Settle lodging for every stop first, because it decides what is nearby and can sell out. Then fill each stop with things to do. Take one stop at a time, in date order, unless one is likely to sell out sooner. At each step, show the options, ask one question, save the answer, update the itinerary, and go on to the next stop. Always let them skip, leave a stop open, or stop for now. When they come back, read the records, say in one line where things stand, and continue with the first thing still to decide.

**Ideas along the way.** They will mention places at any time. Save each one as a place with the status idea, under the nearest stop, with its coordinates and who suggested it. Say so in one line, then return to the question you were on. Interrupt only if the idea would change the route, or must be booked soon. Include saved ideas when you reach that stop, and do not ask about one they have already said yes to. If it is far from every stop, say so, and ask whether it is worth a change.

### Places to stay

For the stop you are on, find three to five that suit the profile and are free on their dates. If the trip is spontaneous, do this for the first stop only.

- Save each as a place with the category lodging and the status shortlisted. Fill in its stop, coordinates, cost, cost notes, rating, link, and an about line: the setting, who it suits, and the main drawback.
- Follow references/costs.md. The cost is the total for their dates in their currency, and the cost notes give the nightly price, what it leaves out, other room types, and the dates. Check whether a tool's price is for one night or the whole stay. Tripadvisor gives the whole stay, before taxes.
- Give the number of reviews with every rating, and where it came from. A rating from a handful of reviews says little, so say that. Do not let a booking site's ranking stand in for a recommendation.
- Mark each need as unconfirmed until the property confirms it.
- Small places may not be on booking sites. Look for community cabins and family guesthouses too, and say how to contact them. If you find fewer than three, show what you found.

Show them together, on a map and as a list. A hotel tool's own cards usually show photos, prices, and a map, so use those in the conversation. In Notion, link to the "Lodging" and "Lodging map" views. With files, if you have no hotel cards to show, run scripts/build_gallery.py with --lodging and the stop's id, and share the page it makes. Do not save photos from booking or review sites unless their terms clearly allow it. Link to the listing instead.

Then ask which one they prefer, with the total for their dates, setting, and main drawback in each option. Include "Show me others" and "Leave this open". Set the one they choose to planned, link it as the stop's lodging, and tell them how to book and how soon. Keep the others shortlisted until it is booked, as backups, and set any they reject to skipped.

## 6. Fill each stop

Gather more options than there is time for, starting with the places they chose to see and the ideas they mentioned, and including a few worth a stop along each drive. Link an option to a thread when the link is real; rest, food, and fun need no thread. For each, save an about line, coordinates, effort, rough duration, cost and cost notes, link, source, and date checked, and a photo for the ones you most recommend if its license allows it. Look the coordinates up, for lodging too, because a place without them cannot appear on a map. If you cannot find them, say which places are missing.

For each stop, pitch six to ten, in one line each, with a mix of kinds and efforts. Show them on a map with the lodging, and in Notion link to the "Things to do" gallery. With files, run scripts/build_gallery.py with --things and the stop's id, and share that page. Then ask two questions, each allowing several answers:

- Which are must-dos? Set these to planned.
- Which are maybes? Set these to shortlisted. Leave the rest as ideas.

Then shape the stop by its firmness, and show it that way in the itinerary:

- Spontaneous trips: treat the first base as open. For each place they could go next, save only a few highlights until they choose it. Then give it dates, set it to planned, and fill it like any other stop.
- Open: lodging, plus a menu of options sorted by category. No daily schedule.
- Anchored: one or two fixed things on some days. The rest stays a menu.
- Scheduled: a sequence for each day, with times, travel, and meals. Draft all the days for a stop, show them, then ask what to change.

Stops in one trip can differ, such as a scheduled city and an open beach. Offer that when it would suit them, and change a stop's structure whenever they ask.

In every case:

- Date anything that must be booked or only happens on certain days.
- Leave at least one half-day free in every three days, unless they decline.
- When companions differ, plan a shared start or end and separate middles.
- Link a few saved media items to the stop where they fit best, such as an album for a long drive or a film for a first evening. Show them in the itinerary as suggestions, without a time.

When the records are in files, they are the source for everything else, so save every decision there first. Then run scripts/check_trip.py, fix what it reports, and run scripts/build_itinerary.py. On that page, each stop has two tabs, Things to do and Schedule, and the stop's firmness decides which one shows first. Link the traveler to the itinerary it makes, or publish it again at the same address.

### Keep the budget current

After each choice that changes the cost, update the budget as references/costs.md says. With files, run scripts/build_budget.py and share budget.html. In Notion, refresh the summary in the Trip profile. Tell them the total and what is left when they have a target, or when they ask.

## 7. Check on a map

Show each stop's places on a real map, and test each planned day or cluster. See references/maps.md.

- Check the order, the driving time, and what lies along the way.
- Flag any leg over 90 minutes, and any day with more than three hours of driving.
- Compare times on mountain, island, or rural roads with a second source.
- Never state a travel time you did not look up.

## 8. Revise

The trip will change many times. On each change:

1. If goals, dates, or needs changed, update the profile.
2. Update the existing records. Do not create a second copy of a place. Mark dropped places skipped rather than deleting them.
3. Check what the change affects: nights, route, bookings, and linked days.
4. Update the itinerary from the records: in Notion, the views follow the records, so refresh the text and "Still to decide"; for files, run scripts/build_itinerary.py.
5. Say briefly what changed and what is now open or unconfirmed.

If they edited the itinerary themselves, follow "Keep it in sync" in references/trip-repository.md before making other changes.

## 9. Export

Offer a Google Maps export, as a question, when the bases settle, and again before departure.

1. If the records are not in files, write a temporary copy in the file format.
2. Run scripts/check_trip.py, and fix any errors in the original records.
3. Run scripts/export_kml.py. Write the files by hand only if you cannot run scripts, and take every pin from the records.
4. Give them the import steps in references/maps.md, and say that later changes need a new export.

## Care

- Do not book, pay, or message a property. Prepare the details and let them do it.
- Set booked only when they say so or a confirmation shows it.
- Check official sources for entry rules, closures, and hazards, and give the date checked.
- Keep private needs out of maps and anything shared with others.

## Hand off

When the bases are booked, or before departure, offer field sheets from field-companion. List any saved media to borrow or download while they have good signal.
