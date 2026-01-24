from flask import request, jsonify
from app.services import MedicineService

class MedicineController:
    """Controller for Medicine-related endpoints"""
    
    @staticmethod
    def create():
        """Create a new medicine"""
        data = request.get_json()
        
        if not data or 'name' not in data:
            return jsonify({'error': 'Medicine name is required'}), 400
        
        medicine, error = MedicineService.create_medicine(data['name'])
        
        if error:
            return jsonify({'error': error}), 400
        
        return jsonify({
            'message': 'Medicine created successfully',
            'data': medicine.to_dict()
        }), 201
    
    @staticmethod
    def get_all():
        """Get all medicines"""
        medicines = MedicineService.get_all_medicines()
        return jsonify({
            'data': [medicine.to_dict() for medicine in medicines]
        }), 200
    
    @staticmethod
    def get_by_id(medicine_id):
        """Get medicine by ID"""
        medicine = MedicineService.get_medicine_by_id(medicine_id)
        
        if not medicine:
            return jsonify({'error': 'Medicine not found'}), 404
        
        return jsonify({
            'data': medicine.to_dict()
        }), 200
    
    @staticmethod
    def get_by_name():
        """Get medicine by name"""
        name = request.args.get('name')
        
        if not name:
            return jsonify({'error': 'Medicine name is required'}), 400
        
        medicine = MedicineService.get_medicine_by_name(name)
        
        if not medicine:
            return jsonify({'error': 'Medicine not found'}), 404
        
        return jsonify({
            'data': medicine.to_dict()
        }), 200
    
    @staticmethod
    def update(medicine_id):
        """Update medicine"""
        data = request.get_json()
        
        if not data or 'name' not in data:
            return jsonify({'error': 'Medicine name is required'}), 400
        
        medicine, error = MedicineService.update_medicine(medicine_id, data['name'])
        
        if error:
            return jsonify({'error': error}), 400
        
        return jsonify({
            'message': 'Medicine updated successfully',
            'data': medicine.to_dict()
        }), 200
    
    @staticmethod
    def delete(medicine_id):
        """Delete medicine"""
        success, error = MedicineService.delete_medicine(medicine_id)
        
        if not success:
            return jsonify({'error': error}), 404
        
        return jsonify({
            'message': 'Medicine deleted successfully'
        }), 200
