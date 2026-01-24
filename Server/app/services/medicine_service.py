from app.models import Medicine
from app.config import db
from sqlalchemy.exc import IntegrityError

class MedicineService:
    """Service layer for Medicine business logic"""
    
    @staticmethod
    def create_medicine(name):
        """Create a new medicine"""
        try:
            medicine = Medicine(name=name.strip())
            db.session.add(medicine)
            db.session.commit()
            return medicine, None
        except IntegrityError:
            db.session.rollback()
            return None, f"Medicine '{name}' already exists"
        except Exception as e:
            db.session.rollback()
            return None, str(e)
    
    @staticmethod
    def get_medicine_by_id(medicine_id):
        """Get medicine by ID"""
        return Medicine.query.get(medicine_id)
    
    @staticmethod
    def get_medicine_by_name(name):
        """Get medicine by name (case-insensitive)"""
        return Medicine.query.filter(Medicine.name.ilike(name.strip())).first()
    
    @staticmethod
    def get_all_medicines():
        """Get all medicines"""
        return Medicine.query.order_by(Medicine.name).all()
    
    @staticmethod
    def update_medicine(medicine_id, name):
        """Update medicine name"""
        try:
            medicine = Medicine.query.get(medicine_id)
            if not medicine:
                return None, "Medicine not found"
            
            medicine.name = name.strip()
            db.session.commit()
            return medicine, None
        except IntegrityError:
            db.session.rollback()
            return None, f"Medicine '{name}' already exists"
        except Exception as e:
            db.session.rollback()
            return None, str(e)
    
    @staticmethod
    def delete_medicine(medicine_id):
        """Delete a medicine (will cascade delete inventory items)"""
        try:
            medicine = Medicine.query.get(medicine_id)
            if not medicine:
                return False, "Medicine not found"
            
            db.session.delete(medicine)
            db.session.commit()
            return True, None
        except Exception as e:
            db.session.rollback()
            return False, str(e)
