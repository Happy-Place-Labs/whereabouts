# Whereabouts: Travel Guide

Get to know a place before you plan your days there. Whereabouts is a travel guide and trip planner that starts with the land itself: its geology and water, its plants and animals, and its peoples and history.

From there, it helps you find a few threads to follow, then builds your trip around them. Choose where to stay, see what it will cost in your own currency, map your routes, and keep your itinerary as open or as planned as you like. You’ll also get books, films, and music to bring the place alive, printable field sheets, and a journal for what you notice.

Works on its own in your chat, and with other optional plugins: Notion, Mapbox, Expedia, and Tripadvisor.

Free to use. Whereabouts is a set of self-contained skills that run within your chat, and Happy Place Labs doesn’t collect or store any of your data. Your trip is saved only where you choose to keep it.

Inspired by “Where You At?”, a 1981 bioregional quiz published in Coevolution Quarterly.

## Try it

- "Use Whereabouts to help me get to know Oaxaca before my trip in March."
- "Use Whereabouts to plan a week in Bali."
- "Use Whereabouts for ideas today. We're in Ubud, tired, and it's raining."

If you mention a trip without naming Whereabouts, it asks once whether you want to use it.

## What it does with your data

- **Writes a trip repository** (your profile, the brief, records, and a journal) to storage you choose: Notion, a folder or project, a page in the app you are using, or files you download. The profile can include private needs such as food or health requirements.
- **Runs local scripts** that check the trip records, build pages to read and choose from, and export a map file. They use only the Python standard library, read and write files in your trip folder, and make no network requests.
- **Runs one script that downloads map data** to draw a place's regions. It asks Amazon's public elevation tiles and OpenStreetMap for the area on the map, and sends nothing else about you or your trip. It keeps a temporary copy of the map data on the computer it runs on.
- **Sends queries to the tools you have connected**, such as web search, maps, and travel search. Those services handle the queries under their own terms.

## Skills

| Skill | Use it to |
| --- | --- |
| `place-briefing` | understand a place and find threads to follow |
| `trip-planner` | choose bases, build an itinerary, keep to a budget, and export it to Google Maps |
| `field-companion` | decide what to do today, print field sheets, and keep a journal |

## Help

- **It didn't start.** Say "Use Whereabouts" and name the place.
- **A place is missing from your map.** It has no coordinates saved. Ask for them to be added, then export the map again.
- **Your map is out of date.** The Google Maps file is a copy. Export it again after changes, and replace the old layer.

For anything else, [open an issue](https://github.com/Happy-Place-Labs/whereabouts/issues). Leave out private trip details, because issues are public.

## Development

See [the development notes](https://github.com/Happy-Place-Labs/whereabouts/blob/main/docs/development.md).

## License

[MIT](LICENSE)
