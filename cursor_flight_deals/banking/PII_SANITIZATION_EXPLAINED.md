# PII Sanitization Process Explained

This document explains how sensitive Personally Identifiable Information (PII) is protected throughout the banking analytics pipeline.

## 🔒 Data Flow & Protection Layers

```
Raw CSV (with PII)
    ↓
ETL Pipeline (sanitizes PII)
    ↓
Database (only sanitized data stored)
    ↓
Dashboard (queries only sanitized fields)
```

## 📊 Step-by-Step PII Sanitization

### **Step 1: Raw Data (CSV Files) - Contains PII**

**Location**: `data/banking/customers_raw.csv`

**Example Raw Data**:
```csv
customer_id,full_name,phone_number,email,account_number,...
CUST000001,Jane Smith,959-481-5012,jane.smith@example.com,4163119785,...
```

**PII Fields Present**:
- ✅ `full_name`: "Jane Smith" (PII)
- ✅ `phone_number`: "959-481-5012" (PII)
- ✅ `email`: "jane.smith@example.com" (PII)
- ✅ `account_number`: "4163119785" (PII)
- ✅ `address`: "3757 Main St, City, ST 28289" (PII)

---

### **Step 2: ETL Pipeline - Sanitization Functions**

**Location**: `src/banking/pipeline/sanitize_pii.py`

#### **1. Account Number Masking**

**Function**: `mask_account_number()`

**How it works**:
- Takes full account number: `"4163119785"`
- Extracts last 4 digits: `"9785"`
- Replaces all other digits with asterisks: `"****9785"`

**Example**:
```python
Input:  "4163119785"
Output: "****9785"
```

**Code**:
```python
def mask_account_number(account_number: str) -> str:
    account_str = str(account_number).strip()
    if len(account_str) <= 4:
        return "****" + account_str
    return "****" + account_str[-4:]  # Last 4 digits only
```

---

#### **2. Email Anonymization**

**Function**: `anonymize_email()`

**How it works**:
- Takes email: `"jane.smith@example.com"`
- Splits into username and domain: `"jane.smith"` and `"example.com"`
- Creates MD5 hash of username: `hashlib.md5("jane.smith".encode()).hexdigest()[:8]`
- Replaces username with anonymized version: `"anon_a1b2c3d4@example.com"`
- **Preserves domain** for analytics (e.g., to see which email providers customers use)

**Example**:
```python
Input:  "jane.smith@example.com"
Output: "anon_a1b2c3d4@example.com"  # Hash is deterministic
```

**Code**:
```python
def anonymize_email(email: str) -> str:
    username, domain = email_str.split('@', 1)
    username_hash = hashlib.md5(username.encode()).hexdigest()[:8]
    return f"anon_{username_hash}@{domain}"
```

**Why preserve domain?**
- Allows analytics on email provider distribution
- No PII risk since username is anonymized

---

#### **3. Phone Number Masking**

**Function**: `mask_phone_number()`

**How it works**:
- Takes phone number: `"959-481-5012"`
- Extracts last 4 digits: `"5012"`
- Replaces all other digits with asterisks: `"***-***-5012"`
- Preserves formatting (dashes) if present

**Example**:
```python
Input:  "959-481-5012"
Output: "***-***-5012"

Input:  "9594815012"  # No dashes
Output: "***5012"
```

**Code**:
```python
def mask_phone_number(phone_number: str) -> str:
    digits_only = ''.join(filter(str.isdigit, phone_str))
    last_four = digits_only[-4:]
    if '-' in phone_str:
        return "***-***-" + last_four
    else:
        return "***" + last_four
```

---

#### **4. Name Pseudonymization**

**Function**: `pseudonymize_name()`

**How it works**:
- Takes full name: `"Jane Smith"` and customer_id: `"CUST000001"`
- Extracts numeric part from customer_id: `"000001"`
- Replaces name with pseudonym: `"Customer_000001"`
- **Deterministic**: Same customer_id always produces same pseudonym

**Example**:
```python
Input:  full_name="Jane Smith", customer_id="CUST000001"
Output: "Customer_000001"

Input:  full_name="John Doe", customer_id="CUST000002"
Output: "Customer_000002"
```

**Code**:
```python
def pseudonymize_name(full_name: str, customer_id: str) -> str:
    numbers = re.findall(r'\d+', customer_id)  # Extract "000001"
    if numbers:
        return f"Customer_{numbers[0]}"  # "Customer_000001"
    return f"Customer_{customer_id}"
```

**Why use customer_id?**
- Ensures consistency (same customer always gets same pseudonym)
- Allows tracking same customer across transactions
- No way to reverse-engineer original name

---

#### **5. Address Removal**

**Function**: `sanitize_customer_data()`

**How it works**:
- Address is **completely removed** (not masked)
- Too much PII risk to keep even partially

**Code**:
```python
if 'address' in df_sanitized.columns:
    df_sanitized = df_sanitized.drop(columns=['address'])  # Completely removed
```

---

### **Step 3: Sanitized Data Structure**

**After sanitization, the DataFrame has**:

**Original PII Fields** → **Sanitized Fields**:
- ❌ `full_name` → ✅ `pseudonymized_name` ("Customer_000001")
- ❌ `phone_number` → ✅ `masked_phone` ("***-***-5012")
- ❌ `email` → ✅ `anonymized_email` ("anon_a1b2c3d4@example.com")
- ❌ `account_number` → ✅ `masked_account_number` ("****9785")
- ❌ `address` → ❌ **REMOVED** (not stored at all)

