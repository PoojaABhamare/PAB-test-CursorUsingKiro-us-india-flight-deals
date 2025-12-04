"""
Streamlit dashboard application for US-India flight deals.

This module provides a web-based dashboard for visualizing and exploring
flight deal data. Reads from SQLite database.
"""

from pathlib import Path
from datetime import datetime

import pandas as pd
import numpy as np
import streamlit as st
from sqlalchemy import create_engine

import sys
# Add project root to path to import from src.pipeline
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))
from src.pipeline.load_excel_to_db import run_pipeline



@st.cache_data(ttl=60)  # Cache for 60 seconds to allow refresh after ETL
def load_flight_data():
    """
    Load flight data from SQLite database.

    Returns:
        pandas DataFrame with flight data
    """
    # Get project root directory
    project_root = Path(__file__).parent.parent.parent
    db_path = project_root / "flights.db"
    
    # Create SQLite connection URL
    database_url = f"sqlite:///{db_path}"
    
    # Create engine
    engine = create_engine(database_url, echo=False)
    
    # Query all flights from database using pandas read_sql
    query = "SELECT * FROM flights"
    df = pd.read_sql(query, engine)
    
    # Convert date columns to datetime (they come as date objects from SQLite)
    df["departure_date"] = pd.to_datetime(df["departure_date"], errors='coerce')
    df["return_date"] = pd.to_datetime(df["return_date"], errors='coerce')
    
    # Drop rows with invalid dates (NaT values)
    df = df.dropna(subset=['departure_date', 'return_date'])
    
    return df


