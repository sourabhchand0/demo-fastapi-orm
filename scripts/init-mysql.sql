-- MySQL initialization script for WI ORM MS
-- This script runs when the MySQL container starts for the first time

-- Create database if it doesn't exist (handled by environment variables)
-- Additional initialization can be added here if needed

-- Set default timezone
SET GLOBAL time_zone = '+00:00';

-- Create additional test databases if needed
-- CREATE DATABASE IF NOT EXISTS wi_orm_test;

-- Note: The main database and user are created via environment variables in docker-compose.yml
