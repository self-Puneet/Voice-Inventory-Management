-- Medical Inventory Management System
-- Database Schema Creation Script

-- Create database if not exists
CREATE DATABASE IF NOT EXISTS medical_inventory;

-- Use the database
USE medical_inventory;

-- Drop tables if they exist (for clean re-creation)
DROP TABLE IF EXISTS inventory;
DROP TABLE IF EXISTS medicines;

-- Create medicines table
CREATE TABLE medicines (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_medicine_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create inventory table
CREATE TABLE inventory (
    id INT AUTO_INCREMENT PRIMARY KEY,
    medicine_id INT NOT NULL,
    unit ENUM('tablet', 'strip', 'capsule', 'unit') NOT NULL,
    quantity INT NOT NULL DEFAULT 0,
    expiry_date DATE NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign key constraint
    CONSTRAINT fk_medicine_id 
        FOREIGN KEY (medicine_id) 
        REFERENCES medicines(id) 
        ON DELETE CASCADE 
        ON UPDATE CASCADE,
    
    -- Check constraint for quantity
    CONSTRAINT check_quantity_positive 
        CHECK (quantity >= 0),
    
    -- Indexes for performance
    INDEX idx_medicine_id (medicine_id),
    INDEX idx_expiry_date (expiry_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Display success message
SELECT 'Database schema created successfully!' AS status;
