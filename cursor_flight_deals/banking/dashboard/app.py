"""
Streamlit dashboard application for banking analytics.

This dashboard displays banking analytics and insights while ensuring
no direct PII is exposed. All data is read from the sanitized database.
Only masked/pseudonymized fields are displayed - never raw PII.
"""

from pathlib import Path
import pandas as pd
import streamlit as st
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

# Add project root to path to import db modules
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))
from src.banking.db.connection import get_engine


@st.cache_data(ttl=60)
def load_customer_data():
    """
    Load sanitized customer data from database (SQLite or PostgreSQL).
    
    Supports both SQLite and PostgreSQL via BANKING_DATABASE_URL environment variable.
    Defaults to SQLite if not set.
    
    Returns:
        pandas DataFrame with customer data (no PII - only sanitized fields)
    """
    # Get database URL from environment or use default SQLite
    database_url = os.getenv('BANKING_DATABASE_URL')
    if database_url is None:
        # Default to SQLite
        db_path = project_root / "banking.db"
        database_url = f"sqlite:///{db_path}"
    
    # Create engine using connection helper (supports both SQLite and PostgreSQL)
    engine = get_engine(database_url)
    
    # Query all customers from database using pandas read_sql
    # Only select sanitized fields - never raw PII
    query = """
    SELECT 
        customer_id,
        pseudonymized_name,
        masked_account_number,
        anonymized_email,
        masked_phone,
        account_type,
        balance,
        age,
        age_bucket,
        opening_date
    FROM customers
    """
    df = pd.read_sql(query, engine)
    
    # Convert date columns to datetime
    if 'opening_date' in df.columns:
        df['opening_date'] = pd.to_datetime(df['opening_date'], errors='coerce')
    
    return df


@st.cache_data(ttl=60)
def load_transaction_data(limit: int = 100):
    """
    Load recent transaction data from database (SQLite or PostgreSQL).
    
    Args:
        limit: Maximum number of transactions to load
    
    Returns:
        pandas DataFrame with transaction data (no PII)
    """
    # Get database URL from environment or use default SQLite
    database_url = os.getenv('BANKING_DATABASE_URL')
    if database_url is None:
        # Default to SQLite
        db_path = project_root / "banking.db"
        database_url = f"sqlite:///{db_path}"
    
    # Create engine using connection helper
    engine = get_engine(database_url)
    
    # Query recent transactions, ordered by date descending
    # Only select safe fields - no PII
    query = f"""
    SELECT 
        transaction_id,
        customer_id,
        transaction_date,
        transaction_type,
        amount,
        description
    FROM transactions 
    ORDER BY transaction_date DESC 
    LIMIT {limit}
    """
    df = pd.read_sql(query, engine)
    
    # Convert date columns to datetime
    if 'transaction_date' in df.columns:
        df['transaction_date'] = pd.to_datetime(df['transaction_date'], errors='coerce')
    
    return df


def render_aggregates(df: pd.DataFrame):
    """
    Display aggregate metrics: total balances, average balance, customer count.
    
    Args:
        df: Customer DataFrame
    """
    if df.empty:
        st.warning("No customer data available.")
        return
    
    st.markdown("### Key Metrics")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        total_balance = df['balance'].sum()
        st.metric(
            "Total Balance",
            f"${total_balance:,.2f}"
        )
    
    with col2:
        avg_balance = df['balance'].mean()
        st.metric(
            "Average Balance",
            f"${avg_balance:,.2f}"
        )
    
    with col3:
        customer_count = len(df)
        st.metric(
            "Total Customers",
            f"{customer_count:,}"
        )


