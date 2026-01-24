from flask import request, jsonify
from app.services import InventoryService

class InventoryController:
    """Controller for Inventory-related endpoints"""
    
    @staticmethod
    def add_stock():
        """Add stock to inventory"""
        data = request.get_json()
        
        required_fields = ['medicine_id', 'unit', 'quantity', 'expiry_date']
        if not data or not all(field in data for field in required_fields):
            return jsonify({
                'error': f'Required fields: {", ".join(required_fields)}'
            }), 400
        
        try:
            quantity = int(data['quantity'])
            if quantity <= 0:
                return jsonify({'error': 'Quantity must be greater than 0'}), 400
        except ValueError:
            return jsonify({'error': 'Quantity must be a valid number'}), 400
        
        inventory, error = InventoryService.add_stock(
            medicine_id=data['medicine_id'],
            unit=data['unit'],
            quantity=quantity,
            expiry_date=data['expiry_date']
        )
        
        if error:
            return jsonify({'error': error}), 400
        
        return jsonify({
            'message': 'Stock added successfully',
            'data': inventory.to_dict(include_medicine=True)
        }), 201
    
    @staticmethod
    def reduce_stock(inventory_id):
        """Reduce stock quantity"""
        data = request.get_json()
        
        if not data or 'quantity' not in data:
            return jsonify({'error': 'Quantity is required'}), 400
        
        try:
            quantity = int(data['quantity'])
            if quantity <= 0:
                return jsonify({'error': 'Quantity must be greater than 0'}), 400
        except ValueError:
            return jsonify({'error': 'Quantity must be a valid number'}), 400
        
        inventory, error = InventoryService.reduce_stock(inventory_id, quantity)
        
        if error:
            return jsonify({'error': error}), 400
        
        return jsonify({
            'message': 'Stock reduced successfully',
            'data': inventory.to_dict(include_medicine=True)
        }), 200
    
    @staticmethod
    def get_all():
        """Get all inventory items"""
        inventory_items = InventoryService.get_all_inventory()
        return jsonify({
            'data': [item.to_dict(include_medicine=True) for item in inventory_items]
        }), 200
    
    @staticmethod
    def get_by_medicine(medicine_id):
        """Get inventory by medicine ID"""
        inventory_items = InventoryService.get_inventory_by_medicine(medicine_id)
        return jsonify({
            'data': [item.to_dict() for item in inventory_items]
        }), 200
    
    @staticmethod
    def get_by_id(inventory_id):
        """Get inventory item by ID"""
        inventory = InventoryService.get_inventory_by_id(inventory_id)
        
        if not inventory:
            return jsonify({'error': 'Inventory item not found'}), 404
        
        return jsonify({
            'data': inventory.to_dict(include_medicine=True)
        }), 200
    
    @staticmethod
    def get_expiring_soon():
        """Get inventory items expiring soon"""
        days = request.args.get('days', default=30, type=int)
        
        if days <= 0:
            return jsonify({'error': 'Days must be greater than 0'}), 400
        
        inventory_items = InventoryService.get_expiring_soon(days)
        return jsonify({
            'data': [item.to_dict(include_medicine=True) for item in inventory_items],
            'count': len(inventory_items)
        }), 200
    
    @staticmethod
    def get_expired():
        """Get expired inventory items"""
        inventory_items = InventoryService.get_expired_items()
        return jsonify({
            'data': [item.to_dict(include_medicine=True) for item in inventory_items],
            'count': len(inventory_items)
        }), 200
    
    @staticmethod
    def get_low_stock():
        """Get low stock items"""
        threshold = request.args.get('threshold', default=10, type=int)
        
        if threshold <= 0:
            return jsonify({'error': 'Threshold must be greater than 0'}), 400
        
        inventory_items = InventoryService.get_low_stock(threshold)
        return jsonify({
            'data': [item.to_dict(include_medicine=True) for item in inventory_items],
            'count': len(inventory_items)
        }), 200
    
    @staticmethod
    def delete(inventory_id):
        """Delete an inventory item"""
        success, error = InventoryService.delete_inventory(inventory_id)
        
        if not success:
            return jsonify({'error': error}), 404
        
        return jsonify({
            'message': 'Inventory item deleted successfully'
        }), 200
