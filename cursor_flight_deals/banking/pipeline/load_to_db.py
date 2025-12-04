"""
ETL pipeline for loading sanitized banking data into database.

This module handles the complete ETL process:
1. Extract: Read raw CSV files
2. Transform: Apply PII sanitization
3. Load: Insert sanitized data into database (SQLite or PostgreSQL)
"""

import pandas as pd
from typing import Optional
from pathlib import Path
from datetime import date, datetime
import sys
import os

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    project_root = Path(__file__).parent.parent.parent.parent
    env_file = project_root / '.env'
    if env_file.exists():
        load_dotenv(env_file)
except ImportError:
    pass

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from src.banking.pipeline.sanitize_pii import sanitize_customer_data, sanitize_transaction_data
from src.banking.db.models import Customer, Transaction, Base
from src.banking.db.connection import get_engine, create_tables
from sqlalchemy.orm import sessionmaker


def read_raw_data(customers_file: str, transactions_file: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Read raw customer and transaction data from CSV files.
    
    Args:
        customers_file: Path to raw customers CSV file
        transactions_file: Path to raw transactions CSV file
    
    Returns:
        Tuple of (customers_df, transactions_df)
    """
    customers_path = Path(customers_file)
    transactions_path = Path(transactions_file)
    
    if not customers_path.exists():
        raise FileNotFoundError(f"Customers file not found: {customers_file}")
    if not transactions_path.exists():
        raise FileNotFoundError(f"Transactions file not found: {transactions_file}")
    
    # Read CSV files
    customers_df = pd.read_csv(customers_path)
    transactions_df = pd.read_csv(transactions_path)
    
    # Validate required columns
    required_customer_cols = ['customer_id', 'full_name', 'account_number', 'account_type', 'balance', 'age', 'opening_date']
    missing_cols = [col for col in required_customer_cols if col not in customers_df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns in customers file: {missing_cols}")
    
    required_transaction_cols = ['transaction_id', 'customer_id', 'transaction_date', 'transaction_type', 'amount']
    missing_cols = [col for col in required_transaction_cols if col not in transactions_df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns in transactions file: {missing_cols}")
    
    return customers_df, transactions_df


def transform_data(customers_df: pd.DataFrame, transactions_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Transform raw data by applying PII sanitization.
    
    Args:
        customers_df: Raw customer DataFrame
        transactions_df: Raw transactions DataFrame
    
    Returns:
        Tuple of (sanitized_customers_df, sanitized_transactions_df)
    """
    # Apply PII sanitization
    sanitized_customers = sanitize_customer_data(customers_df)
    sanitized_transactions = sanitize_transaction_data(transactions_df)
    
    # Convert date columns
    if 'opening_date' in sanitized_customers.columns:
        sanitized_customers['opening_date'] = pd.to_datetime(sanitized_customers['opening_date'], errors='coerce')
    
    if 'transaction_date' in sanitized_transactions.columns:
        sanitized_transactions['transaction_date'] = pd.to_datetime(sanitized_transactions['transaction_date'], errors='coerce')
    
    # Ensure data types
    sanitized_customers['balance'] = pd.to_numeric(sanitized_customers['balance'], errors='coerce')
    sanitized_customers['age'] = pd.to_numeric(sanitized_customers['age'], errors='coerce').astype(int)
    sanitized_transactions['amount'] = pd.to_numeric(sanitized_transactions['amount'], errors='coerce')
    
    return sanitized_customers, sanitized_transactions


def load_to_database(customers_df: pd.DataFrame, transactions_df: pd.DataFrame, database_url: Optional[str] = None):
    """
    Load sanitized data into database (SQLite or PostgreSQL).
    
    Args:
        customers_df: Sanitized customer DataFrame
        transactions_df: Sanitized transactions DataFrame
        database_url: Optional database connection URL
    """
    # Get engine
    engine = get_engine(database_url)
    
    # Create tables
    Base.metadata.drop_all(bind=engine)  # Drop existing tables
    Base.metadata.create_all(bind=engine)
    print("Created database tables.")
    
    # Create session
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    
    try:
        # Delete existing data
        session.query(Transaction).delete()
        session.query(Customer).delete()
        session.commit()
        print("Cleared existing data.")
        
        # Insert customers
        customer_objects = []
        for _, row in customers_df.iterrows():
            # Convert opening_date to date object
            opening_date = row['opening_date']
            if hasattr(opening_date, 'date'):
                opening_date = opening_date.date()
            elif isinstance(opening_date, date):
                pass
            else:
                opening_date = pd.to_datetime(opening_date).date()
            
            customer = Customer(
                customer_id=str(row['customer_id']),
                pseudonymized_name=str(row['pseudonymized_name']),
                masked_account_number=str(row['masked_account_number']),
                anonymized_email=str(row['anonymized_email']) if pd.notna(row.get('anonymized_email')) else None,
                masked_phone=str(row['masked_phone']) if pd.notna(row.get('masked_phone')) else None,
                account_type=str(row['account_type']),
                balance=float(row['balance']),
                age=int(row['age']),
                age_bucket=str(row['age_bucket']),
                opening_date=opening_date
            )
            customer_objects.append(customer)
        
        session.add_all(customer_objects)
        session.commit()
        print(f"Loaded {len(customer_objects)} customers into database.")
        
        # Insert transactions
        transaction_objects = []
        for _, row in transactions_df.iterrows():
            # Convert transaction_date to datetime object
            transaction_date = row['transaction_date']
            if hasattr(transaction_date, 'to_pydatetime'):
                transaction_date = transaction_date.to_pydatetime()
            elif isinstance(transaction_date, datetime):
                pass
            else:
                transaction_date = pd.to_datetime(transaction_date).to_pydatetime()
            
            transaction = Transaction(
                transaction_id=str(row['transaction_id']),
                customer_id=str(row['customer_id']),
                transaction_date=transaction_date,
                transaction_type=str(row['transaction_type']),
                amount=float(row['amount']),
                description=str(row['description']) if pd.notna(row.get('description')) else None
            )
            transaction_objects.append(transaction)
        
        session.add_all(transaction_objects)
        session.commit()
        print(f"Loaded {len(transaction_objects)} transactions into database.")
        
    except Exception as e:
        session.rollback()
        print(f"Error loading data to database: {e}")
        raise
    finally:
        session.close()


def run_pipeline(customers_file: str, transactions_file: str, database_url: Optional[str] = None):
    """
    Run the complete ETL pipeline: Extract, Transform, Load.
    
    Args:
        customers_file: Path to raw customers CSV file
        transactions_file: Path to raw transactions CSV file
        database_url: Optional database connection URL
    """
    # Determine which database will be used
    actual_db_url = database_url or os.getenv('BANKING_DATABASE_URL')
    if actual_db_url:
        if actual_db_url.startswith('postgresql'):
            db_type = "PostgreSQL"
        else:
            db_type = "SQLite"
        print("=" * 60)
        print("Banking ETL Pipeline")
        print("=" * 60)
        print(f"Customers file: {customers_file}")
        print(f"Transactions file: {transactions_file}")
        print(f"Database: {db_type}")
        if actual_db_url.startswith('postgresql'):
            # Extract database name from URL
            try:
                from urllib.parse import urlparse
                parsed = urlparse(actual_db_url)
                db_name = parsed.path.lstrip('/')
                print(f"  Database name: {db_name}")
            except:
                pass
        print()
    else:
        print("=" * 60)
        print("Banking ETL Pipeline")
        print("=" * 60)
        print(f"Customers file: {customers_file}")
        print(f"Transactions file: {transactions_file}")
        print("Database: SQLite (banking.db)")
        print()
    
    try:
        # Extract
        print("Step 1: Extracting data from CSV files...")
        customers_df, transactions_df = read_raw_data(customers_file, transactions_file)
        print(f"  ✓ Loaded {len(customers_df)} customers")
        print(f"  ✓ Loaded {len(transactions_df)} transactions")
        print()
        
        # Transform
        print("Step 2: Transforming data (applying PII sanitization)...")
        sanitized_customers, sanitized_transactions = transform_data(customers_df, transactions_df)
        print(f"  ✓ Sanitized {len(sanitized_customers)} customers")
        print(f"  ✓ Sanitized {len(sanitized_transactions)} transactions")
        print()
        
        # Load
        print("Step 3: Loading sanitized data into database...")
        load_to_database(sanitized_customers, sanitized_transactions, database_url)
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
    Main entry point for running the ETL pipeline.
    
    Usage:
        python src/banking/pipeline/load_to_db.py
    """
    # Get project root directory
    project_root = Path(__file__).parent.parent.parent.parent
    
    # Default CSV file paths
    customers_file = project_root / "data" / "banking" / "customers_raw.csv"
    transactions_file = project_root / "data" / "banking" / "transactions_raw.csv"
    
    # Run the pipeline
    run_pipeline(str(customers_file), str(transactions_file))


if __name__ == "__main__":
    main()

