"""
Populate Database Script
Inserts medicines from data.py into the database and creates sample inventory entries
"""

import sys
import os
from datetime import date, timedelta
import random

# Add Server directory to path
server_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Server')
sys.path.insert(0, server_path)

# Change to Server directory for proper imports
os.chdir(server_path)

from app import create_app
from app.config import db
from app.models import Medicine, Inventory, UnitType

# Import medicines list from current directory
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import medicines

def generate_batch_id():
    """Generate a random batch ID"""
    return f"BTH{random.randint(1000, 9999)}{chr(random.randint(65, 90))}"

def insert_medicines():
    """Insert all medicines into the database"""
    print("=" * 60)
    print("Inserting Medicines")
    print("=" * 60)
    
    inserted = 0
    skipped = 0
    
    for medicine_name in medicines:
        # Check if medicine already exists
        existing = Medicine.query.filter_by(name=medicine_name).first()
        
        if existing:
            print(f"⊘ Skipped (exists): {medicine_name}")
            skipped += 1
        else:
            medicine = Medicine(name=medicine_name)
            db.session.add(medicine)
            print(f"✓ Added: {medicine_name}")
            inserted += 1
    
    db.session.commit()
    print(f"\n✓ Inserted: {inserted} medicines")
    print(f"⊘ Skipped: {skipped} medicines (already exist)")
    print()

def insert_sample_inventory():
    """Insert sample inventory data for some medicines"""
    print("=" * 60)
    print("Inserting Sample Inventory")
    print("=" * 60)
    
    # Get all medicines
    all_medicines = Medicine.query.all()
    
    # Select random 30 medicines for inventory
    sample_medicines = random.sample(all_medicines, min(30, len(all_medicines)))
    
    units = [UnitType.tablet, UnitType.strip, UnitType.capsule, UnitType.unit]
    inserted = 0
    
    for medicine in sample_medicines:
        # Create 1-3 inventory entries per medicine (different batches)
        num_batches = random.randint(1, 3)
        
        for _ in range(num_batches):
            batch_id = generate_batch_id()
            
            # Random purchase date (within last 6 months)
            days_ago = random.randint(1, 180)
            purchase_date = date.today() - timedelta(days=days_ago)
            
            # Random expiry date (1-3 years from purchase)
            expiry_days = random.randint(365, 1095)
            expiry_date = purchase_date + timedelta(days=expiry_days)
            
            # Random unit type and quantity
            unit = random.choice(units)
            quantity = random.randint(10, 500)
            
            inventory = Inventory(
                medicine_id=medicine.id,
                batch_id=batch_id,
                purchase_date=purchase_date,
                unit=unit,
                quantity=quantity,
                expiry_date=expiry_date
            )
            
            db.session.add(inventory)
            print(f"✓ Added inventory: {medicine.name} - Batch: {batch_id} - {quantity} {unit.value}s - Expires: {expiry_date}")
            inserted += 1
    
    db.session.commit()
    print(f"\n✓ Inserted: {inserted} inventory entries")
    print()

def show_statistics():
    """Show database statistics"""
    print("=" * 60)
    print("Database Statistics")
    print("=" * 60)
    
    total_medicines = Medicine.query.count()
    total_inventory = Inventory.query.count()
    
    print(f"Total Medicines: {total_medicines}")
    print(f"Total Inventory Entries: {total_inventory}")
    
    # Show some examples
    print("\nSample Medicines with Inventory:")
    medicines_with_inventory = Medicine.query.join(Inventory).limit(5).all()
    
    for medicine in medicines_with_inventory:
        print(f"\n  {medicine.name}:")
        for inv in medicine.inventory_items[:3]:  # Show max 3 entries
            print(f"    - Batch: {inv.batch_id} | {inv.quantity} {inv.unit.value}s | Expires: {inv.expiry_date}")
    
    print()

def main():
    """Main function"""
    app = create_app()
    
    with app.app_context():
        print("\n" + "=" * 60)
        print("Database Population Script")
        print("=" * 60)
        print()
        
        # Insert medicines
        insert_medicines()
        
        # Insert sample inventory
        insert_sample_inventory()
        
        # Show statistics
        show_statistics()
        
        print("=" * 60)
        print("✓ Database population completed!")
        print("=" * 60)
        print()

if __name__ == "__main__":
    main()
