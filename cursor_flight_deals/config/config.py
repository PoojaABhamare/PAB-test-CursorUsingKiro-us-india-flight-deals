"""
Configuration management module.

This module handles loading configuration settings from environment variables
and configuration files. It provides a centralized way to access database
connection strings, API keys, and other application settings.
"""

import os
from typing import Optional
from dotenv import load_dotenv


def load_config():
    """
    Load configuration from environment variables.
    
    Loads variables from a .env file if present, and from the system
    environment. This should be called at application startup.
    
    TODO:
        - Load .env file from project root
        - Set default values for optional configuration
        - Validate required configuration variables
    """
    # TODO: Implement config loading
    # load_dotenv()  # Loads .env file from project root
    pass


def get_database_url() -> Optional[str]:
    """
    Get database connection URL from environment variables.
    
    Returns:
        Database connection URL string, or None if not set
    
    Environment variables:
        DATABASE_URL: Full database connection URL
        Or individual components:
        - DB_HOST: Database host
        - DB_PORT: Database port
        - DB_NAME: Database name
        - DB_USER: Database user
        - DB_PASSWORD: Database password
    
    TODO:
        - Read DATABASE_URL from environment
        - Or construct from individual DB_* variables
        - Return formatted connection string
    """
    # TODO: Implement database URL retrieval
    # database_url = os.getenv('DATABASE_URL')
    # if database_url:
    #     return database_url
    # 
    # # Or construct from individual components
    # host = os.getenv('DB_HOST', 'localhost')
    # port = os.getenv('DB_PORT', '5432')
    # name = os.getenv('DB_NAME', 'flight_deals')
    # user = os.getenv('DB_USER', 'user')
    # password = os.getenv('DB_PASSWORD', 'password')
    # return f"postgresql://{user}:{password}@{host}:{port}/{name}"
    pass


def get_api_key(service: str) -> Optional[str]:
    """
    Get API key for a given service from environment variables.
    
    Args:
        service: Name of the service (e.g., 'flight_api')
    
    Returns:
        API key string, or None if not set
    
    TODO:
        - Read API key from environment variable
        - Format: {SERVICE}_API_KEY (e.g., FLIGHT_API_KEY)
        - Add validation for required API keys
    """
    # TODO: Implement API key retrieval
    # key_name = f"{service.upper()}_API_KEY"
    # return os.getenv(key_name)
    pass