def render_balance_distribution(df: pd.DataFrame):
    """
    Display distribution of balances by account_type and age_bucket.
    
    Args:
        df: Customer DataFrame
    """
    if df.empty:
        return
    
    st.markdown("---")
    st.markdown("### Balance Distribution Analysis")
    
    col1, col2 = st.columns(2)
    
    # Distribution by account type
    with col1:
        st.markdown("**Average Balance by Account Type**")
        if 'account_type' in df.columns and 'balance' in df.columns:
            balance_by_account = (
                df.groupby('account_type')['balance']
                .mean()
                .reset_index()
                .sort_values('balance', ascending=False)
            )
            if not balance_by_account.empty:
                balance_by_account = balance_by_account.set_index('account_type')
                st.bar_chart(balance_by_account['balance'])
                st.caption("Average account balance by account type")
            else:
                st.caption("Not enough data to show account type distribution.")
        else:
            st.caption("Account type data not available.")
    
    # Distribution by age bucket
    with col2:
        st.markdown("**Average Balance by Age Group**")
        if 'age_bucket' in df.columns and 'balance' in df.columns:
            balance_by_age = (
                df.groupby('age_bucket')['balance']
                .mean()
                .reset_index()
            )
            if not balance_by_age.empty:
                # Sort age buckets logically
                age_order = ['18-25', '26-35', '36-45', '46-55', '56-65', '65+']
                balance_by_age['age_bucket'] = pd.Categorical(
                    balance_by_age['age_bucket'],
                    categories=[a for a in age_order if a in balance_by_age['age_bucket'].values],
                    ordered=True
                )
                balance_by_age = balance_by_age.sort_values('age_bucket')
                balance_by_age = balance_by_age.set_index('age_bucket')
                st.bar_chart(balance_by_age['balance'])
                st.caption("Average account balance by age group")
            else:
                st.caption("Not enough data to show age distribution.")
        else:
            st.caption("Age bucket data not available.")
    
    # Total balance by account type
    st.markdown("**Total Balance by Account Type**")
    if 'account_type' in df.columns and 'balance' in df.columns:
        total_by_account = (
            df.groupby('account_type')['balance']
            .sum()
            .reset_index()
            .sort_values('balance', ascending=False)
        )
        if not total_by_account.empty:
            st.dataframe(
                total_by_account,
                use_container_width=True,
                hide_index=True
            )
            st.caption("Total balance aggregated by account type")


def render_recent_transactions(df: pd.DataFrame):
    """
    Display recent transactions view.
    
    Args:
        df: Transactions DataFrame
    """
    if df.empty:
        st.info("No transaction data available.")
        return
    
    st.markdown("---")
    st.markdown("### Recent Transactions")
    
    # Format transaction dates for display
    display_df = df.copy()
    if 'transaction_date' in display_df.columns:
        display_df['transaction_date'] = display_df['transaction_date'].dt.strftime('%Y-%m-%d %H:%M:%S')
    
    # Select only safe columns to display (no PII)
    safe_columns = ['transaction_id', 'customer_id', 'transaction_date', 
                    'transaction_type', 'amount', 'description']
    display_columns = [col for col in safe_columns if col in display_df.columns]
    
    st.dataframe(
        display_df[display_columns],
        use_container_width=True,
        hide_index=True
    )
    st.caption("Recent transactions (showing only sanitized data, no PII)")
    
    # Transaction type distribution
    st.markdown("**Transaction Type Distribution**")
    if 'transaction_type' in df.columns:
        transaction_counts = df['transaction_type'].value_counts().reset_index()
        transaction_counts.columns = ['Transaction Type', 'Count']
        col1, col2 = st.columns([2, 1])
        
        with col1:
            transaction_chart = transaction_counts.set_index('Transaction Type')
            st.bar_chart(transaction_chart['Count'])
        
        with col2:
            st.dataframe(
                transaction_counts,
                use_container_width=True,
                hide_index=True
            )


def main():
    """
    Main Streamlit application entry point.
    
    Sets up the banking analytics dashboard with:
    - Aggregate metrics
    - Balance distributions
    - Recent transactions
    - All without exposing PII
    """
    st.set_page_config(
        page_title="Banking Analytics Dashboard",
        page_icon="🏦",
        layout="wide",
    )
    
    st.title("🏦 Banking Analytics Dashboard")
    st.markdown("Analytics and insights from banking data (PII-free)")
    
    # Database connection info
    database_url = os.getenv('BANKING_DATABASE_URL')
    if database_url:
        db_type = "PostgreSQL" if database_url.startswith('postgresql') else "SQLite"
        st.sidebar.info(f"📊 Connected to: {db_type}")
    else:
        st.sidebar.info("📊 Using default: SQLite (banking.db)")
        st.sidebar.caption("Set BANKING_DATABASE_URL env var for PostgreSQL")
    
    # Security notice
    st.info(
        "🔒 **Privacy Notice**: This dashboard displays only sanitized data. "
        "All PII fields (names, emails, phone numbers, account numbers) are masked "
        "or pseudonymized. No direct PII is exposed."
    )
    
    # Load data
    try:
        customers_df = load_customer_data()
        transactions_df = load_transaction_data(limit=100)
        
        # Display aggregates
        render_aggregates(customers_df)
        
        # Display balance distributions
        render_balance_distribution(customers_df)
        
        # Display recent transactions
        render_recent_transactions(transactions_df)
        
    except Exception as e:
        st.error(f"Error loading data: {e}")
        st.info(
            "Please ensure the banking database exists and contains data. "
            "Run the ETL pipeline to generate and load data."
        )
    
    # Footer
    st.markdown("---")
    st.caption(
        "Banking Analytics Dashboard • Built with Streamlit • "
        "All data is sanitized and PII-free"
    )


if __name__ == "__main__":
    main()

