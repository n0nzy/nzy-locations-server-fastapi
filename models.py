"""
SQLAlchemy Models for NzyVisitedPlaces Database

This module defines the database models (tables) for storing location data.
The models match the JSON structure used in the FastAPI endpoints.

Models:
    Location - Stores location data submitted by the Android app
"""

from sqlalchemy import Column, Integer, String, Float, BigInteger, DateTime
from sqlalchemy.sql import func
from database import Base


class Location(Base):
    """
    Location model - Represents a visited location record
    
    This table stores all location data submitted by the Android app,
    including GPS coordinates, address information, device details,
    and client IP address.
    
    Table: locations
    
    Fields:
        id: Auto-incrementing primary key
        latitude: GPS latitude coordinate
        longitude: GPS longitude coordinate
        location_name: Short name/description of the location
        full_address: Complete geocoded address
        timestamp: Unix timestamp in milliseconds when location was captured
        device_id: Android device ID
        device_manufacturer_model: Device manufacturer and model name
        device_os: Operating system and version
        app_version: Version of the Android app
        client_ip: IP address of the client (captured server-side)
        received_at: Server timestamp when data was received (auto-generated)
    """
    
    __tablename__ = "locations"
    
    # Primary key - auto-incrementing integer
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # GPS coordinates
    latitude = Column(Float, nullable=False, index=True)
    longitude = Column(Float, nullable=False, index=True)
    
    # Location information
    location_name = Column(String(500), nullable=False)
    full_address = Column(String(1000), nullable=False)
    
    # Timestamp from client device (Unix timestamp in milliseconds)
    timestamp = Column(BigInteger, nullable=False, index=True)
    
    # Device information
    device_id = Column(String(255), nullable=True)  # Optional field
    device_manufacturer_model = Column(String(255), nullable=False)
    device_os = Column(String(100), nullable=False)
    app_version = Column(String(50), nullable=False)
    
    # Server-side captured information
    client_ip = Column(String(45), nullable=False)  # IPv6 max length is 45
    received_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    def __repr__(self):
        """String representation of Location object"""
        return f"<Location(id={self.id}, name='{self.location_name}', timestamp={self.timestamp})>"
    
    def to_dict(self):
        """
        Convert Location object to dictionary
        
        Useful for JSON serialization and API responses.
        
        Returns:
            dict: Dictionary representation of the location
        """
        return {
            "id": self.id,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "location_name": self.location_name,
            "full_address": self.full_address,
            "timestamp": self.timestamp,
            "device_id": self.device_id,
            "device_manufacturer_model": self.device_manufacturer_model,
            "device_os": self.device_os,
            "app_version": self.app_version,
            "client_ip": self.client_ip,
            "received_at": self.received_at.isoformat() if self.received_at else None
        }

