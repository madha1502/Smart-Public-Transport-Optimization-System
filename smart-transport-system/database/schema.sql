-- MySQL 8 reference schema. Full runtime schema is defined by SQLAlchemy models.
CREATE DATABASE IF NOT EXISTS smart_transport;
USE smart_transport;
CREATE TABLE IF NOT EXISTS routes (
 route_id BIGINT AUTO_INCREMENT PRIMARY KEY,
 route_number VARCHAR(20) NOT NULL UNIQUE,
 route_name VARCHAR(150) NOT NULL,
 start_location VARCHAR(120) NOT NULL,
 end_location VARCHAR(120) NOT NULL,
 total_distance DECIMAL(8,2) NOT NULL CHECK(total_distance>0),
 estimated_duration INT NOT NULL CHECK(estimated_duration>0),
 status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE'
);
CREATE TABLE IF NOT EXISTS buses (
 bus_id BIGINT AUTO_INCREMENT PRIMARY KEY,
 registration_number VARCHAR(30) NOT NULL UNIQUE,
 depot_id BIGINT NULL,
 capacity INT NOT NULL CHECK(capacity>0),
 bus_type VARCHAR(40) NOT NULL DEFAULT 'ORDINARY',
 status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE'
);
-- Remaining related tables are created by backend SQLAlchemy models on first startup.
