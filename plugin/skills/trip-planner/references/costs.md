# Costs and budget

Help them decide with prices they can compare. Some travelers do not watch costs, so the budget is optional. Costs are recorded either way.

## Ask

Ask when planning starts, in words, and make it easy to skip: "Is there a budget to plan around, and in which currency? It is fine to skip." Take a total, a rough level, or nothing. Suggest the currency from what you know, such as where they are traveling from, and confirm it. Do not press, and do not ask again if they skip.

Save it in the profile under Budget, one item to a line, leaving out what you do not know:

    Currency: USD
    Target: 2500
    Limit: firm
    Daily allowance: 80
    Rate: 1 USD = 16300 IDR, (source), (date)

Target covers the whole trip for the whole group, including travel to get there unless they say otherwise. Limit is firm or flexible. The daily allowance is for the whole group, for everyday meals, local rides, and small things, and is counted once per night. Suggest a figure from sources for that place, say what it assumes, and let them change it. With no allowance, say that totals leave these out.

## Record

Give every place a cost when you save it, including flights, car hire, permits, and levies, saved as places.

- cost, cost_low, and cost_high are plain numbers in their currency, for the whole group and the whole stay or visit. No symbols or commas.
- cost is the estimate for the option they would most likely take, such as one room type. 0 means free. Leave it blank when you have not found a price. Never fill it with a guess.
- cost_low and cost_high are for a price that is still open, such as room types, seasons, or unconfirmed fees. Clear them once the price is certain.
- cost_notes says how you got there: the local price, per night or per person, what it leaves out, the other choices, and the date checked. Such as "Garden room, IDR 650,000 a night for 3 nights, before 21% tax. Pool room IDR 900,000. Checked 2027-03-01."
- Give an everyday meal the cost 0 and the note "In the daily allowance". Give a meal its own cost when it is beyond that, such as a cooking class or a special dinner.
- Once something is booked, replace the estimate with the amount they are paying, if they tell you or a confirmation shows it.

## Convert

Show prices in their currency, with the local price beside it where it helps. Look up the exchange rate, never recall it, and save it under Rate with its source and date. Use one rate across the trip so that options compare fairly, and say that their card or bank may charge differently. If you cannot look one up, give the local price, leave cost blank, and say why. If the rate is more than a few weeks old, check it again and update the costs.

## Choose lodging

- Compare the total for their dates, with taxes, fees, parking, and breakfast on the same basis. Say what you could not check.
- With a target, say what each option leaves for the rest of the trip. Show a range of prices, with at most one over budget, and label it. With a firm limit, leave out what would break it, and say if nothing suitable fits.
- Count what the location costs or saves, such as taxis into town twice a day.
- State the trade-off plainly: "US$120 more for three nights, and you can walk to dinner."
- The cheapest is not the answer by default. Weigh it with their needs, the setting, and reviews.

## Show the budget

The total counts places that are planned, booked, or done, plus the daily allowance. Always say how many of those have no cost yet, because the total is short by that much. With a target, say what is left or how far over, and when only the high end goes over. If the plan goes over, say so as soon as it does, and offer one or two changes that would fix it.

- In files, run scripts/build_budget.py, which writes budget.html.
- In Notion, keep a short summary under Budget in the Trip profile: target, total and its range, booked, what is left, and what has no cost yet. Update it when plans change. To get the figures, write a temporary copy of the records and profile in the file format and run scripts/build_budget.py. The "Budget" views show costs by stop and by category.

If you cannot run scripts, add the figures up carefully and show the sum.

The budget is private. Leave it out of maps and anything shared with others.
