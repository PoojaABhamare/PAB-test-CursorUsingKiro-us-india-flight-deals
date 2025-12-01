"""
Database connection helpers for banking analytics.

This module provides utilities for creating SQLAlchemy engines and sessions
for banking database operations. Supports both SQLite and PostgreSQL.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from typing import Optional
import os
from pathlib import Path

# Load environment variables from .env file if it exists
try:
    from dotenv import load_dotenv
    project_root = Path(__file__).parent.parent.parent.parent
    env_file = project_root / '.env'
    if env_file.exists():
        load_dotenv(env_file)
except ImportError:
    pass  # python-dotenv not installed, skip


def get_engine(database_url: Optional[str] = None):
    """
    Create and return a SQLAlchemy engine for banking database.
    
    Supports both SQLite and PostgreSQL:
    - SQLite: sqlite:///path/to/banking.db (default)
    - PostgreSQL: postgresql://user:password@host:port/database
    
    Args:
        database_url: Optional database connection URL. If not provided,
                     will check environment variable BANKING_DATABASE_URL,
                     or default to SQLite database at 'banking.db' in project root.
    
    Returns:
        SQLAlchemy engine instance
    
    Examples:
        # SQLite (default)
        engine = get_engine()
        
        # PostgreSQL from environment variable
        # Set BANKING_DATABASE_URL=postgresql://user:pass@localhost:5432/banking
        engine = get_engine()
        
        # PostgreSQL explicit
        engine = get_engine("postgresql://user:pass@localhost:5432/banking")
    """
    if database_url is None:
        # Check environment variable first (supports PostgreSQL)
        database_url = os.getenv('BANKING_DATABASE_URL')
        
        if database_url is None:
            # Default to PostgreSQL if DB_* environment variables are set
            db_host = os.getenv('DB_HOST', 'localhost')
            db_port = os.getenv('DB_PORT', '5432')
            db_name = os.getenv('DB_NAME', 'banking')
            db_user = os.getenv('DB_USER')
            db_password = os.getenv('DB_PASSWORD')
            
            if db_user and db_password:
                # Use PostgreSQL if credentials are provided
                database_url = f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
            else:
                # Fallback to SQLite if PostgreSQL credentials not available
                project_root = Path(__file__).parent.parent.parent.parent
                db_path = project_root / "banking.db"
                database_url = f"sqlite:///{db_path}"
    
    # Create engine with appropriate configuration
    if database_url.startswith('postgresql'):
        # PostgreSQL configuration
        engine = create_engine(
            database_url,
            pool_pre_ping=True,  # Verify connections before using
            pool_size=5,
            max_overflow=10
        )
    else:
        # SQLite configuration
        engine = create_engine(database_url, echo=False)
    
    return engine


def get_session(engine=None) -> Session:
    """
    Create and return a SQLAlchemy session.
    
    Args:
        engine: Optional SQLAlchemy engine. If not provided, will create
               a new engine using get_engine()
    
    Returns:
        SQLAlchemy session instance
    
    TODO:
        - Implement session management (context manager)
        - Add session configuration options
        - Handle session cleanup properly
    """
    if engine is None:
        engine = get_engine()
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    return session


def create_tables(engine=None):
    """
    Create all database tables defined in models.
    
    Args:
        engine: Optional SQLAlchemy engine. If not provided, will create
               a new engine using get_engine()
    """
    from src.banking.db.models import Base
    if engine is None:
        engine = get_engine()
    Base.metadata.create_all(bind=engine)

