from flask import Flask
from flask_cors import CORS
from app.config import config, init_db
from app.routes import register_routes
from app.services import NLUService

def create_app(config_name='development'):
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Enable CORS
    CORS(app)
    
    # Initialize database
    init_db(app)
    
    # Configure NLU service
    with app.app_context():
        NLUService.configure()
    
    # Register blueprints/routes
    register_routes(app)
    
    # Health check route
    @app.route('/')
    def index():
        return {
            'message': 'Medical Inventory Management System API',
            'version': '1.0.0',
            'status': 'running'
        }
    
    @app.route('/health')
    def health():
        return {'status': 'healthy'}, 200
    
    return app

__all__ = ['create_app']
