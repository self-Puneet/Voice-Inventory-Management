from flask import Blueprint
from app.controllers import CommandController

command_bp = Blueprint('command', __name__, url_prefix='/api')

# Process natural language command
command_bp.route('/command', methods=['POST'])(CommandController.process_command)

# Get model information
command_bp.route('/command/model-info', methods=['GET'])(CommandController.get_model_info)
