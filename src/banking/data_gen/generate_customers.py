"""
Generate synthetic bank customer data with PII fields.

This module creates realistic synthetic customer data including:
- Personal Identifiable Information (PII): full_name, phone_number, email, account_number
- Account information: account_type, balance, opening_date
- Customer demographics: age, address
- Transaction history
"""

import pandas as pd
import random
from datetime import datetime, timedelta
from typing import Optional
from pathlib import Path

# Try to import faker, fallback to manual generation if not available
try:
    from faker import Faker
    FAKER_AVAILABLE = True
except ImportError:
    FAKER_AVAILABLE = False
    print("Warning: faker library not installed. Using basic data generation.")
    print("Install with: pip install faker")


def generate_customer_data(num_customers: int = 100) -> pd.DataFrame:
    """
    Generate synthetic customer data with PII fields.
    
    Args:
        num_customers: Number of customers to generate
    
    Returns:
        pandas DataFrame with customer data including:
        - customer_id: Unique customer identifier
        - full_name: Customer full name (PII)
        - phone_number: Phone number (PII)
        - email: Email address (PII)
        - account_number: Bank account number (PII)
        - account_type: Type of account (Checking, Savings, etc.)
        - balance: Current account balance
        - age: Customer age
        - address: Customer address
        - opening_date: Account opening date
    """
    random.seed(42)  # For reproducibility
    
    if FAKER_AVAILABLE:
        fake = Faker()
        Faker.seed(42)
    else:
        fake = None
    
    account_types = ['Checking', 'Savings', 'Money Market', 'CD']
    data = []
    
    for i in range(num_customers):
        customer_id = f"CUST{str(i+1).zfill(6)}"
        
        # Generate PII fields
        if fake:
            full_name = fake.name()
            phone_number = fake.phone_number()
            email = fake.email()
            address = fake.address().replace('\n', ', ')
        else:
            # Fallback generation without faker
            first_names = ['John', 'Jane', 'Michael', 'Sarah', 'David', 'Emily', 'Robert', 'Jessica']
            last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis']
            full_name = f"{random.choice(first_names)} {random.choice(last_names)}"
            phone_number = f"{random.randint(200, 999)}-{random.randint(200, 999)}-{random.randint(1000, 9999)}"
            email = f"{full_name.lower().replace(' ', '.')}@example.com"
            address = f"{random.randint(100, 9999)} Main St, City, ST {random.randint(10000, 99999)}"
        
        # Generate account number (PII)
        account_number = f"{random.randint(1000000000, 9999999999)}"
        
        # Generate account details
        account_type = random.choice(account_types)
        
        # Generate balance based on account type
        if account_type == 'Checking':
            balance = random.uniform(500, 50000)
        elif account_type == 'Savings':
            balance = random.uniform(1000, 100000)
        elif account_type == 'Money Market':
            balance = random.uniform(5000, 200000)
        else:  # CD
            balance = random.uniform(10000, 500000)
        
        balance = round(balance, 2)
        
        # Generate age
        age = random.randint(18, 80)
        
        # Generate opening date (within last 10 years)
        start_date = datetime.now() - timedelta(days=3650)
        days_between = (datetime.now() - start_date).days
        random_days = random.randint(0, days_between)
        opening_date = (start_date + timedelta(days=random_days)).strftime('%Y-%m-%d')
        
        data.append({
            'customer_id': customer_id,
            'full_name': full_name,
            'phone_number': phone_number,
            'email': email,
            'account_number': account_number,
            'account_type': account_type,
            'balance': balance,
            'age': age,
            'address': address,
            'opening_date': opening_date
        })
    
    df = pd.DataFrame(data)
    return df


