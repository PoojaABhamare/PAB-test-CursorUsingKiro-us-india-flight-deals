"""
Database models for banking analytics.

This module defines SQLAlchemy models for sanitized banking data.
Note: These models should NOT contain PII fields - only sanitized/masked data.
"""

from sqlalchemy import Column, String, Integer, Float, Date, DateTime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Customer(Base):
    """
    SQLAlchemy model for sanitized customer data.
    
    This model contains only non-PII or sanitized fields:
    - customer_id: Unique identifier (not PII)
    - pseudonymized_name: Pseudonymized name (not original PII)
    - masked_account_number: Masked account number (last 4 digits only)
    - anonymized_email: Anonymized email
    - masked_phone: Masked phone number
    - account_type: Account type (Checking, Savings, etc.)
    - balance: Current balance
    - age: Customer age
    - age_bucket: Age group bucket (e.g., "18-25", "26-35", etc.)
    - opening_date: Account opening date
    """
    __tablename__ = 'customers'
    
    customer_id = Column(String, primary_key=True, nullable=False, comment='Unique customer identifier')
    pseudonymized_name = Column(String, nullable=False, comment='Pseudonymized customer name (not PII)')
    masked_account_number = Column(String, nullable=False, comment='Masked account number (last 4 digits)')
    anonymized_email = Column(String, nullable=True, comment='Anonymized email address')
    masked_phone = Column(String, nullable=True, comment='Masked phone number')
    account_type = Column(String, nullable=False, comment='Account type (Checking, Savings, etc.)')
    balance = Column(Float, nullable=False, comment='Current account balance')
    age = Column(Integer, nullable=False, comment='Customer age')
    age_bucket = Column(String, nullable=False, comment='Age group bucket')
    opening_date = Column(Date, nullable=False, comment='Account opening date')
    
    def __repr__(self):
        return f"<Customer(customer_id='{self.customer_id}', account_type='{self.account_type}', balance={self.balance})>"


class Transaction(Base):
    """
    SQLAlchemy model for transaction data.
    
    This model contains transaction information without PII:
    - transaction_id: Unique transaction identifier
    - customer_id: Reference to customer (not PII)
    - transaction_date: Date and time of transaction
    - transaction_type: Type of transaction (Deposit, Withdrawal, etc.)
    - amount: Transaction amount
    - description: Transaction description (sanitized, no PII)
    """
    __tablename__ = 'transactions'
    
    transaction_id = Column(String, primary_key=True, nullable=False, comment='Unique transaction identifier')
    customer_id = Column(String, nullable=False, comment='Reference to customer')
    transaction_date = Column(DateTime, nullable=False, comment='Transaction date and time')
    transaction_type = Column(String, nullable=False, comment='Transaction type (Deposit, Withdrawal, Transfer, etc.)')
    amount = Column(Float, nullable=False, comment='Transaction amount')
    description = Column(String, nullable=True, comment='Transaction description (sanitized)')
    
    def __repr__(self):
        return f"<Transaction(transaction_id='{self.transaction_id}', customer_id='{self.customer_id}', type='{self.transaction_type}', amount={self.amount})>"

