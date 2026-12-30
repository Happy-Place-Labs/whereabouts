# The region map

Draw this map with scripts/draw_map.py if you can run scripts. It puts real, shaded terrain under your regions, and takes about ten seconds. If you cannot run scripts, or it stops with "No terrain map", draw the flat map described at the end. Either one is a finished map, so never hold up the brief or an answer for this one.

## When to draw it

- **For a brief:** once, after the text is saved. Run it in the background if you can.
- **For a route, without a map tool:** once for each route you show.
- **Never** to answer a question. Use the map you already have.

## Write the spec

Save a JSON file like this one. Every point is [longitude, latitude], looked up and not guessed.

{
  "title": "The three regions of Sado Island",
  "bounds": [138.2, 37.78, 138.6, 38.35],
  "regions": [
    {"name": "Osado Mountains", "points": [[138.35, 38.12], [138.26, 38.06], [138.45, 38.25], [138.245, 37.985]]},
    {"name": "Kuninaka Plain", "points": [[138.37, 38.02], [138.32, 37.99], [138.43, 38.06]]},
    {"name": "Kosado Hills", "points": [[138.46, 37.96], [138.36, 37.89], [138.27, 37.82], [138.54, 38.075]]}
  ],
  "places": [
    {"name": "Ryotsu", "at": [138.4381, 38.0817]},
    {"name": "Mount Kinpoku", "at": [138.3498, 38.1038], "kind": "peak"},
    {"name": "Lake Kamo", "at": [138.4344, 38.0655], "kind": "lake"}
  ]
}

- **bounds:** west, south, east, north, around the whole place. A margin is added.
- **regions:** the same names as the text. Each spreads out from its points over similar ground, and stops where the land changes. Give three to six points: one in the middle, and one near each far end. An island or a stretch of coast needs a point of its own. A narrow valley or a single town is a place, not a region.
- **places:** four to eight, and only ones the text names. More than that will crowd the map.
- **outside:** optional points on neighboring land that is not part of the place, such as Java beside Bali. It is drawn in gray.
- **inland:** set this to true if the map has no sea.
- **color:** optional for each region, such as "#748c4a". Leave it out for a set that goes together.
- **stops and route:** for a route map. Stops are [{"name": "Lake Kamo", "at": [138.43, 38.06], "note": "3 nights"}], in order. The route is a list of points along the way. If they do not come from a map tool, use the stops themselves, and say in the caption that the line shows the order and not the roads. Keep the same bounds, regions, and colors as the brief's map.

## Run it

    python3 scripts/draw_map.py <spec.json> <trip-folder>/regions.svg

It downloads elevation and coastline for the area, and sends nothing else. Then it prints each region's share of the land, any label that needs attention, and a small picture made of letters. Look at the letters. Approximate edges are fine, so one run is usually enough. Run it again, once, only if the map would mislead someone, such as a region that covers a town the text puts in another. Add a point for the right region there.

Do not open the SVG as text or paste it into a message, because the picture inside it is very long. Upload it, link to it, or show it as a file. If this app can only show drawings that you write out yourself, leave the map out of the conversation and link to the brief.

Put the credit in the caption as well: "Elevation from [Mapzen Terrain Tiles](https://github.com/tilezen/joerd/blob/master/docs/attribution.md). Coastline © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Region edges are approximate." Leave out the coastline if the map is inland, or if the script says it did not arrive.

## Put it in Notion

Upload a PNG to Notion, not the SVG, because an SVG can snap back to its own size when someone resizes it. Keep the SVG as the original.

1. Render the SVG at twice the `width` and `height` in its `<svg>` tag. Use a tool you already have, such as `rsvg-convert -z 2 map.svg -o map.png`, or a headless browser:

       chrome --headless --hide-scrollbars --force-device-scale-factor=2 --window-size={width},{height} --screenshot=map.png file:///{full path}/map.svg

   Do not use ImageMagick's own SVG reader, which can fail on the labels.
2. Look at the PNG before you upload it. Check that no label or edge is cut off.
3. If Notion will not take a file that large, render it again at the SVG's own size.

If nothing here can make a PNG, upload the SVG.

## The flat map

Write an SVG yourself. Give the `<svg>` tag a `width` and `height` as well as a `viewBox`, so that pages such as Notion know its size. Take the coastline or boundary from real map data, such as OpenStreetMap, and credit it. Never draw an outline from memory. If you cannot get real data, use a found map. Give each region its own color, and label the regions, landforms, towns, peaks, and lakes you name most. Draw the region edges from the terrain, and say in the caption that they are approximate. Fix any labels that overlap.
