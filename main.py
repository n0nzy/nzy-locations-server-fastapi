"""
FastAPI Backend for NzyVisitedPlaces App

This backend server receives location data from the Android app and stores it.
It captures the client's IP address server-side and saves all location information.

Features:
- POST /locations endpoint to receive location data
- Automatic IP address capture from request headers
- CORS enabled for cross-origin requests
- JSON validation using Pydantic models

Setup Instructions:
1. Install Python 3.8 or higher
2. Install dependencies: pip install -r requirements.txt
3. Run the server: uvicorn main:app --host 0.0.0.0 --port 8000 --reload
4. The server will be available at http://localhost:8000
5. API documentation available at http://localhost:8000/docs

API Endpoints:
- GET / - API information and available routes
- POST /locations - Receive and store location data from the app
- GET /locations - Retrieve all saved locations
"""

from fastapi import FastAPI, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from sqlalchemy.orm import Session
import json
import os

# Import database components
from database import SessionLocal, engine, init_db, get_db
from models import Location as LocationModel

# Initialize FastAPI app
app = FastAPI(
    title="NzyVisitedPlaces API",
    description="Backend API for receiving location data from the Android app",
    version="1.0.0"
)

# Initialize database tables on startup
@app.on_event("startup")
async def startup_event():
    """
    Initialize database when application starts.
    Creates all tables if they don't exist.
    """
    try:
        init_db()
        print("✓ Database tables initialized successfully")
    except Exception as e:
        print(f"⚠ Warning: Could not initialize database: {str(e)}")
        print("  The application will continue using JSON file storage only.")

# Configure CORS (Cross-Origin Resource Sharing)
# This allows the Android app to make requests to this server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins (change in production for security)
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)

# Pydantic model for location data validation
class LocationData(BaseModel):
    """
    LocationData model - Validates incoming location data from the app
    
    All fields match the JSON structure sent by the Android app.
    The IP address is NOT included here as it's captured server-side.
    """
    latitude: float = Field(..., description="Latitude coordinate from GPS")
    longitude: float = Field(..., description="Longitude coordinate from GPS")
    location_name: str = Field(..., description="Short name of the location")
    full_address: str = Field(..., description="Complete address from Geocoder")
    timestamp: int = Field(..., description="Unix timestamp in milliseconds")
    device_id: Optional[str] = Field(None, description="Device ID (Android ID)")
    device_manufacturer_model: str = Field(..., description="Device manufacturer and model")
    device_os: str = Field(..., description="Operating system and version")
    app_version: str = Field(..., description="App version")
    
    class Config:
        json_schema_extra = {
            "example": {
                "latitude": 37.7749,
                "longitude": -122.4194,
                "location_name": "San Francisco",
                "full_address": "San Francisco, CA 94102, USA",
                "timestamp": 1700000000000,
                "device_id": "abc123def456",
                "device_manufacturer_model": "Samsung SM-G991B",
                "device_os": "Android 14",
                "app_version": "1.0"
            }
        }


class LocationResponse(BaseModel):
    """
    LocationResponse model - Response sent back to the app
    """
    success: bool = Field(..., description="Whether the operation was successful")
    message: str = Field(..., description="Response message")
    location_id: Optional[str] = Field(None, description="ID assigned to the saved location")


def get_client_ip(request: Request) -> str:
    """
    Extract the client's IP address from the request
    
    Checks multiple headers to handle proxies and load balancers:
    - X-Forwarded-For: Set by proxies/load balancers
    - X-Real-IP: Set by nginx and other reverse proxies
    - request.client.host: Direct connection IP
    
    Args:
        request: FastAPI Request object
        
    Returns:
        Client IP address as a string
    """
    # Check X-Forwarded-For header (used by proxies)
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        # X-Forwarded-For can contain multiple IPs, take the first one
        return forwarded_for.split(",")[0].strip()
    
    # Check X-Real-IP header (used by nginx)
    real_ip = request.headers.get("X-Real-IP")
    if real_ip:
        return real_ip
    
    # Fall back to direct connection IP
    return request.client.host if request.client else "unknown"


def save_location_to_file(location_data: dict, filename: str = "locations.json"):
    """
    Save location data to a JSON file
    
    This is a simple file-based storage for demonstration.
    In production, you would use a proper database (PostgreSQL, MongoDB, etc.)
    
    Args:
        location_data: Dictionary containing all location information
        filename: Name of the JSON file to save to
    """
    # Load existing locations if file exists
    if os.path.exists(filename):
        with open(filename, 'r') as f:
            try:
                locations = json.load(f)
            except json.JSONDecodeError:
                locations = []
    else:
        locations = []
    
    # Add new location
    locations.append(location_data)
    
    # Save back to file
    with open(filename, 'w') as f:
        json.dump(locations, f, indent=2)


@app.get("/")
async def root():
    """
    Root endpoint - API information
    
    Returns basic information about the API and available endpoints.
    """
    return {
        "name": "NzyVisitedPlaces API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "POST /locations": "Submit location data",
            "GET /locations": "Retrieve saved locations",
            "GET /docs": "API documentation (Swagger UI)",
            "GET /redoc": "API documentation (ReDoc)"
        }
    }


