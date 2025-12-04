#!/bin/bash
# Quick PostgreSQL setup script for banking analytics

echo "=== PostgreSQL Setup for Banking Analytics ==="
echo ""

# Check if PostgreSQL is installed
if ! command -v psql &> /dev/null; then
    echo "PostgreSQL is not installed."
    echo ""
    echo "To install on macOS:"
    echo "  brew install postgresql@14"
    echo "  brew services start postgresql@14"
    echo ""
    echo "To install on Linux:"
    echo "  sudo apt-get install postgresql postgresql-contrib"
    echo "  sudo systemctl start postgresql"
    echo ""
    exit 1
fi

echo "PostgreSQL is installed."
echo ""
read -p "Enter PostgreSQL username (default: postgres): " DB_USER
DB_USER=${DB_USER:-postgres}

read -sp "Enter PostgreSQL password: " DB_PASSWORD
echo ""

read -p "Enter database name (default: banking): " DB_NAME
DB_NAME=${DB_NAME:-banking}

read -p "Enter host (default: localhost): " DB_HOST
DB_HOST=${DB_HOST:-localhost}

read -p "Enter port (default: 5432): " DB_PORT
DB_PORT=${DB_PORT:-5432}

# Create .env file
cat > .env << ENVEOF
# PostgreSQL Configuration
BANKING_DATABASE_URL=postgresql://${DB_USER}:${DB_PASSWORD}@${DB_HOST}:${DB_PORT}/${DB_NAME}
ENVEOF

echo ""
echo "✓ Created .env file with PostgreSQL configuration"
echo ""
echo "Next steps:"
echo "1. Create the database:"
echo "   psql -U ${DB_USER} -c 'CREATE DATABASE ${DB_NAME};'"
echo ""
echo "2. Run the ETL pipeline:"
echo "   python src/banking/pipeline/load_to_db.py"
echo ""
echo "3. Start the dashboard:"
echo "   streamlit run src/banking/dashboard/app.py"
