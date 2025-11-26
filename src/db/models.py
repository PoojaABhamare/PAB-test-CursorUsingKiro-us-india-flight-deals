"""
Database models for the flight deals application.

This module defines SQLAlchemy models based on the Excel schema:
- flight_id: unique string identifier
- origin: airport code (e.g., JFK, SFO, ORD, LAX)
- destination: airport code (e.g., BOM, DEL, BLR, HYD)
- departure_date: date in YYYY-MM-DD format
- return_date: date in YYYY-MM-DD format
- airline: airline name (Air India, Emirates, Qatar, United, Etihad)
- price_usd: integer price in USD (400-2000)
- stops: integer number of stops (0, 1, or 2)
- fare_class: string fare class (Economy, Premium Economy, Business)
- rating: float rating between 3.0 and 5.0
"""

from sqlalchemy import Column, String, Integer, Date, Float
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Flights(Base):
    """
    SQLAlchemy model representing the flights table.
    
    Maps to the Excel schema columns with appropriate data types:
    - String fields for IDs, codes, and text
    - Integer fields for price and stops
    - Date fields for departure and return dates
    - Float field for airline rating
    """
    __tablename__ = 'flights'
    
    flight_id = Column(String, primary_key=True, nullable=False, comment='Unique flight identifier')
    origin = Column(String, nullable=False, comment='Origin airport code (e.g., JFK, SFO, ORD, LAX)')
    destination = Column(String, nullable=False, comment='Destination airport code (e.g., BOM, DEL, BLR, HYD)')
    departure_date = Column(Date, nullable=False, comment='Departure date in YYYY-MM-DD format')
    return_date = Column(Date, nullable=False, comment='Return date in YYYY-MM-DD format')
    airline = Column(String, nullable=False, comment='Airline name')
    price_usd = Column(Integer, nullable=False, comment='Price in USD (typically 400-2000)')
    stops = Column(Integer, nullable=False, comment='Number of stops (0, 1, or 2)')
    fare_class = Column(String, nullable=False, comment='Fare class (Economy, Premium Economy, Business)')
    rating = Column(Float, nullable=False, comment='Airline rating between 3.0 and 5.0')
    
    def __repr__(self):
        return f"<Flights(flight_id='{self.flight_id}', origin='{self.origin}', destination='{self.destination}', airline='{self.airline}', price_usd={self.price_usd}, rating={self.rating})>"

