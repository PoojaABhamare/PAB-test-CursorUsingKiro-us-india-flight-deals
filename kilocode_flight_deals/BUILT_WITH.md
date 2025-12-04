# Built With – Kilocode Flight Deals

- Primary AI tool: Kilocode (free tier, small prompts)
- Supporting tools: Cursor (editor), Streamlit, SQLite
- Data: `flights.db` (US–India routes, synthetic or scraped)

## Scope

This folder contains a **fresh implementation** of the flight deals dashboard,
separate from `cursor_flight_deals/`, to compare:

- Project structure
- Development workflow
- Code quality and readability
- Refactoring experience

## Features

- Origin / destination filters
- Flights table view
- Price over time (departure_date vs price_usd)
- KPIs: min / avg / max USD price
- Airline average price comparison
- Stops distribution
