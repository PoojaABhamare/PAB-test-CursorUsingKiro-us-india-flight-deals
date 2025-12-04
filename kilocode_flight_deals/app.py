# kilocode_flight_deals/app.py

import streamlit as st
import pandas as pd

#from . import data_access as da  # uses the file we just created
import data_access as da

def main():
    st.set_page_config(page_title="Kilocode Flight Deals Dashboard", layout="wide")
    st.title("✈️ Kilocode Flight Deals Dashboard (v1)")

    st.write(
        "This is the **Kilocode-built** version of the US–India flight deals dashboard."
    )

    # Sidebar filters
    st.sidebar.header("Filters")

    try:
        origins = da.get_unique_origins()
        destinations = da.get_unique_destinations()
    except Exception as e:
        st.error(
            "Could not load origin/destination lists. "
            "Check that the `flights` table exists in flights.db."
        )
        st.exception(e)
        if st.checkbox("Show sample rows"):
            try:
                st.dataframe(da.get_sample_rows())
            except Exception as inner_e:
                st.error("Still could not read from database.")
                st.exception(inner_e)
        return

    origin = st.sidebar.selectbox("Origin", options=origins) if origins else None
    destination = (
        st.sidebar.selectbox("Destination", options=destinations)
        if destinations
        else None
    )

    if origin and destination:
        st.subheader(f"Flights from {origin} to {destination}")

        df = da.get_flights_for_route(origin, destination)

        if df.empty:
            st.warning("No flights found for this route.")
            return

        # Show table
        st.dataframe(df)

        airline_summary = da.get_airline_price_summary(origin, destination)
        if not airline_summary.empty:
            st.subheader("Average price by airline (USD)")
            st.bar_chart(
                airline_summary.set_index("airline")["avg_price_usd"]
            )
                # Stops distribution
        stops_dist = da.get_stops_distribution(origin, destination)
        if not stops_dist.empty:
            st.subheader("Number of flights by stops")
            st.bar_chart(stops_dist.set_index("stops")["num_flights"])
    

        # If a date + price columns exist, show a simple price-over-time chart
        if {"departure_date", "price_usd"}.issubset(df.columns):
            df["departure_date"] = pd.to_datetime(df["departure_date"], errors="coerce")
            df_sorted = df.dropna(subset=["departure_date"]).sort_values("departure_date")

            st.subheader("Price over time")
            st.line_chart(df_sorted.set_index("departure_date")["price_usd"])
            

        # Simple KPIs if price exists
        if "price_usd" in df.columns:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Cheapest fare", f"{df['price_usd'].min():.2f}")
            with col2:
                st.metric("Average fare", f"{df['price_usd'].mean():.2f}")
            with col3:
                st.metric("Most expensive fare", f"{df['price_usd'].max():.2f}")
    else:
        st.info("Select an origin and destination from the sidebar to see results.")
        st.subheader("Sample data")
        try:
            st.dataframe(da.get_sample_rows())
        except Exception as e:
            st.error(
                "Could not load sample data. Check that `flights.db` has a `flights` table."
            )
            st.exception(e)


if __name__ == "__main__":
    main()
