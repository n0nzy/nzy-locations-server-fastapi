-- ============================================================================
-- Database Setup Script for NzyVisitedPlaces FastAPI Backend
-- ============================================================================
--
-- This script creates the PostgreSQL database and table for storing
-- location data from the Android app.
--
-- Usage:
--   1. Make sure PostgreSQL is installed and running
--   2. Run this script as postgres superuser:
--      psql -U postgres -f setup_database.sql
--
--   Or connect to psql and run each command:
--      psql -U postgres
--      \i setup_database.sql
--
-- ============================================================================

-- Create the database
-- Note: You must be connected as a superuser (postgres) to create databases
CREATE DATABASE my_database
    WITH 
    OWNER = postgres
    ENCODING = 'UTF8'
    LC_COLLATE = 'en_US.UTF-8'
    LC_CTYPE = 'en_US.UTF-8'
    TABLESPACE = pg_default
    CONNECTION LIMIT = -1;

COMMENT ON DATABASE my_database IS 'Database for NzyVisitedPlaces Android app location data';

-- Connect to the new database
\c my_database

-- ============================================================================
-- Create the locations table
-- ============================================================================

CREATE TABLE IF NOT EXISTS locations (
    -- Primary key - auto-incrementing integer
    id SERIAL PRIMARY KEY,
    
    -- GPS coordinates
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    
    -- Location information
    location_name VARCHAR(500) NOT NULL,
    full_address VARCHAR(1000) NOT NULL,
    
    -- Timestamp from client device (Unix timestamp in milliseconds)
    timestamp BIGINT NOT NULL,
    
    -- Device information
    device_id VARCHAR(255),  -- Optional field
    device_manufacturer_model VARCHAR(255) NOT NULL,
    device_os VARCHAR(100) NOT NULL,
    app_version VARCHAR(50) NOT NULL,
    
    -- Server-side captured information
    client_ip VARCHAR(45) NOT NULL,  -- IPv6 max length is 45 characters
    received_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- Add comments to table and columns for documentation
COMMENT ON TABLE locations IS 'Stores location data submitted by NzyVisitedPlaces Android app';
COMMENT ON COLUMN locations.id IS 'Auto-incrementing primary key';
COMMENT ON COLUMN locations.latitude IS 'GPS latitude coordinate';
COMMENT ON COLUMN locations.longitude IS 'GPS longitude coordinate';
COMMENT ON COLUMN locations.location_name IS 'Short name/description of the location';
COMMENT ON COLUMN locations.full_address IS 'Complete geocoded address';
COMMENT ON COLUMN locations.timestamp IS 'Unix timestamp in milliseconds when location was captured on device';
COMMENT ON COLUMN locations.device_id IS 'Android device ID (optional)';
COMMENT ON COLUMN locations.device_manufacturer_model IS 'Device manufacturer and model name';
COMMENT ON COLUMN locations.device_os IS 'Operating system and version (e.g., Android 14)';
COMMENT ON COLUMN locations.app_version IS 'Version of the Android app';
COMMENT ON COLUMN locations.client_ip IS 'IP address of the client captured server-side';
COMMENT ON COLUMN locations.received_at IS 'Server timestamp when data was received';

-- ============================================================================
-- Create indexes for better query performance
-- ============================================================================

-- Index on timestamp for time-based queries
CREATE INDEX IF NOT EXISTS idx_locations_timestamp ON locations(timestamp);

-- Index on coordinates for location-based queries
CREATE INDEX IF NOT EXISTS idx_locations_coordinates ON locations(latitude, longitude);

-- Index on received_at for server-time based queries
CREATE INDEX IF NOT EXISTS idx_locations_received_at ON locations(received_at);

-- Index on device_id for device-specific queries
CREATE INDEX IF NOT EXISTS idx_locations_device_id ON locations(device_id);

-- ============================================================================
-- Grant privileges (optional - adjust based on your security needs)
-- ============================================================================

-- Grant all privileges to postgres user
GRANT ALL PRIVILEGES ON DATABASE my_database TO postgres;
GRANT ALL PRIVILEGES ON TABLE locations TO postgres;
GRANT USAGE, SELECT ON SEQUENCE locations_id_seq TO postgres;

-- ============================================================================
-- Verification Queries
-- ============================================================================

-- Show table structure
\d locations

-- Display table information
SELECT 
    table_name,
    table_type,
    table_schema
FROM information_schema.tables
WHERE table_name = 'locations';

-- Display column information
SELECT 
    column_name,
    data_type,
    character_maximum_length,
    is_nullable
FROM information_schema.columns
WHERE table_name = 'locations'
ORDER BY ordinal_position;

-- Display indexes
SELECT
    indexname,
    indexdef
FROM pg_indexes
WHERE tablename = 'locations';

-- ============================================================================
-- Sample Test Insert (optional - uncomment to test)
-- ============================================================================

/*
INSERT INTO locations (
    latitude,
    longitude,
    location_name,
    full_address,
    timestamp,
    device_id,
    device_manufacturer_model,
    device_os,
    app_version,
    client_ip
) VALUES (
    37.7749,
    -122.4194,
    'San Francisco City Hall',
    '1 Dr Carlton B Goodlett Pl, San Francisco, CA 94102, USA',
    1700000000000,
    'test_device_123',
    'Google Pixel 6',
    'Android 14',
    '1.0',
    '127.0.0.1'
);

-- Verify the insert
SELECT * FROM locations;
*/

-- ============================================================================
-- Success message
-- ============================================================================

\echo ''
\echo '============================================================================'
\echo 'Database setup completed successfully!'
\echo '============================================================================'
\echo ''
\echo 'Database: my_database'
\echo 'Table: locations'
\echo 'Indexes: Created on timestamp, coordinates, received_at, and device_id'
\echo ''
\echo 'You can now start the FastAPI server:'
\echo '  uvicorn main:app --host 0.0.0.0 --port 8000 --reload'
\echo ''
\echo '============================================================================'

