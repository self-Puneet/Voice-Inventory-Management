-- Add batch_id and purchase_date to inventory table

USE medical_inventory;

ALTER TABLE inventory 
ADD COLUMN batch_id VARCHAR(50) NULL AFTER medicine_id,
ADD COLUMN purchase_date DATE NULL AFTER batch_id;

-- Add index on batch_id for better query performance
CREATE INDEX idx_batch_id ON inventory(batch_id);