def apply_filters(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply sidebar filters to the flights DataFrame.
    """
    st.sidebar.header("Filters")

    # Helpful hint in sidebar
    st.sidebar.caption(
        "Tip: start broad, then narrow down.\n"
        "Reset filters if no flights are returned."
    )

    # Handle empty dataframe - show message but still return empty
    if df.empty:
        st.sidebar.warning("No data available. Please reload data from Excel.")
        return df

    # Origin filter (multiselect)
    unique_origins = sorted(df["origin"].unique())
    selected_origins = st.sidebar.multiselect(
        "Origin airport",
        options=unique_origins,
        default=unique_origins if len(unique_origins) > 0 else [],
    )

    # Destination filter (multiselect)
    unique_destinations = sorted(df["destination"].unique())
    selected_destinations = st.sidebar.multiselect(
        "Destination airport",
        options=unique_destinations,
        default=unique_destinations if len(unique_destinations) > 0 else [],
    )

    # Departure date range filter
    # Filter out NaT values before getting min/max
    valid_dates = df["departure_date"].dropna()
    if len(valid_dates) > 0:
        min_date = valid_dates.min().date()
        max_date = valid_dates.max().date()
    else:
        # Fallback if no valid dates (shouldn't happen, but safe)
        from datetime import date as date_type
        min_date = date_type.today()
        max_date = date_type.today()
    
    date_range = st.sidebar.date_input(
        "Departure date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    # Max price filter (slider)
    if len(df) > 0 and "price_usd" in df.columns:
        min_price = int(df["price_usd"].min())
        max_price = int(df["price_usd"].max())
        selected_max_price = st.sidebar.slider(
            "Maximum price (USD)",
            min_value=min_price,
            max_value=max_price,
            value=max_price,
            step=50,
        )
    else:
        selected_max_price = float('inf')

    # Apply filters
    filtered_df = df.copy()

    # Only apply filters if selections are made (non-empty)
    if selected_origins and len(selected_origins) > 0:
        filtered_df = filtered_df[filtered_df["origin"].isin(selected_origins)]

    if selected_destinations and len(selected_destinations) > 0:
        filtered_df = filtered_df[
            filtered_df["destination"].isin(selected_destinations)
        ]

    if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
        start_date = pd.to_datetime(date_range[0])
        end_date = pd.to_datetime(date_range[1])
        filtered_df = filtered_df[
            (filtered_df["departure_date"] >= start_date)
            & (filtered_df["departure_date"] <= end_date)
        ]

    if selected_max_price != float('inf'):
        filtered_df = filtered_df[filtered_df["price_usd"] <= selected_max_price]

    return filtered_df


def render_kpis(filtered_df: pd.DataFrame):
    """
    Show high-level KPIs to make the dashboard feel more real.
    """
    st.markdown("### Key metrics")

    if filtered_df.empty:
        st.caption("No flights for the current filter combination.")
        return

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Cheapest fare",
            f"${int(filtered_df['price_usd'].min()):,}",
        )

    with col2:
        st.metric(
            "Average fare",
            f"${int(filtered_df['price_usd'].mean()):,}",
        )

    with col3:
        st.metric(
            "Available flights",
            f"{len(filtered_df):,}",
        )


def render_best_airline_insight(filtered_df: pd.DataFrame):
    """
    Display the best airline based on average rating in the filtered dataset.
    
    Computes average rating per airline and displays an info card showing
    which airline has the highest average rating in the current filtered view.
    
    Args:
        filtered_df: Filtered pandas DataFrame with flight data
    """
    if filtered_df.empty:
        return
    
    # Check if rating column exists
    if 'rating' not in filtered_df.columns:
        return
    
    # Compute average rating per airline
    airline_ratings = filtered_df.groupby('airline')['rating'].mean().reset_index()
    airline_ratings = airline_ratings.sort_values('rating', ascending=False)
    
    if airline_ratings.empty:
        return
    
    # Get the top airline
    top_airline = airline_ratings.iloc[0]
    airline_name = top_airline['airline']
    avg_rating = top_airline['rating']
    
    # Display the insight
    st.info(
        f"⭐ Based on current filters, **{airline_name}** has the highest average rating "
        f"(**{avg_rating:.1f}/5**)."
    )


def render_route_of_the_day(filtered_df: pd.DataFrame):
    """
    Display a 'route of the day' style card based on the cheapest flight
    in the filtered dataset.
    """
    st.markdown("### Route of the day")

    if filtered_df.empty:
        st.info(
            "No route to highlight for the current filters. "
            "Try widening your search to see route insights."
        )
        return

    # Pick the cheapest flight as 'route of the day'
    best_flight = filtered_df.sort_values("price_usd", ascending=True).iloc[0]

    origin = best_flight["origin"]
    destination = best_flight["destination"]
    airline = best_flight["airline"]
    price = int(best_flight["price_usd"])
    dep_date = best_flight["departure_date"].strftime("%Y-%m-%d")
    stops = int(best_flight["stops"])

    stops_label = "Non-stop" if stops == 0 else f"{stops} stop(s)"

    with st.container():
        st.success(
            f"**{origin} → {destination}** on **{airline}**\n\n"
            f"- Departure: **{dep_date}**\n"
            f"- Estimated fare: **${price:,}**\n"
            f"- Journey type: **{stops_label}**\n\n"
            "_Shown based on the cheapest option in the current filtered view._"
        )


def render_main_table(filtered_df: pd.DataFrame):
    """
    Show the main flights table with nice formatting.
    """
    st.markdown("### Detailed results")

    if filtered_df.empty:
        st.warning(
            "No flights match the selected filters. "
            "Please adjust your filter criteria."
        )
        return

    display_df = filtered_df.copy()
    display_df["departure_date"] = display_df["departure_date"].dt.strftime("%Y-%m-%d")
    display_df["return_date"] = display_df["return_date"].dt.strftime("%Y-%m-%d")

    st.dataframe(
        display_df[
            [
                "flight_id",
                "origin",
                "destination",
                "departure_date",
                "return_date",
                "airline",
                "price_usd",
                "stops",
                "fare_class",
            ]
        ],
        use_container_width=True,
    )


def render_charts(filtered_df: pd.DataFrame):
    """
    Render multiple informative charts: trend, distribution, airline comparison.
    """
    if filtered_df.empty:
        return

    st.markdown("### Price insights")

    col1, col2 = st.columns(2)

    # Line chart: Average price by departure date (lavender theme)
    with col1:
        st.markdown("**Average price by departure date**")
        price_by_date = (
            filtered_df.groupby("departure_date")["price_usd"]
            .mean()
            .reset_index()
            .sort_values("departure_date")
        )
        if not price_by_date.empty:
            price_by_date = price_by_date.set_index("departure_date")
            st.line_chart(price_by_date["price_usd"])
        else:
            st.caption("Not enough data to show this chart.")

    # Bar chart: Average price by airline (lavender theme)
    with col2:
        st.markdown("**Average price by airline**")
        price_by_airline = (
            filtered_df.groupby("airline")["price_usd"]
            .mean()
            .reset_index()
            .sort_values("price_usd")
        )
        if not price_by_airline.empty:
            price_by_airline = price_by_airline.set_index("airline")
            st.bar_chart(price_by_airline["price_usd"])
        else:
            st.caption("Not enough data to show this chart.")

    st.markdown("**Price distribution (all flights in view)**")
    price_distribution = filtered_df[["price_usd"]].sort_values("price_usd")
    st.area_chart(price_distribution)


def render_route_heatmap(filtered_df: pd.DataFrame):
    """
    Display a heatmap showing average price by origin × destination.
    """
    if filtered_df.empty:
        return
    
    st.markdown("---")
    st.markdown("### Route Price Overview (Heatmap)")
    
    # Compute average price by origin × destination
    route_prices = (
        filtered_df.groupby(['origin', 'destination'])['price_usd']
        .mean()
        .reset_index()
    )
    
    if route_prices.empty:
        st.caption("Not enough data to show route heatmap.")
        return
    
    # Create pivot table for heatmap
    heatmap_data = route_prices.pivot(
        index='origin',
        columns='destination',
        values='price_usd'
    )
    
    # Fill NaN values with 0 for display (or could use a different strategy)
    heatmap_data = heatmap_data.fillna(0)
    
    # Display as styled dataframe with gradient background
    # Format numbers for better readability
    try:
        # Try to use gradient background (requires matplotlib)
        styled_heatmap = heatmap_data.style.format('${:.0f}').background_gradient(
            cmap='RdYlGn_r', 
            axis=None,
            vmin=heatmap_data.min().min() if not heatmap_data.empty else 0,
            vmax=heatmap_data.max().max() if not heatmap_data.empty else 1000
        )
        st.dataframe(
            styled_heatmap,
            use_container_width=True
        )
        st.caption("Average price (USD) by route. Red indicates higher prices, green indicates lower prices.")
    except (ImportError, AttributeError) as e:
        # Fallback: display formatted table without gradient if matplotlib is not available
        formatted_heatmap = heatmap_data.copy()
        for col in formatted_heatmap.columns:
            formatted_heatmap[col] = formatted_heatmap[col].apply(
                lambda x: f'${x:.0f}' if pd.notna(x) and x != 0 else '-'
            )
        st.dataframe(
            formatted_heatmap,
            use_container_width=True
        )
        st.caption("Average price (USD) by route. Install matplotlib for color-coded heatmap visualization.")


def render_best_day_to_fly(filtered_df: pd.DataFrame):
    """
    Display average price by day of week to identify best days to fly.
    """
    if filtered_df.empty:
        return
    
    st.markdown("---")
    st.markdown("### Best Day to Fly (Avg Price by Weekday)")
    
    # Convert departure_date to day of week
    df_with_dow = filtered_df.copy()
    df_with_dow['day_of_week'] = df_with_dow['departure_date'].dt.day_name()
    
    # Define day order for proper sorting
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    df_with_dow['day_of_week'] = pd.Categorical(
        df_with_dow['day_of_week'],
        categories=day_order,
        ordered=True
    )
    
    # Group by day of week and compute average price
    price_by_day = (
        df_with_dow.groupby('day_of_week')['price_usd']
        .mean()
        .reset_index()
        .sort_values('day_of_week')
    )
    
    if price_by_day.empty:
        st.caption("Not enough data to show day-of-week analysis.")
        return
    
    # Create bar chart
    price_by_day = price_by_day.set_index('day_of_week')
    st.bar_chart(price_by_day['price_usd'])
    st.caption("Lower prices indicate better days to fly. Consider booking on days with lower average prices.")


def render_airline_comparison(filtered_df: pd.DataFrame):
    """
    Display airline comparison showing average price vs average rating.
    """
    if filtered_df.empty:
        return
    
    st.markdown("---")
    st.markdown("### Airline Comparison: Price vs. Rating")
    
    # Check if rating column exists
    if 'rating' not in filtered_df.columns:
        st.caption("Rating data not available for comparison.")
        return
    
    # Compute per-airline metrics
    airline_metrics = (
        filtered_df.groupby('airline')
        .agg({
            'price_usd': 'mean',
            'rating': 'mean'
        })
        .reset_index()
        .round(2)
    )
    
    if airline_metrics.empty:
        st.caption("Not enough data to show airline comparison.")
        return
    
    # Display side-by-side bar charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Average Price by Airline**")
        price_chart = airline_metrics[['airline', 'price_usd']].set_index('airline')
        price_chart = price_chart.sort_values('price_usd')
        st.bar_chart(price_chart['price_usd'])
        st.caption("Average price in USD")
    
    with col2:
        st.markdown("**Average Rating by Airline**")
        rating_chart = airline_metrics[['airline', 'rating']].set_index('airline')
        rating_chart = rating_chart.sort_values('rating', ascending=False)
        st.bar_chart(rating_chart['rating'])
        st.caption("Average rating (out of 5.0)")
    
    # Also show a summary table
    st.markdown("**Summary Table**")
    display_metrics = airline_metrics.copy()
    display_metrics.columns = ['Airline', 'Avg Price (USD)', 'Avg Rating']
    display_metrics = display_metrics.sort_values('Avg Rating', ascending=False)
    st.dataframe(display_metrics, use_container_width=True)
    st.caption("Compare airlines by both price and rating to find the best value.")


def render_fare_class_breakdown(filtered_df: pd.DataFrame):
    """
    Display fare class distribution as a pie or bar chart.
    """
    if filtered_df.empty:
        return
    
    st.markdown("---")
    st.markdown("### Fare Class Distribution")
    
    # Count flights by fare class
    fare_class_counts = (
        filtered_df['fare_class']
        .value_counts()
        .reset_index()
    )
    fare_class_counts.columns = ['fare_class', 'count']
    
    if fare_class_counts.empty:
        st.caption("Not enough data to show fare class distribution.")
        return
    
    # Display as bar chart (more readable than pie for this use case)
    col1, col2 = st.columns([2, 1])
    
    with col1:
        fare_class_chart = fare_class_counts.set_index('fare_class')
        st.bar_chart(fare_class_chart['count'])
        st.caption("Number of flights available by fare class")
    
    with col2:
        # Show percentages
        total = fare_class_counts['count'].sum()
        fare_class_counts['percentage'] = (fare_class_counts['count'] / total * 100).round(1)
        st.dataframe(
            fare_class_counts[['fare_class', 'count', 'percentage']],
            use_container_width=True,
            hide_index=True
        )


# Removed custom CSS - using default Streamlit theme


def inject_travel_music(music_enabled: bool = False):
    """
    Inject background music with travel theme.
    Uses a royalty-free travel-inspired music URL.
    Note: For production, replace with your own hosted music file.
    """
    if not music_enabled:
        return
    
    # Use a royalty-free travel music URL
    # Replace this with your own travel-themed music file URL
    # Examples: YouTube audio, SoundCloud, or self-hosted file
    travel_music_url = "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3"
    
    st.markdown(f"""
    <audio id="travel-bgm" loop style="display: none;">
        <source src="{travel_music_url}" type="audio/mpeg">
        Your browser does not support the audio element.
    </audio>
    <script>
        (function() {{
            var audio = document.getElementById('travel-bgm');
            if (audio) {{
                audio.volume = 0.2; // Set volume to 20% for background music
                // Try to play on user interaction
                var playAudio = function() {{
                    audio.play().catch(function(error) {{
                        console.log('Audio play failed:', error);
                    }});
                }};
                // Play on any user interaction
                document.addEventListener('click', playAudio, {{ once: true }});
                document.addEventListener('touchstart', playAudio, {{ once: true }});
            }}
        }})();
    </script>
    """, unsafe_allow_html=True)


def main():
    """
    Main Streamlit application entry point.

    Sets up the dashboard UI with filters, charts, and data tables
    for exploring flight deals.
    """
    st.set_page_config(
        page_title="US–India Flight Deals",
        page_icon="✈️",
        layout="wide",
    )

    # Title + subtitle
    st.title("✈️ US–India Flight Deals Dashboard")
    st.markdown(
        "An interactive view of synthetic US → India flight deals. "
        "Use this as a template for real pricing, availability, and ratings data."
    )

    # Quick insight / business context
    st.subheader("Quick insight")
    st.info(
        "✨ Demo insight: In many real-world reviews, airlines like **Emirates** "
        "and **Qatar Airways** are often praised for comfort and overall "
        "experience on long-haul US → India routes. "
        "This dashboard currently uses synthetic data, but the same layout "
        "could be wired to live ratings and booking systems."
    )

    with st.sidebar:
        st.markdown("### Data controls")
        if st.button("🔄 Reload data from Excel"):
            # Compute the Excel path relative to this file / project
            project_root = Path(__file__).parent.parent.parent
            excel_path = project_root / "data" / "us_india_flights_sample.xlsx"

            with st.spinner("Running ETL pipeline (Excel → SQLite)…"):
                try:
                    run_pipeline(str(excel_path))
                    st.success("ETL completed successfully. Data reloaded from Excel.")
                    # Clear the cache so fresh data is loaded
                    load_flight_data.clear()
                    # Rerun the app so it reads fresh data from the DB
                    st.rerun()
                except Exception as e:
                    st.error(f"ETL failed: {e}")
        
        if st.button("🔄 Clear cache & reload"):
            load_flight_data.clear()
            st.success("Cache cleared. Reloading data...")
            st.rerun()

    # Load and filter data
    df = load_flight_data()
    filtered_df = apply_filters(df)

    # KPI row
    render_kpis(filtered_df)

    # Best airline insight
    render_best_airline_insight(filtered_df)

    # Route of the day card
    st.markdown("---")
    render_route_of_the_day(filtered_df)

    # Table + charts
    st.markdown("---")
    render_main_table(filtered_df)
    st.markdown("---")
    render_charts(filtered_df)
    
    # Additional analytics sections
    render_route_heatmap(filtered_df)
    render_best_day_to_fly(filtered_df)
    render_airline_comparison(filtered_df)
    render_fare_class_breakdown(filtered_df)

    # Small footer
    st.caption(
        "Prototype dashboard built with Streamlit, Cursor, and Kiro • "
        "Data shown here is synthetic and for demo purposes only."
    )


if __name__ == "__main__":
    main()
