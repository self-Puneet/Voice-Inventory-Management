from flask import Blueprint
from app.controllers import MedicineController

medicine_bp = Blueprint('medicine', __name__, url_prefix='/api/medicines')

# Create a new medicine
medicine_bp.route('/', methods=['POST'])(MedicineController.create)

# Get all medicines
medicine_bp.route('/', methods=['GET'])(MedicineController.get_all)

# Get medicine by ID
medicine_bp.route('/<int:medicine_id>', methods=['GET'])(MedicineController.get_by_id)

# Search medicine by name (query parameter)
medicine_bp.route('/search', methods=['GET'])(MedicineController.get_by_name)

# Update medicine
medicine_bp.route('/<int:medicine_id>', methods=['PUT'])(MedicineController.update)

# Delete medicine
medicine_bp.route('/<int:medicine_id>', methods=['DELETE'])(MedicineController.delete)
