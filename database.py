"""
Database Configuration Module for NzyVisitedPlaces FastAPI Backend

This module sets up SQLAlchemy configuration for PostgreSQL database connection.
It provides the database engine, session management, and base class for models.

Database Configuration:
- Uses environment variables for database connection string (no hardcoded credentials)
- DATABASE_URL: Used for cloud platforms (e.g., Render.com) - automatically set by cloud provider
- DATABASE_LOCAL: Used for local development - set in .env file
- Format: postgresql://user:password@host:port/database

Usage:
    from database import SessionLocal, engine, Base
    from models import Location
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Use session
    db = SessionLocal()
    try:
        # database operations
        pass
    finally:
        db.close()
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Load environment variables from .env file (for local development)
# This won't affect cloud deployments where env vars are set directly
from dotenv import load_dotenv
load_dotenv()

# Database connection URL
# Priority: DATABASE_URL (for cloud) -> DATABASE_LOCAL (for localhost)
# Format: postgresql://user:password@host:port/database
DATABASE_URL = os.getenv("DATABASE_URL") or os.getenv("DATABASE_LOCAL")

# Determine which environment variable was used (for logging)
env_source = DATABASE_URL
print(f" ********* Database connection configured to use: {env_source}")

# Create SQLAlchemy engine
# echo=True enables SQL query logging (set to False in production)
engine = create_engine(
    DATABASE_URL,
    echo=False,  # Set to True to see SQL queries in console
    pool_pre_ping=True,  # Verify connections before using them
)

# SessionLocal class for creating database sessions
# autocommit=False: Changes must be explicitly committed
# autoflush=False: Changes are not automatically flushed to database
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for SQLAlchemy models
Base = declarative_base()

def init_db():
    """
    Initialize the database by creating all tables.
    
    This function should be called when the application starts
    to ensure all tables exist in the database.
    
    Note: Make sure the database 'nzy_locations' exists before calling this.
    You can create it using the setup_database.sql script.
    """
    Base.metadata.create_all(bind=engine)


def get_db():
    """
    Dependency function for FastAPI endpoints to get database session.
    
    This is a generator function that yields a database session
    and ensures it's properly closed after use.
    
    Usage in FastAPI:
        @app.post("/example")
        def example(db: Session = Depends(get_db)):
            # use db here
            pass
    
    Yields:
        SQLAlchemy Session object
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