@app.post("/locations", response_model=LocationResponse)
async def create_location(location: LocationData, request: Request, db: Session = Depends(get_db)):
    """
    POST /locations - Receive and store location data from the app
    
    This endpoint:
    1. Receives location data from the Android app
    2. Validates the data using Pydantic model
    3. Captures the client's IP address from request headers
    4. Saves all data to PostgreSQL database
    5. Saves all data to JSON file (backup)
    6. Returns success response
    
    Sample Request Body:
    ```json
    {
      "latitude": 37.7749,
      "longitude": -122.4194,
      "location_name": "San Francisco City Hall",
      "full_address": "1 Dr Carlton B Goodlett Pl, San Francisco, CA 94102, USA",
      "timestamp": 1700000000000,
      "device_id": "abc123def456",
      "device_manufacturer_model": "Samsung SM-G991B",
      "device_os": "Android 14",
      "app_version": "1.0"
    }
    ```
    
    Sample Success Response:
    ```json
    {
      "success": true,
      "message": "Location data received and saved successfully (PostgreSQL + JSON)",
      "location_id": "1700000000000"
    }
    ```
    The suffix switches to `(PostgreSQL only)` or `(JSON only)` if one of the persistence layers fails.
    
    Args:
        location: LocationData object from request body
        request: FastAPI Request object (for IP extraction)
        db: Database session (injected via dependency)
        
    Returns:
        LocationResponse with success status and message
    """
    db_saved = False
    json_saved = False
    location_id = None
    
    try:
        # Capture client IP address server-side
        client_ip = get_client_ip(request)
        
        # Create complete location record with IP address
        location_record = {
            "latitude": location.latitude,
            "longitude": location.longitude,
            "location_name": location.location_name,
            "full_address": location.full_address,
            "timestamp": location.timestamp,
            "device_id": location.device_id,
            "device_manufacturer_model": location.device_manufacturer_model,
            "device_os": location.device_os,
            "app_version": location.app_version,
            "client_ip": client_ip,  # IP captured server-side
            "received_at": datetime.utcnow().isoformat()  # Server timestamp
        }
        
        # Save to PostgreSQL database
        try:
            db_location = LocationModel(
                latitude=location.latitude,
                longitude=location.longitude,
                location_name=location.location_name,
                full_address=location.full_address,
                timestamp=location.timestamp,
                device_id=location.device_id,
                device_manufacturer_model=location.device_manufacturer_model,
                device_os=location.device_os,
                app_version=location.app_version,
                client_ip=client_ip
            )
            db.add(db_location)
            db.commit()
            db.refresh(db_location)
            location_id = str(db_location.id)
            db_saved = True
            print(f"✓ Saved to PostgreSQL (ID: {location_id})")
        except Exception as db_error:
            print(f"⚠ PostgreSQL save failed: {str(db_error)}")
            db.rollback()
        
        # Save to JSON file (backup/fallback storage)
        try:
            save_location_to_file(location_record)
            json_saved = True
            print(f"✓ Saved to JSON file")
        except Exception as json_error:
            print(f"⚠ JSON file save failed: {str(json_error)}")
        
        # Log the received location (for debugging)
        print(f"Received location from {client_ip}:")
        print(f"  Location: {location.location_name}")
        print(f"  Coordinates: ({location.latitude}, {location.longitude})")
        print(f"  Device: {location.device_manufacturer_model}")
        print(f"  Timestamp: {location.timestamp}")
        print(f"  Saved to: DB={db_saved}, JSON={json_saved}")
        
        # Determine response based on what succeeded
        if db_saved or json_saved:
            # Use DB ID if available, otherwise use timestamp
            if not location_id:
                location_id = str(location.timestamp)
            
            message = "Location data received and saved successfully"
            if db_saved and json_saved:
                message += " (PostgreSQL + JSON)"
            elif db_saved:
                message += " (PostgreSQL only)"
            else:
                message += " (JSON only)"
            
            return LocationResponse(
                success=True,
                message=message,
                location_id=location_id
            )
        else:
            raise Exception("Failed to save to both PostgreSQL and JSON")
        
    except Exception as e:
        # Handle any errors
        print(f"Error saving location: {str(e)}")
        return LocationResponse(
            success=False,
            message=f"Failed to save location: {str(e)}",
            location_id=None
        )


@app.get("/locations")
async def get_locations():
    """
    GET /locations - Retrieve all saved locations
    
    This is a bonus endpoint for viewing saved locations.
    Returns all locations from the JSON file.
    
    Returns:
        List of all saved location records
    """
    filename = "locations.json"
    
    if os.path.exists(filename):
        with open(filename, 'r') as f:
            try:
                locations = json.load(f)
                return {
                    "success": True,
                    "count": len(locations),
                    "locations": locations
                }
            except json.JSONDecodeError:
                return {
                    "success": False,
                    "count": 0,
                    "locations": []
                }
    else:
        return {
            "success": True,
            "count": 0,
            "locations": []
        }


# Sample data for testing
SAMPLE_LOCATION_DATA = {
    "latitude": 37.7749,
    "longitude": -122.4194,
    "location_name": "San Francisco City Hall",
    "full_address": "1 Dr Carlton B Goodlett Pl, San Francisco, CA 94102, USA",
    "timestamp": 1700000000000,
    "device_id": "sample123device456",
    "device_manufacturer_model": "Google Pixel 6",
    "device_os": "Android 14",
    "app_version": "1.0"
}


if __name__ == "__main__":
    """
    Run the server directly with: python main.py
    
    For development with auto-reload, use:
    uvicorn main:app --host 0.0.0.0 --port 8000 --reload
    """
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