**Non-PII Fields** (kept as-is):
- ✅ `customer_id` (not PII - just an identifier)
- ✅ `account_type`
- ✅ `balance`
- ✅ `age`
- ✅ `age_bucket` (derived from age)
- ✅ `opening_date`

---

### **Step 4: Database Storage**

**Location**: `src/banking/db/models.py`

**Important**: The database models **only define sanitized fields**:

```python
class Customer(Base):
    customer_id = Column(String, primary_key=True)
    pseudonymized_name = Column(String)      # ✅ Sanitized
    masked_account_number = Column(String)   # ✅ Sanitized
    anonymized_email = Column(String)       # ✅ Sanitized
    masked_phone = Column(String)           # ✅ Sanitized
    # NO full_name, phone_number, email, account_number fields!
```

**What gets stored in database**:
```sql
INSERT INTO customers VALUES (
    'CUST000001',
    'Customer_000001',        -- pseudonymized_name
    '****9785',               -- masked_account_number
    'anon_a1b2c3d4@example.com', -- anonymized_email
    '***-***-5012',           -- masked_phone
    'Checking',
    29729.38,
    20,
    '18-25',
    '2016-04-04'
);
```

**Original PII is NEVER stored in the database!**

---

### **Step 5: Dashboard Queries**

**Location**: `src/banking/dashboard/app.py`

#### **Explicit Column Selection**

The dashboard **explicitly selects only sanitized columns** in SQL queries:

```python
query = """
SELECT 
    customer_id,
    pseudonymized_name,        -- ✅ Only sanitized name
    masked_account_number,     -- ✅ Only masked account
    anonymized_email,          -- ✅ Only anonymized email
    masked_phone,              -- ✅ Only masked phone
    account_type,
    balance,
    age,
    age_bucket,
    opening_date
FROM customers
"""
```

**Key Protection**: 
- ❌ Never uses `SELECT *` (which could accidentally include PII)
- ✅ Explicitly lists only safe columns
- ✅ Column names themselves indicate sanitization (`masked_`, `anonymized_`, `pseudonymized_`)

#### **Safe Column Filtering**

In transaction display, only safe columns are shown:

```python
safe_columns = ['transaction_id', 'customer_id', 'transaction_date', 
                'transaction_type', 'amount', 'description']
display_columns = [col for col in safe_columns if col in display_df.columns]
```

---

## 🛡️ Multiple Layers of Protection

### **Layer 1: ETL Sanitization**
- Raw PII is transformed before database insertion
- Original PII fields are dropped from DataFrame
- Only sanitized versions are created

### **Layer 2: Database Schema**
- Database models don't even define PII fields
- Impossible to accidentally store raw PII
- Schema enforces sanitized structure

### **Layer 3: Dashboard Queries**
- Explicit column selection (no `SELECT *`)
- Only sanitized column names are used
- Safe column filtering in display logic

### **Layer 4: Code Review**
- Column names clearly indicate sanitization (`masked_`, `anonymized_`, `pseudonymized_`)
- Easy to spot if raw PII fields are accidentally used

---

## 📋 Example: Complete Transformation

### **Before (Raw CSV)**:
```csv
customer_id,full_name,phone_number,email,account_number,balance
CUST000001,Jane Smith,959-481-5012,jane.smith@example.com,4163119785,29729.38
```

### **After (Database)**:
```sql
customer_id: CUST000001
pseudonymized_name: Customer_000001
masked_account_number: ****9785
anonymized_email: anon_a1b2c3d4@example.com
masked_phone: ***-***-5012
balance: 29729.38
```

### **In Dashboard**:
- Displays: "Customer_000001" (not "Jane Smith")
- Displays: "****9785" (not "4163119785")
- Displays: "anon_a1b2c3d4@example.com" (not "jane.smith@example.com")
- Displays: "***-***-5012" (not "959-481-5012")

---

## ✅ Verification Checklist

To verify PII protection is working:

1. **Check CSV files**: Should contain raw PII ✅
2. **Check database schema**: Should NOT have `full_name`, `phone_number`, `email`, `account_number` columns ✅
3. **Check database content**: Query database directly - should only see sanitized values ✅
4. **Check dashboard queries**: Should explicitly select sanitized columns only ✅
5. **Check dashboard display**: Should never show raw PII fields ✅

---

## 🔍 How to Verify It's Working

### **1. Check Database Schema**:
```sql
.schema customers
-- Should show: pseudonymized_name, masked_account_number, etc.
-- Should NOT show: full_name, phone_number, email, account_number
```

### **2. Query Database Directly**:
```python
import sqlite3
conn = sqlite3.connect('banking.db')
df = pd.read_sql("SELECT * FROM customers LIMIT 1", conn)
print(df.columns)
# Should NOT contain: full_name, phone_number, email, account_number
```

### **3. Check Dashboard Code**:
- Search for `full_name` → Should only appear in sanitization code
- Search for `phone_number` → Should only appear in sanitization code
- Search for `account_number` → Should only appear in sanitization code

---

## 🎯 Summary

**PII Protection Strategy**:
1. **Masking**: Show partial data (last 4 digits) - Account numbers, Phone numbers
2. **Anonymization**: Replace with hash-based pseudonym - Email addresses
3. **Pseudonymization**: Replace with consistent identifier - Names
4. **Removal**: Completely delete - Addresses
5. **Schema Enforcement**: Database models prevent storing raw PII
6. **Query Protection**: Dashboard explicitly selects only safe columns

**Result**: Even if someone gains access to the database or dashboard, they cannot see original PII values - only sanitized versions that cannot be reverse-engineered to identify individuals.

