from datetime import datetime, date
from sqlalchemy import String, Integer, Date, ForeignKey, Enum as SQLEnum, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.config import db
import enum

class UnitType(enum.Enum):
    tablet = 'tablet'
    strip = 'strip'
    capsule = 'capsule'
    unit = 'unit'

class Inventory(db.Model):
    __tablename__ = 'inventory'
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    medicine_id: Mapped[int] = mapped_column(ForeignKey('medicines.id', ondelete='CASCADE'), nullable=False)
    batch_id: Mapped[str] = mapped_column(String(50), nullable=True)
    purchase_date: Mapped[date] = mapped_column(Date, nullable=True)
    unit: Mapped[UnitType] = mapped_column(SQLEnum(UnitType), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    expiry_date: Mapped[date] = mapped_column(Date, nullable=False)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow, nullable=False)
    
    # Relationship with Medicine
    medicine: Mapped["Medicine"] = relationship("Medicine", back_populates="inventory_items")
    
    # Add check constraint for quantity
    __table_args__ = (
        CheckConstraint('quantity >= 0', name='check_quantity_positive'),
    )
    
    def to_dict(self, include_medicine=False):
        """Convert model to dictionary"""
        data = {
            'id': self.id,
            'medicine_id': self.medicine_id,
            'batch_id': self.batch_id,
            'purchase_date': self.purchase_date.isoformat() if self.purchase_date else None,
            'unit': self.unit.value if isinstance(self.unit, UnitType) else self.unit,
            'quantity': self.quantity,
            'expiry_date': self.expiry_date.isoformat() if self.expiry_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
        
        if include_medicine and self.medicine:
            data['medicine'] = self.medicine.to_dict()
        
        return data
    
    def __repr__(self):
        return f'<Inventory medicine_id={self.medicine_id} batch={self.batch_id} quantity={self.quantity} unit={self.unit.value}>'
