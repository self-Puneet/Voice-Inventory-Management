from datetime import date, datetime
from app.models import Inventory, Medicine, UnitType
from app.config import db
from sqlalchemy import and_

class InventoryService:
    """Service layer for Inventory business logic"""
    
    @staticmethod
    def add_stock(medicine_id, unit, quantity, expiry_date):
        """Add stock to inventory"""
        try:
            # Validate medicine exists
            medicine = Medicine.query.get(medicine_id)
            if not medicine:
                return None, "Medicine not found"
            
            # Validate unit type
            if isinstance(unit, str):
                try:
                    unit = UnitType(unit.lower())
                except ValueError:
                    return None, f"Invalid unit type. Must be one of: {[u.value for u in UnitType]}"
            
            # Parse expiry date if string
            if isinstance(expiry_date, str):
                try:
                    expiry_date = datetime.strptime(expiry_date, '%Y-%m-%d').date()
                except ValueError:
                    return None, "Invalid date format. Use YYYY-MM-DD"
            
            # Check if inventory item already exists with same medicine, unit, and expiry
            existing = Inventory.query.filter(
                and_(
                    Inventory.medicine_id == medicine_id,
                    Inventory.unit == unit,
                    Inventory.expiry_date == expiry_date
                )
            ).first()
            
            if existing:
                # Update existing inventory
                existing.quantity += quantity
                db.session.commit()
                return existing, None
            else:
                # Create new inventory item
                inventory = Inventory(
                    medicine_id=medicine_id,
                    unit=unit,
                    quantity=quantity,
                    expiry_date=expiry_date
                )
                db.session.add(inventory)
                db.session.commit()
                return inventory, None
            
        except Exception as e:
            db.session.rollback()
            return None, str(e)
    
    @staticmethod
    def reduce_stock(inventory_id, quantity):
        """Reduce stock quantity"""
        try:
            inventory = Inventory.query.get(inventory_id)
            if not inventory:
                return None, "Inventory item not found"
            
            if inventory.quantity < quantity:
                return None, f"Insufficient stock. Available: {inventory.quantity}"
            
            inventory.quantity -= quantity
            db.session.commit()
            return inventory, None
            
        except Exception as e:
            db.session.rollback()
            return None, str(e)
    
    @staticmethod
    def get_inventory_by_medicine(medicine_id):
        """Get all inventory items for a medicine"""
        return Inventory.query.filter_by(medicine_id=medicine_id).order_by(Inventory.expiry_date).all()
    
    @staticmethod
    def get_inventory_by_id(inventory_id):
        """Get inventory item by ID"""
        return Inventory.query.get(inventory_id)
    
    @staticmethod
    def get_all_inventory():
        """Get all inventory items"""
        return Inventory.query.order_by(Inventory.expiry_date).all()
    
    @staticmethod
    def get_expiring_soon(days=30):
        """Get inventory items expiring within specified days"""
        from datetime import timedelta
        threshold_date = date.today() + timedelta(days=days)
        return Inventory.query.filter(
            and_(
                Inventory.expiry_date <= threshold_date,
                Inventory.expiry_date >= date.today(),
                Inventory.quantity > 0
            )
        ).order_by(Inventory.expiry_date).all()
    
    @staticmethod
    def get_expired_items():
        """Get all expired inventory items"""
        return Inventory.query.filter(
            and_(
                Inventory.expiry_date < date.today(),
                Inventory.quantity > 0
            )
        ).order_by(Inventory.expiry_date).all()
    
    @staticmethod
    def get_low_stock(threshold=10):
        """Get inventory items with low stock"""
        return Inventory.query.filter(
            and_(
                Inventory.quantity <= threshold,
                Inventory.quantity > 0
            )
        ).order_by(Inventory.quantity).all()
    
    @staticmethod
    def delete_inventory(inventory_id):
        """Delete an inventory item"""
        try:
            inventory = Inventory.query.get(inventory_id)
            if not inventory:
                return False, "Inventory item not found"
            
            db.session.delete(inventory)
            db.session.commit()
            return True, None
        except Exception as e:
            db.session.rollback()
            return False, str(e)
