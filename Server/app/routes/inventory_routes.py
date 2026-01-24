from flask import Blueprint
from app.controllers import InventoryController

inventory_bp = Blueprint('inventory', __name__, url_prefix='/api/inventory')

# Add stock to inventory
inventory_bp.route('/', methods=['POST'])(InventoryController.add_stock)

# Get all inventory items
inventory_bp.route('/', methods=['GET'])(InventoryController.get_all)

# Get inventory item by ID
inventory_bp.route('/<int:inventory_id>', methods=['GET'])(InventoryController.get_by_id)

# Get inventory by medicine ID
inventory_bp.route('/medicine/<int:medicine_id>', methods=['GET'])(InventoryController.get_by_medicine)

# Reduce stock
inventory_bp.route('/<int:inventory_id>/reduce', methods=['PUT'])(InventoryController.reduce_stock)

# Get items expiring soon
inventory_bp.route('/expiring-soon', methods=['GET'])(InventoryController.get_expiring_soon)

# Get expired items
inventory_bp.route('/expired', methods=['GET'])(InventoryController.get_expired)

# Get low stock items
inventory_bp.route('/low-stock', methods=['GET'])(InventoryController.get_low_stock)

# Delete inventory item
inventory_bp.route('/<int:inventory_id>', methods=['DELETE'])(InventoryController.delete)
