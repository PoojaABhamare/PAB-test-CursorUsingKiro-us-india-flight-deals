# PostgreSQL Setup for Banking Analytics

## Quick Setup Guide

### Step 1: Install PostgreSQL (if not already installed)

**macOS**:
```bash
brew install postgresql@14
brew services start postgresql@14
```

**Linux (Ubuntu/Debian)**:
```bash
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib
sudo systemctl start postgresql
```

**Windows**:
Download and install from: https://www.postgresql.org/download/windows/

### Step 2: Create Database and User

```bash
# Connect to PostgreSQL
psql postgres

# Create database
CREATE DATABASE banking;

# Create user (optional, or use existing postgres user)
CREATE USER banking_user WITH PASSWORD 'your_secure_password';

# Grant privileges
GRANT ALL PRIVILEGES ON DATABASE banking TO banking_user;

# Exit
\q
```

### Step 3: Configure Connection

**Option A: Using .env file (Recommended)**

1. Copy the example file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and fill in your PostgreSQL credentials:
   ```bash
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=banking
   DB_USER=banking_user
   DB_PASSWORD=your_secure_password
   ```

   Or use full connection URL:
   ```bash
   BANKING_DATABASE_URL=postgresql://banking_user:your_secure_password@localhost:5432/banking
   ```

**Option B: Using Environment Variables**

```bash
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=banking
export DB_USER=banking_user
export DB_PASSWORD=your_secure_password
```

Or:
```bash
export BANKING_DATABASE_URL=postgresql://banking_user:your_secure_password@localhost:5432/banking
```

### Step 4: Run ETL Pipeline

The ETL pipeline will automatically create tables in PostgreSQL:

```bash
python src/banking/pipeline/load_to_db.py
```

### Step 5: Run Dashboard

```bash
streamlit run src/banking/dashboard/app.py
```

The dashboard will automatically connect to PostgreSQL and display the database type in the sidebar.

## Verification

### Check Connection

```python
import os
from src.banking.db.connection import get_engine

engine = get_engine()
print(f"Database: {engine.url}")
# Should show: postgresql://user:pass@host:port/database
```

### Check Tables

```bash
psql -U banking_user -d banking -c "\dt"
# Should show: customers, transactions
```

## Troubleshooting

### Connection Refused
- Ensure PostgreSQL is running: `brew services list` (macOS) or `sudo systemctl status postgresql` (Linux)
- Check firewall settings
- Verify host and port are correct

### Authentication Failed
- Verify username and password in `.env` file
- Check PostgreSQL user permissions: `\du` in psql

### Database Does Not Exist
- Create database: `CREATE DATABASE banking;`
- Or update `DB_NAME` in `.env` to existing database

## Switching Back to SQLite

To switch back to SQLite, simply remove or comment out the database configuration in `.env`:

```bash
# BANKING_DATABASE_URL=...
# DB_HOST=...
# DB_USER=...
```

The system will automatically fall back to SQLite.
