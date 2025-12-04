"""
ETL pipeline for loading Excel flight data into the database.

This module handles reading flight deal data from Excel files,
transforming it to match the database schema, and loading it
into a SQLite database. It will later be extended to support API sources.
"""

import pandas as pd
from typing import Optional
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from datetime import date
import sys
import random

# Import the Flights model
# Add parent directory to path to import db.models
sys.path.insert(0, str(Path(__file__).parent.parent))
from db.models import Flights, Base


def read_excel_file(file_path: str) -> pd.DataFrame:
    """
    Read flight data from an Excel file.
    
    Args:
        file_path: Path to the Excel file (e.g., 'data/us_india_flights_sample.xlsx')
    
    Returns:
        pandas DataFrame with flight data
    
    Raises:
        FileNotFoundError: If the Excel file doesn't exist
        ValueError: If required columns are missing
    """
    file_path_obj = Path(file_path)
    
    if not file_path_obj.exists():
        raise FileNotFoundError(f"Excel file not found: {file_path}")
    
    # Read Excel file
    df = pd.read_excel(file_path)
    
    # Validate required columns exist
    required_columns = [
        'flight_id', 'origin', 'destination', 'departure_date',
        'return_date', 'airline', 'price_usd', 'stops', 'fare_class'
    ]
    missing_columns = [col for col in required_columns if col not in df.columns]
    
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")
    
    return df


