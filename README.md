# Data Analytics Projects with Cursor + Kiro

This repository contains two end-to-end data analytics projects built using **Cursor IDE** and **Kiro CLI agents**. Both projects demonstrate complete ETL pipelines with interactive Streamlit dashboards for data visualization and analysis.

> **Note**: The current implementation in `src/` was built using **Cursor** as the main AI assistant.

---

## 📋 Table of Contents

- [Project 1: US–India Flight Deals Dashboard](#1-usindia-flight-deals-project)
- [Project 2: Retail Banking Analytics with PII Sanitization](#2-retail-banking-analytics-project-with-pii-sanitization)
- [Repository Structure](#repository-structure)
- [Installation & Setup](#installation--setup)
- [Running the Projects](#running-the-projects)
- [Development Notes](#development-notes)

---

## AI Tool Versions in This Repo

### Cursor Version

Located in: `cursor_flight_deals/`  
Built using: Cursor + Kiro

### Kilocode Version

Located in: `kilocode_flight_deals/`  
Built using: Kilocode (fresh project)

---

## Cursor vs Kilocode – Visual Comparison

This repo contains two implementations of the US–India flight deals dashboard:

- `cursor_flight_deals/` – original version built using **Cursor**  
- `kilocode_flight_deals/` – new version built using **Kilocode**  

### Dashboards side by side

<table>
  <tr>
    <th>Cursor version (`cursor_flight_deals/`)</th>
    <th>Kilocode version (`kilocode_flight_deals/`)</th>
  </tr>
  <tr>
    <td>
      <img src="images/cursor_flight_deals.png" alt="Cursor Flight Deals Dashboard" width="430">
    </td>
    <td>
      <img src="images/kilocode_flight_deals.png" alt="Kilocode Flight Deals Dashboard" width="430">
    </td>
  </tr>
</table>

### How to run each version

**Cursor implementation**

```bash
streamlit run cursor_flight_deals/dashboard/app.py
```

**Kilocode implementation**

```bash
streamlit run kilocode_flight_deals/app.py
```

---

## 1. US–India Flight Deals Project

### Overview

An interactive flight deals analytics dashboard that helps users explore and analyze US–India flight options. The project demonstrates a complete data pipeline from Excel data ingestion to interactive visualization, showcasing how synthetic data can be transformed into actionable insights.

### Architecture

**Synthetic Excel → ETL Pipeline → SQLite DB → Streamlit Dashboard**

```
Excel File (data/us_india_flights_sample.xlsx)
    ↓
ETL Pipeline (src/pipeline/load_excel_to_db.py)
    ↓
SQLite Database (flights.db)
    ↓
Streamlit Dashboard (src/dashboard/app.py)
```

### Key Features

#### Core Functionality
- **Interactive Filters**: 
  - Origin airports (multiselect: JFK, SFO, ORD, LAX)
  - Destination airports (multiselect: BOM, DEL, BLR, HYD)
  - Departure date range (min/max from dataset)
  - Maximum price slider (dynamic range)

#### Analytics & Insights
- **Key Performance Indicators (KPIs)**:
  - Cheapest fare in filtered view
  - Average fare
  - Total flight count

- **Route of the Day**: Automatically highlights the cheapest flight option based on current filters

- **Best Airline Insight**: Displays the airline with the highest average rating for the filtered dataset

- **Advanced Visualizations**:
  - **Route Price Heatmap**: Matrix showing average prices by origin × destination routes
  - **Best Day to Fly**: Bar chart analyzing average prices by weekday
  - **Airline Comparison**: Side-by-side comparison of average price vs. rating
  - **Fare Class Distribution**: Pie/bar chart breakdown by fare class (Economy, Premium Economy, Business)

#### Data Management
- **"🔄 Reload data from Excel" Button**: One-click ETL pipeline execution directly from the dashboard
- **Cache Management**: Efficient data caching with manual clear option

### Tech Stack

- **Cursor IDE**: AI-powered code editor
- **Kiro CLI**: AI agents for task automation
- **Python 3.8+**: Core programming language
- **Streamlit**: Web dashboard framework
- **SQLite**: Lightweight database
- **SQLAlchemy**: ORM for database operations
- **Pandas**: Data manipulation and analysis
- **Matplotlib**: Chart styling and heatmap visualization
- **NumPy**: Numerical computations

### Data Schema

The `flights` table contains:
- `flight_id` (String, Primary Key): Unique flight identifier
- `origin` (String): Origin airport code
- `destination` (String): Destination airport code
- `departure_date` (Date): Flight departure date
- `return_date` (Date): Flight return date
- `airline` (String): Airline name (Air India, Emirates, Qatar, United, Etihad)
- `price_usd` (Integer): Price in USD (400-2000)
- `stops` (Integer): Number of stops (0, 1, or 2)
- `fare_class` (String): Economy, Premium Economy, Business
- `rating` (Float): Airline rating (3.0-5.0, synthetically generated)

---

## 2. Retail Banking Analytics Project with PII Sanitization

### Overview

A comprehensive banking analytics dashboard that demonstrates **production-ready PII (Personally Identifiable Information) sanitization** patterns. This project showcases how sensitive customer data can be safely processed, stored, and visualized while maintaining privacy compliance.

### Architecture

**Synthetic Raw Dataset → PII Sanitization → Sanitized Analytics DB → Streamlit Dashboard**

```
Raw CSV Files (data/banking/customers_raw.csv, transactions_raw.csv)
    ↓
Data Generator (src/banking/data_gen/generate_customers.py)
    ↓
PII Sanitization Layer (src/banking/pipeline/sanitize_pii.py)
    ↓
ETL Pipeline (src/banking/pipeline/load_to_db.py)
    ↓
PostgreSQL/SQLite Database (sanitized data only)
    ↓
Streamlit Dashboard (src/banking/dashboard/app.py)
```

### PII Sanitization Approach

The project implements a **multi-layered PII protection strategy**:

#### 1. **Name Pseudonymization**
- **Method**: Replaces full names with consistent pseudonyms based on `customer_id`
- **Example**: `"Jane Smith"` → `"Customer_000001"`
- **Benefit**: Maintains referential integrity while removing identity information

#### 2. **Phone Number Masking**
- **Method**: Shows only last 4 digits, masks all other digits
- **Example**: `"959-481-5012"` → `"***-***-5012"`
- **Benefit**: Preserves partial information for verification without exposing full number

#### 3. **Account Number Masking**
- **Method**: Shows only last 4 digits, masks all other digits
- **Example**: `"4163119785"` → `"****9785"`
- **Benefit**: Standard banking practice for display purposes

#### 4. **Email Anonymization**
- **Method**: Replaces username with 8-character MD5 hash, preserves domain
- **Example**: `"jane.smith@example.com"` → `"anon_66a4f17a@example.com"`
- **Benefit**: Maintains email format for analytics while removing identity

#### 5. **Age Bucketing**
- **Method**: Groups ages into buckets (e.g., "18-25", "26-35", "36-50", "51-65", "65+")
- **Benefit**: Provides demographic insights without exposing exact age

#### 6. **Address Removal**
- **Method**: Completely removes address fields from sanitized dataset
- **Benefit**: Eliminates location-based PII entirely

### Key Features

#### Data Protection
- **Zero Raw PII in Database**: Database schema only includes sanitized fields
- **ETL-Level Sanitization**: PII is sanitized before database insertion
- **Dashboard-Level Protection**: Dashboard queries only sanitized columns

#### Analytics & Insights
- **Customer Metrics**:
  - Total account balance
  - Average account balance
  - Total customer count
  - Average customer age

- **Balance Distribution**:
  - By account type (Checking, Savings, etc.)
  - By age bucket

- **Transaction Analytics**:
  - Recent transactions view (last 50)
  - Transaction type distribution
  - Amount trends

#### Data Management
- **ETL Pipeline**: Complete Extract-Transform-Load process with PII sanitization
- **Database Support**: PostgreSQL (default) or SQLite (fallback)
- **Environment Configuration**: `.env` file for database connection

### Tech Stack

- **Cursor IDE**: AI-powered code editor
- **Kiro CLI**: AI agents for task automation
- **Python 3.8+**: Core programming language
- **Streamlit**: Web dashboard framework
- **PostgreSQL**: Production-ready database (default)
- **SQLite**: Alternative lightweight database (fallback)
- **SQLAlchemy**: ORM for database operations
- **Pandas**: Data manipulation and analysis
- **Faker**: Synthetic data generation
- **python-dotenv**: Environment variable management

### Data Schema

#### `customers` Table (Sanitized)
- `customer_id` (String, Primary Key): Unique customer identifier
- `pseudonymized_name` (String): Pseudonymized name (e.g., "Customer_000001")
- `masked_account_number` (String): Masked account number (e.g., "****9785")
- `anonymized_email` (String): Anonymized email (e.g., "anon_hash@domain.com")
- `masked_phone` (String): Masked phone number (e.g., "***-***-5012")
- `account_type` (String): Account type (Checking, Savings, etc.)
- `balance` (Float): Current account balance
- `age` (Integer): Customer age
- `age_bucket` (String): Age group bucket
- `opening_date` (Date): Account opening date

#### `transactions` Table
- `transaction_id` (String, Primary Key): Unique transaction identifier
- `customer_id` (String): Foreign key to customers
- `transaction_date` (Date): Transaction date
- `transaction_type` (String): Type of transaction
- `amount` (Float): Transaction amount
- `description` (String): Transaction description (sanitized if needed)

**Note**: The database schema explicitly excludes raw PII fields (`full_name`, `account_number`, `email`, `phone_number`, `address`).

---

## Repository Structure

```
.
├── data/
│   ├── us_india_flights_sample.xlsx      # Flight deals source data
│   └── banking/
│       ├── customers_raw.csv             # Raw customer data (contains PII)
│       └── transactions_raw.csv           # Raw transaction data
│
├── src/
│   ├── pipeline/                          # Flight deals ETL
│   │   └── load_excel_to_db.py
│   ├── db/                                # Flight deals database
│   │   ├── models.py
│   │   └── connection.py
│   ├── dashboard/                         # Flight deals dashboard
│   │   └── app.py
│   │
│   └── banking/                           # Banking project
│       ├── data_gen/                      # Synthetic data generator
│       │   └── generate_customers.py
│       ├── pipeline/                      # Banking ETL + PII sanitization
│       │   ├── sanitize_pii.py           # PII masking functions
│       │   └── load_to_db.py             # ETL pipeline
│       ├── db/                            # Banking database
│       │   ├── models.py                 # Sanitized schema only
│       │   └── connection.py             # PostgreSQL/SQLite support
│       ├── dashboard/                     # Banking dashboard
│       │   └── app.py
│       ├── PII_SANITIZATION_EXPLAINED.md  # PII documentation
│       └── POSTGRESQL_SETUP.md            # PostgreSQL setup guide
│
├── kiro/                                  # Kiro project files
│   ├── plans/                             # Development plans
│   ├── specs/                             # Project specifications
│   └── tasks/                             # Task definitions
│
├── flights.db                             # Flight deals SQLite database
├── banking.db                             # Banking SQLite database (fallback)
├── .env                                   # Environment variables (PostgreSQL config)
├── env.template                           # Environment template
├── requirements.txt                       # Python dependencies
└── README.md                              # This file
```

---

## Installation & Setup

### Prerequisites

- **Python 3.8 or higher**
- **pip** (Python package manager)
- **PostgreSQL 14+** (optional, for banking project - SQLite is fallback)

### Step-by-Step Installation

1. **Clone or navigate to the project directory**
   ```bash
   cd PAB-test-CursorUsingKiro-us-india-flight-deals
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv .venv
   ```

3. **Activate the virtual environment**
   
   On macOS/Linux:
   ```bash
   source .venv/bin/activate
   ```
   
   On Windows:
   ```bash
   .venv\Scripts\activate
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Set up PostgreSQL (for banking project, optional)**
   
   The banking project uses PostgreSQL by default. To set it up:
   
   ```bash
   # Install PostgreSQL (macOS with Homebrew)
   brew install postgresql@14
   brew services start postgresql@14
   
   # Create database
   createdb banking
   
   # Configure .env file (see env.template)
   cp env.template .env
   # Edit .env with your PostgreSQL credentials
   ```
   
   For detailed PostgreSQL setup, see `src/banking/POSTGRESQL_SETUP.md`.
   
   **Note**: If PostgreSQL is not configured, the banking project will automatically fall back to SQLite.

---

## Running the Projects

### Project 1: Flight Deals Dashboard

#### Step 1: Run ETL Pipeline (Optional)

You can either run the ETL manually or use the dashboard button:

**Manual ETL:**
```bash
python src/pipeline/load_excel_to_db.py
```

This will:
- Read from `data/us_india_flights_sample.xlsx`
- Create/update `flights.db` in the project root
- Display progress and completion status

#### Step 2: Launch Dashboard

```bash
streamlit run src/dashboard/app.py
```

The dashboard will open at `http://localhost:8501`

#### Step 3: Use the Dashboard

- Apply filters in the sidebar (origin, destination, dates, price)
- View KPIs, Route of the Day, and Best Airline insights
- Explore advanced analytics (heatmaps, charts, distributions)
- Use "🔄 Reload data from Excel" button to refresh data

---

### Project 2: Banking Analytics Dashboard

#### Step 1: Generate Raw Data (if needed)

If raw CSV files don't exist:

```bash
python src/banking/data_gen/generate_customers.py
```

This creates:
- `data/banking/customers_raw.csv` (contains PII)
- `data/banking/transactions_raw.csv`

#### Step 2: Run ETL Pipeline

```bash
python src/banking/pipeline/load_to_db.py
```

This will:
- Read raw CSV files (with PII)
- Apply PII sanitization (masking, anonymization, pseudonymization)
- Load **only sanitized data** into PostgreSQL (or SQLite)
- Display progress and completion status

**Important**: The raw PII is never stored in the database. Only sanitized fields are persisted.

#### Step 3: Launch Dashboard

```bash
streamlit run src/banking/dashboard/app.py
```

The dashboard will:
- Connect to PostgreSQL (or SQLite if PostgreSQL not configured)
- Display database type in sidebar
- Show only sanitized customer data
- Provide analytics on balances, transactions, and distributions

#### Step 4: Verify PII Protection

- Check the dashboard: You'll see `pseudonymized_name`, `masked_account_number`, `anonymized_email`, `masked_phone`
- Check the database: Raw PII fields (`full_name`, `account_number`, `email`, `phone_number`) are **not** in the schema
- Review code: `src/banking/pipeline/sanitize_pii.py` contains all sanitization logic

---

## Development Notes

### Data Safety

- **All data is synthetic**: Both projects use generated data for demonstration purposes
- **No real PII**: The banking project generates fake PII using the Faker library
- **PII sanitization is a demonstration pattern**: Shows how to implement privacy-compliant data processing

### Kiro Integration

This repository was developed using **Kiro CLI agents** for task automation:

- **Plans** (`kiro/plans/`): High-level development plans
- **Specs** (`kiro/specs/`): Detailed project specifications
- **Tasks** (`kiro/tasks/`): Individual task definitions

Kiro agents were used to:
- Generate project structure
- Implement ETL pipelines
- Create database models
- Build Streamlit dashboards
- Apply PII sanitization patterns

### Database Configuration

#### Flight Deals Project
- **Database**: SQLite (`flights.db`)
- **Location**: Project root
- **No configuration needed**: Automatically created

#### Banking Project
- **Default Database**: PostgreSQL
- **Fallback**: SQLite (`banking.db`)
- **Configuration**: Set `BANKING_DATABASE_URL` in `.env` file
- **Connection Format**: `postgresql://username:password@host:port/database`

Example `.env`:
```bash
BANKING_DATABASE_URL=postgresql://user@localhost:5432/banking
```

### Troubleshooting

#### Flight Deals Project

**Database not found:**
```bash
python src/pipeline/load_excel_to_db.py
```

**Import errors:**
```bash
pip install -r requirements.txt
```

#### Banking Project

**PostgreSQL connection failed:**
- Check PostgreSQL is running: `brew services list` (macOS)
- Verify `.env` file has correct credentials
- System will automatically fall back to SQLite

**PII still visible:**
- Ensure ETL pipeline ran successfully
- Check database schema: `\d customers` in psql
- Verify dashboard is querying sanitized columns only

**Module not found:**
```bash
pip install -r requirements.txt
```

---

## License

This project is for demonstration and educational purposes only.

---

Built with ❤️ using **Cursor** (primary), **Kiro** (helper), and **Streamlit**.