def generate_transactions(customer_ids: list, num_transactions: int = 500) -> pd.DataFrame:
    """
    Generate synthetic transaction data for customers.
    
    Args:
        customer_ids: List of customer IDs to generate transactions for
        num_transactions: Total number of transactions to generate
    
    Returns:
        pandas DataFrame with transaction data including:
        - transaction_id: Unique transaction identifier
        - customer_id: Reference to customer
        - transaction_date: Date of transaction
        - transaction_type: Type (Deposit, Withdrawal, Transfer, etc.)
        - amount: Transaction amount
        - description: Transaction description
    """
    random.seed(42)
    
    transaction_types = ['Deposit', 'Withdrawal', 'Transfer', 'Payment', 'Fee', 'Interest']
    descriptions = {
        'Deposit': ['Salary deposit', 'Cash deposit', 'Check deposit', 'Transfer in'],
        'Withdrawal': ['ATM withdrawal', 'Cash withdrawal', 'Check withdrawal'],
        'Transfer': ['Online transfer', 'Wire transfer', 'ACH transfer'],
        'Payment': ['Bill payment', 'Credit card payment', 'Loan payment'],
        'Fee': ['Monthly fee', 'Overdraft fee', 'ATM fee'],
        'Interest': ['Interest payment', 'Dividend payment']
    }
    
    data = []
    
    # Generate transactions within last 90 days
    start_date = datetime.now() - timedelta(days=90)
    days_between = (datetime.now() - start_date).days
    
    for i in range(num_transactions):
        transaction_id = f"TXN{str(i+1).zfill(8)}"
        customer_id = random.choice(customer_ids)
        transaction_type = random.choice(transaction_types)
        
        # Generate transaction date
        random_days = random.randint(0, days_between)
        transaction_date = (start_date + timedelta(days=random_days))
        # Add random time
        transaction_date = transaction_date.replace(
            hour=random.randint(0, 23),
            minute=random.randint(0, 59),
            second=random.randint(0, 59)
        )
        
        # Generate amount based on transaction type
        if transaction_type == 'Deposit':
            amount = random.uniform(50, 5000)
        elif transaction_type == 'Withdrawal':
            amount = random.uniform(20, 2000)
        elif transaction_type == 'Transfer':
            amount = random.uniform(100, 10000)
        elif transaction_type == 'Payment':
            amount = random.uniform(25, 2000)
        elif transaction_type == 'Fee':
            amount = random.uniform(5, 50)
        else:  # Interest
            amount = random.uniform(1, 500)
        
        amount = round(amount, 2)
        
        # Generate description
        description = random.choice(descriptions[transaction_type])
        
        data.append({
            'transaction_id': transaction_id,
            'customer_id': customer_id,
            'transaction_date': transaction_date.strftime('%Y-%m-%d %H:%M:%S'),
            'transaction_type': transaction_type,
            'amount': amount,
            'description': description
        })
    
    df = pd.DataFrame(data)
    # Sort by transaction date
    df['transaction_date'] = pd.to_datetime(df['transaction_date'])
    df = df.sort_values('transaction_date')
    df['transaction_date'] = df['transaction_date'].dt.strftime('%Y-%m-%d %H:%M:%S')
    
    return df


def save_raw_data(customers_df: pd.DataFrame, transactions_df: pd.DataFrame, output_dir: str = "data/banking"):
    """
    Save generated raw data to CSV files.
    
    Args:
        customers_df: Customer data DataFrame
        transactions_df: Transactions data DataFrame
        output_dir: Directory to save CSV files
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    customers_file = output_path / "customers_raw.csv"
    transactions_file = output_path / "transactions_raw.csv"
    
    # Save to CSV
    customers_df.to_csv(customers_file, index=False)
    transactions_df.to_csv(transactions_file, index=False)
    
    print(f"✓ Saved {len(customers_df)} customers to {customers_file}")
    print(f"✓ Saved {len(transactions_df)} transactions to {transactions_file}")


def main():
    """
    Main entry point for generating synthetic banking data.
    
    Usage:
        python src/banking/data_gen/generate_customers.py
    """
    print("=" * 60)
    print("Generating Synthetic Banking Data")
    print("=" * 60)
    print()
    
    # Generate customer data
    print("Step 1: Generating customer data...")
    num_customers = 200  # Generate 200 customers
    customers_df = generate_customer_data(num_customers)
    print(f"  ✓ Generated {len(customers_df)} customers")
    print()
    
    # Generate transaction data
    print("Step 2: Generating transaction data...")
    customer_ids = customers_df['customer_id'].tolist()
    num_transactions = 1000  # Generate 1000 transactions
    transactions_df = generate_transactions(customer_ids, num_transactions)
    print(f"  ✓ Generated {len(transactions_df)} transactions")
    print()
    
    # Save to CSV files
    print("Step 3: Saving raw data to CSV files...")
    project_root = Path(__file__).parent.parent.parent.parent
    output_dir = project_root / "data" / "banking"
    save_raw_data(customers_df, transactions_df, str(output_dir))
    print()
    
    print("=" * 60)
    print("Data generation completed successfully!")
    print("=" * 60)
    print()
    print(f"Files created:")
    print(f"  - {output_dir / 'customers_raw.csv'}")
    print(f"  - {output_dir / 'transactions_raw.csv'}")
    print()
    print("Next step: Run ETL pipeline to sanitize and load data:")
    print("  python src/banking/pipeline/load_to_db.py")


if __name__ == "__main__":
    main()

