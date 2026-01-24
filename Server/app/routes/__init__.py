from .medicine_routes import medicine_bp
from .inventory_routes import inventory_bp
from .command_routes import command_bp

def register_routes(app):
    """Register all blueprints with the Flask app"""
    app.register_blueprint(medicine_bp)
    app.register_blueprint(inventory_bp)
    app.register_blueprint(command_bp)

__all__ = ['register_routes', 'medicine_bp', 'inventory_bp', 'command_bp']