def transform_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Transform the Excel data to match the database schema.
    
    This function:
    - Converts date columns from string to datetime objects
    - Validates data types match database schema
    - Handles missing values
    - Ensures flight_id uniqueness
    - Normalizes string fields (trim whitespace)
    - Generates synthetic airline ratings based on airline with realistic base ratings
    
    Args:
        df: Raw pandas DataFrame from Excel file
    
    Returns:
        Transformed pandas DataFrame ready for database insertion
    """
    # Create a copy to avoid modifying the original
    df_transformed = df.copy()
    
    # Convert date columns from string to datetime
    df_transformed['departure_date'] = pd.to_datetime(df_transformed['departure_date'])
    df_transformed['return_date'] = pd.to_datetime(df_transformed['return_date'])
    
    # Trim whitespace from string columns
    string_columns = ['flight_id', 'origin', 'destination', 'airline', 'fare_class']
    for col in string_columns:
        if col in df_transformed.columns:
            df_transformed[col] = df_transformed[col].astype(str).str.strip()
    
    # Ensure integer columns are properly typed
    df_transformed['price_usd'] = df_transformed['price_usd'].astype(int)
    df_transformed['stops'] = df_transformed['stops'].astype(int)
    
    # Generate synthetic ratings based on airline
    # Base ratings per airline (realistic industry ratings)
    airline_base_ratings = {
        'Emirates': 4.7,
        'Qatar': 4.6,
        'Etihad': 4.5,
        'Air India': 3.8,
        'United': 4.0
    }
    default_rating = 4.2
    
    # Generate rating for each flight
    def generate_rating(airline):
        """Generate a rating for a flight based on airline with random noise."""
        base_rating = airline_base_ratings.get(airline, default_rating)
        # Add random noise between 0 and 0.25
        noise = random.uniform(0, 0.25)
        rating = base_rating + noise
        # Ensure rating stays within 3.0 to 5.0 range
        rating = max(3.0, min(5.0, rating))
        # Round to 1 decimal place
        return round(rating, 1)
    
    df_transformed['rating'] = df_transformed['airline'].apply(generate_rating)
    
    # Check for missing values in critical columns
    critical_columns = ['flight_id', 'origin', 'destination', 'departure_date', 'return_date']
    missing_data = df_transformed[critical_columns].isnull().any(axis=1)
    
    if missing_data.any():
        print(f"Warning: {missing_data.sum()} rows have missing data in critical columns. These will be skipped.")
        df_transformed = df_transformed[~missing_data]
    
    # Ensure flight_id uniqueness (keep first occurrence if duplicates exist)
    if df_transformed['flight_id'].duplicated().any():
        duplicates = df_transformed['flight_id'].duplicated().sum()
        print(f"Warning: {duplicates} duplicate flight_id values found. Keeping first occurrence.")
        df_transformed = df_transformed.drop_duplicates(subset=['flight_id'], keep='first')
    
    return df_transformed


def load_to_database(df: pd.DataFrame, database_url: str):
    """
    Load transformed flight data into the SQLite database.
    
    This function:
    - Creates the database and tables if they don't exist
    - Replaces existing data in the flights table
    - Converts pandas datetime to Python date objects for SQLAlchemy
    - Uses bulk insert for efficiency
    
    Args:
        df: Transformed pandas DataFrame
        database_url: SQLite database connection URL (e.g., 'sqlite:///flights.db')
    """
    # Create SQLAlchemy engine
    engine = create_engine(database_url, echo=False)
    
    # Drop and recreate tables to ensure schema matches current model
    # This handles the case where new columns (like rating) were added
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print("Recreated flights table with updated schema.")
    
    # Create session
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    
    try:
        # No need to delete records since we just dropped and recreated the table
        
        # Convert DataFrame rows to Flights model instances
        flights_objects = []
        for _, row in df.iterrows():
            # Convert pandas datetime to Python date objects
            # pandas Timestamp objects have a .date() method
            if hasattr(row['departure_date'], 'date'):
                departure_date = row['departure_date'].date()
            elif isinstance(row['departure_date'], date):
                departure_date = row['departure_date']
            else:
                departure_date = pd.to_datetime(row['departure_date']).date()
            
            if hasattr(row['return_date'], 'date'):
                return_date = row['return_date'].date()
            elif isinstance(row['return_date'], date):
                return_date = row['return_date']
            else:
                return_date = pd.to_datetime(row['return_date']).date()
            
            flight = Flights(
                flight_id=str(row['flight_id']),
                origin=str(row['origin']),
                destination=str(row['destination']),
                departure_date=departure_date,
                return_date=return_date,
                airline=str(row['airline']),
                price_usd=int(row['price_usd']),
                stops=int(row['stops']),
                fare_class=str(row['fare_class']),
                rating=float(row['rating'])
            )
            flights_objects.append(flight)
        
        # Bulk insert all flights
        session.add_all(flights_objects)
        session.commit()
        
        print(f"Successfully loaded {len(flights_objects)} flights into the database.")
        
    except Exception as e:
        session.rollback()
        print(f"Error loading data to database: {e}")
        raise
    finally:
        session.close()


def run_pipeline(excel_file_path: str, database_url: Optional[str] = None):
    """
    Run the complete ETL pipeline: Extract, Transform, Load.
    
    This function orchestrates the entire ETL process:
    1. Extract: Read data from Excel file
    2. Transform: Clean and validate data
    3. Load: Insert data into SQLite database
    
    Args:
        excel_file_path: Path to the Excel file to process
        database_url: Optional database connection URL. If not provided,
                     defaults to 'sqlite:///flights.db' in project root
    """
    # Set default database URL if not provided
    if database_url is None:
        # Get project root (parent of src directory)
        project_root = Path(__file__).parent.parent.parent
        db_path = project_root / 'flights.db'
        database_url = f'sqlite:///{db_path}'
    
    print("=" * 60)
    print("Starting ETL Pipeline")
    print("=" * 60)
    print(f"Excel file: {excel_file_path}")
    print(f"Database: {database_url}")
    print()
    
    try:
        # Extract: Read Excel file
        print("Step 1: Extracting data from Excel...")
        df = read_excel_file(excel_file_path)
        print(f"  ✓ Loaded {len(df)} rows from Excel file")
        print()
        
        # Transform: Clean and validate data
        print("Step 2: Transforming data...")
        df_transformed = transform_data(df)
        print(f"  ✓ Transformed {len(df_transformed)} rows")
        print()
        
        # Load: Insert into database
        print("Step 3: Loading data into database...")
        load_to_database(df_transformed, database_url)
        print()
        
        print("=" * 60)
        print("ETL Pipeline completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print()
        print("=" * 60)
        print(f"ETL Pipeline failed: {e}")
        print("=" * 60)
        raise


def main():
    """
    Main entry point for running the ETL pipeline as a script.
    
    Usage:
        python src/pipeline/load_excel_to_db.py
    """
    # Get project root directory
    project_root = Path(__file__).parent.parent.parent
    
    # Default Excel file path
    excel_file_path = project_root / 'data' / 'us_india_flights_sample.xlsx'
    
    # Run the pipeline
    run_pipeline(str(excel_file_path))


if __name__ == "__main__":
    main()

