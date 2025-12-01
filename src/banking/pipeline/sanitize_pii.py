"""
PII sanitization utilities.

This module provides functions to mask, anonymize, or pseudonymize
Personally Identifiable Information (PII) fields in banking data.
"""

import pandas as pd
import hashlib
import re
from typing import Dict, Any


def mask_account_number(account_number: str) -> str:
    """
    Mask account number, showing only last 4 digits.
    
    Args:
        account_number: Original account number
    
    Returns:
        Masked account number (e.g., "****1234")
    """
    if pd.isna(account_number) or account_number is None:
        return "****"
    
    account_str = str(account_number).strip()
    if len(account_str) <= 4:
        return "****" + account_str
    return "****" + account_str[-4:]


def anonymize_email(email: str) -> str:
    """
    Anonymize email address while preserving domain structure.
    
    Args:
        email: Original email address
    
    Returns:
        Anonymized email (e.g., "user123@example.com" -> "anon_123@example.com")
    """
    if pd.isna(email) or email is None:
        return None
    
    email_str = str(email).strip()
    if '@' not in email_str:
        return email_str
    
    username, domain = email_str.split('@', 1)
    # Create anonymized username based on hash of original
    username_hash = hashlib.md5(username.encode()).hexdigest()[:8]
    return f"anon_{username_hash}@{domain}"


def mask_phone_number(phone_number: str) -> str:
    """
    Mask phone number, showing only last 4 digits.
    
    Args:
        phone_number: Original phone number
    
    Returns:
        Masked phone number (e.g., "***-***-1234")
    """
    if pd.isna(phone_number) or phone_number is None:
        return None
    
    phone_str = str(phone_number).strip()
    # Remove any non-digit characters for processing
    digits_only = ''.join(filter(str.isdigit, phone_str))
    
    if len(digits_only) <= 4:
        return "***-***-" + digits_only
    last_four = digits_only[-4:]
    
    # Preserve original format if it had dashes
    if '-' in phone_str:
        return "***-***-" + last_four
    else:
        return "***" + last_four


def pseudonymize_name(full_name: str, customer_id: str) -> str:
    """
    Replace full name with pseudonymized identifier.
    
    Args:
        full_name: Original full name
        customer_id: Customer ID to use for pseudonymization
    
    Returns:
        Pseudonymized name (e.g., "Customer_12345")
    """
    # Use customer_id to create consistent pseudonym
    # Extract numeric part from customer_id if present
    if customer_id and isinstance(customer_id, str):
        # Extract numbers from customer_id (e.g., "CUST000001" -> "000001")
        numbers = re.findall(r'\d+', customer_id)
        if numbers:
            return f"Customer_{numbers[0]}"
    return f"Customer_{customer_id}"


def sanitize_customer_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply PII sanitization to customer DataFrame.
    
    Args:
        df: Raw customer DataFrame with PII fields
    
    Returns:
        Sanitized DataFrame with masked/anonymized PII
    """
    df_sanitized = df.copy()
    
    # Apply PII sanitization
    if 'account_number' in df_sanitized.columns:
        df_sanitized['masked_account_number'] = df_sanitized['account_number'].apply(mask_account_number)
        df_sanitized = df_sanitized.drop(columns=['account_number'])
    
    if 'email' in df_sanitized.columns:
        df_sanitized['anonymized_email'] = df_sanitized['email'].apply(anonymize_email)
        df_sanitized = df_sanitized.drop(columns=['email'])
    
    if 'phone_number' in df_sanitized.columns:
        df_sanitized['masked_phone'] = df_sanitized['phone_number'].apply(mask_phone_number)
        df_sanitized = df_sanitized.drop(columns=['phone_number'])
    
    if 'full_name' in df_sanitized.columns and 'customer_id' in df_sanitized.columns:
        df_sanitized['pseudonymized_name'] = df_sanitized.apply(
            lambda row: pseudonymize_name(row['full_name'], row['customer_id']),
            axis=1
        )
        df_sanitized = df_sanitized.drop(columns=['full_name'])
    
    # Add age_bucket based on age
    if 'age' in df_sanitized.columns:
        def get_age_bucket(age):
            if age < 26:
                return "18-25"
            elif age < 36:
                return "26-35"
            elif age < 46:
                return "36-45"
            elif age < 56:
                return "46-55"
            elif age < 66:
                return "56-65"
            else:
                return "65+"
        
        df_sanitized['age_bucket'] = df_sanitized['age'].apply(get_age_bucket)
    
    # Remove address (PII) if present
    if 'address' in df_sanitized.columns:
        df_sanitized = df_sanitized.drop(columns=['address'])
    
    return df_sanitized


def sanitize_transaction_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply sanitization to transaction DataFrame.
    
    Args:
        df: Raw transaction DataFrame
    
    Returns:
        Sanitized transaction DataFrame
    """
    df_sanitized = df.copy()
    
    # Ensure description doesn't contain PII
    # In a real scenario, you might want to check for patterns
    # For now, we'll just keep the description as-is since it's generated synthetically
    # but in production, you'd want to scan and remove any potential PII
    
    return df_sanitized

