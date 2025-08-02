-- Initialize the database
CREATE DATABASE IF NOT EXISTS tododb;
\c tododb;

-- Create extensions if needed
CREATE EXTENSION IF NOT EXISTS "uuid-ossp"; 