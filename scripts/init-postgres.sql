-- PostgreSQL initialization script for WI ORM MS
-- This script runs when the PostgreSQL container starts for the first time

-- Create database if it doesn't exist (handled by environment variables)
-- Additional initialization can be added here if needed

-- Create extensions that might be useful for the demo
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Create a test user for development
-- Note: The main user is created via environment variables in docker-compose.yml
