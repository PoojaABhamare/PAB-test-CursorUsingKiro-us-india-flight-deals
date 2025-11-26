# US–India Flight Deals Dashboard

A comprehensive flight deals analytics dashboard built with **Cursor**, **Kiro**, and **Streamlit**. This project demonstrates an end-to-end data pipeline from Excel data ingestion to interactive visualization.

## 📋 Project Overview

This dashboard provides an interactive view of US–India flight deals with real-time filtering, analytics, and insights. The project follows a clean ETL pipeline architecture:

**Excel → ETL → SQLite → Dashboard**

- **Data Source**: Excel file (`data/us_india_flights_sample.xlsx`)
- **ETL Pipeline**: Transforms and loads data into SQLite database
- **Dashboard**: Interactive Streamlit application with analytics and visualizations

## ✨ Features

### Core Functionality
- **Interactive Filters**: Filter flights by origin, destination, departure date range, and maximum price
- **Key Performance Indicators (KPIs)**:
  - Cheapest fare
  - Average fare
  - Available flight count

### Insights & Analytics
- **Route of the Day**: Highlights the cheapest flight option based on current filters
- **Best Airline Insight**: Shows the airline with the highest average rating for filtered data
- **Price Insights**:
  - Average price trends by departure date
  - Price distribution across airlines
  - Overall price distribution

### Advanced Analytics
- **Route Price Overview (Heatmap)**: Visual matrix showing average prices by origin × destination routes
- **Best Day to Fly**: Bar chart analyzing average prices by weekday to identify optimal booking days
- **Airline Comparison**: Side-by-side comparison of average price vs. rating across airlines
- **Fare Class Distribution**: Breakdown of available flights by fare class (Economy, Premium Economy, Business)

### Data Management
- **ETL Reload Button**: One-click data refresh from Excel file via dashboard interface
- **Cache Management**: Efficient data caching with manual cache clear option

## 🛠️ Tech Stack

- **Python 3.x**
- **Streamlit**: Web dashboard framework
- **SQLite**: Lightweight database
- **SQLAlchemy**: ORM for database operations
- **Pandas**: Data manipulation and analysis
- **Matplotlib**: Chart styling and heatmap visualization
- **NumPy**: Numerical computations

## 📁 Project Structure

```
.
├── data/
│   └── us_india_flights_sample.xlsx    # Source Excel data
├── src/
│   ├── pipeline/
│   │   └── load_excel_to_db.py         # ETL pipeline (Excel → SQLite)
│   ├── db/
│   │   ├── models.py                    # SQLAlchemy models (Flights table)
│   │   └── connection.py                # Database connection helpers
│   ├── dashboard/
│   │   └── app.py                       # Streamlit dashboard application
│   └── config/
│       └── config.py                    # Configuration management
├── kiro/                                 # Kiro project files
├── flights.db                            # SQLite database (generated)
├── requirements.txt                      # Python dependencies
└── README.md                             # This file
```

## 🚀 Getting Started

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Step-by-Step Setup

1. **Clone or navigate to the project directory**
   ```bash
   cd PAB-test-CursorUsingKiro-us-india-flight-deals
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**
   
   On macOS/Linux:
   ```bash
   source venv/bin/activate
   ```
   
   On Windows:
   ```bash
   venv\Scripts\activate
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the ETL pipeline (optional)**
   
   You can either:
   - Run the ETL manually:
     ```bash
     python src/pipeline/load_excel_to_db.py
     ```
   - Or use the "🔄 Reload data from Excel" button in the dashboard (recommended)

6. **Launch the Streamlit dashboard**
   ```bash
   streamlit run src/dashboard/app.py
   ```

7. **Access the dashboard**
   
   The dashboard will automatically open in your default web browser at `http://localhost:8501`

## 📊 Data Schema

The `flights` table contains the following columns:

- `flight_id` (String, Primary Key): Unique flight identifier
- `origin` (String): Origin airport code (e.g., JFK, SFO, ORD, LAX)
- `destination` (String): Destination airport code (e.g., BOM, DEL, BLR, HYD)
- `departure_date` (Date): Flight departure date
- `return_date` (Date): Flight return date
- `airline` (String): Airline name
- `price_usd` (Integer): Price in USD (400-2000)
- `stops` (Integer): Number of stops (0, 1, or 2)
- `fare_class` (String): Fare class (Economy, Premium Economy, Business)
- `rating` (Float): Airline rating (3.0-5.0)

## 🔄 ETL Pipeline

The ETL pipeline (`src/pipeline/load_excel_to_db.py`) performs:

1. **Extract**: Reads flight data from Excel file
2. **Transform**: 
   - Converts date columns to proper datetime format
   - Generates synthetic airline ratings based on airline (with realistic base ratings)
   - Validates and cleans data
3. **Load**: Inserts data into SQLite database, replacing existing records

### Running ETL Manually

```bash
python src/pipeline/load_excel_to_db.py
```

The pipeline will:
- Read from `data/us_india_flights_sample.xlsx`
- Create/update `flights.db` in the project root
- Display progress and completion status

## 🎯 Usage

### Using the Dashboard

1. **Apply Filters**: Use the sidebar to filter flights by:
   - Origin airports (multiselect)
   - Destination airports (multiselect)
   - Departure date range
   - Maximum price (slider)

2. **View Insights**: 
   - Check KPIs at the top
   - Review "Route of the Day" for best deals
   - See "Best Airline" insight based on ratings

3. **Explore Analytics**:
   - Scroll down to view heatmaps, charts, and breakdowns
   - All analytics update dynamically based on your filters

4. **Reload Data**:
   - Click "🔄 Reload data from Excel" to refresh data from source
   - Use "🔄 Clear cache & reload" to force a fresh data load

## 📝 Notes

- **Synthetic Data**: The data in this dashboard is synthetic and generated for demonstration purposes only. It does not represent real flight prices or availability.
- **Database**: The SQLite database (`flights.db`) is created automatically when you run the ETL pipeline.
- **Cache**: The dashboard uses Streamlit's caching mechanism for performance. Clear cache if you notice stale data.

## 🔧 Troubleshooting

### Database not found
If you see database errors, run the ETL pipeline first:
```bash
python src/pipeline/load_excel_to_db.py
```

### Import errors
Ensure all dependencies are installed:
```bash
pip install -r requirements.txt
```

### Chart display issues
If heatmap doesn't show colors, ensure matplotlib is installed:
```bash
pip install matplotlib
```

## 📄 License

This project is for demonstration purposes only.

---

**Built with ❤️ using Cursor, Kiro, and Streamlit**

