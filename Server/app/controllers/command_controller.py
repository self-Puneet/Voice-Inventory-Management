from flask import request, jsonify
from app.services import NLUService, MedicineResolver, InventoryService
from datetime import date
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CommandController:
    """Controller for processing natural language commands"""

    @staticmethod
    def _sanitize_intent(intent):
        """Return a consistent intent payload."""
        return {
            'name': intent.get('name', ''),
            'confidence': float(intent.get('confidence', 0.0) or 0.0)
        }

    @staticmethod
    def _sanitize_entities(entities):
        """Return lightweight entity payload for frontend display."""
        sanitized = []
        for entity in entities:
            sanitized.append({
                'entity': entity.get('entity', ''),
                'value': entity.get('value', ''),
                'confidence': float(entity.get('confidence', 0.0) or 0.0)
            })
        return sanitized

    @staticmethod
    def _with_nlu(payload, intent, entities):
        """Attach normalized intent and entities to any response payload."""
        response_payload = {
            'intent': CommandController._sanitize_intent(intent),
            'entities': CommandController._sanitize_entities(entities)
        }
        response_payload.update(payload)
        return response_payload
    
    @staticmethod
    def process_command():
        """Process a natural language command"""
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({'error': 'Text is required'}), 400
        
        text = data['text'].strip()
        
        if not text:
            return jsonify({'error': 'Text cannot be empty'}), 400
        
        try:
            # Parse the text using NLU service
            result, error = NLUService.parse_text(text)
            
            if error:
                logger.error(f"NLU service error: {error}")
                return jsonify({'error': error}), 500
            
            intent = result.get("intent", {})
            intent_name = intent.get("name", "")
            entities = result.get("entities", [])
            
            # Extract medicine entity
            medicine_entity = next((e for e in entities if e["entity"] == "medicine"), None)
            
            if not medicine_entity:
                logger.warning("No medicine entity found in command")
                return jsonify(CommandController._with_nlu({
                    'error': 'No medicine mentioned in the command',
                    'message': 'Medicine is not available in the database because no medicine entity was detected in your command.',
                    'voice': True,
                    'medicine_available': False
                }, intent, entities)), 400
            
            # Resolve medicine using fuzzy matching
            medicine, confidence = MedicineResolver.resolve_with_confidence(medicine_entity["value"])
            
            if medicine:
                logger.info(f"✓ Matched medicine: {medicine.name} (ID: {medicine.id}) with confidence: {confidence:.3f}")
            
            if not medicine:
                logger.warning(f"Medicine not found: '{medicine_entity['value']}', confidence: {confidence}")
                return jsonify(CommandController._with_nlu({
                    'message': f"Sorry, I couldn't find any medicine matching '{medicine_entity['value']}' in the database. Please check the name and try again.",
                    'voice': True,
                    'medicine_available': False,
                    'requested_medicine': medicine_entity['value'],
                    'resolver_confidence': confidence
                }, intent, entities)), 404
            
            # Handle different intents
            if intent_name == "update_inventory":
                return CommandController._handle_update_inventory(intent, text, entities, medicine_entity["value"], medicine)
            
            elif intent_name == "get_stock":
                return CommandController._handle_get_stock(intent, entities, medicine_entity["value"], medicine)
            
            elif intent_name == "know_expiration":
                return CommandController._handle_know_expiration(intent, entities, medicine_entity["value"], medicine)
            
            else:
                logger.warning(f"Unknown intent: {intent_name}")
                return jsonify(CommandController._with_nlu({
                    'message': f"I understood you want to {intent_name}, but I don't know how to handle that yet.",
                    'voice': True,
                    'medicine_available': True,
                    'requested_medicine': medicine_entity['value'],
                    'resolved_medicine': medicine.name
                }, intent, entities)), 200
            
        except KeyError as e:
            return jsonify({'error': str(e)}), 500
    
    @staticmethod
    def _handle_update_inventory(intent, text, entities, requested_medicine, medicine):
        """Handle update_inventory intent"""
        # Extract count and unit
        count_entity = next((e for e in entities if e["entity"] == "count"), None)
        unit_entity = next((e for e in entities if e["entity"] == "unit"), None)
        
        if not count_entity:
            return jsonify(CommandController._with_nlu({
                'message': 'Please specify the quantity.',
                'voice': True,
                'medicine_available': True,
                'requested_medicine': requested_medicine,
                'resolved_medicine': medicine.name
            }, intent, entities)), 400
        
        if not unit_entity:
            return jsonify(CommandController._with_nlu({
                'message': 'Please specify the unit (tablet, strip, capsule, or unit).',
                'voice': True,
                'medicine_available': True,
                'requested_medicine': requested_medicine,
                'resolved_medicine': medicine.name
            }, intent, entities)), 400
        
        try:
            count = int(count_entity["value"])
        except ValueError:
            count = count_entity["value"]
        
        unit = unit_entity["value"]
        
        # Generate confirmation message
        message = f"Are you talking about {medicine.name}, giving {count} {unit}{'s' if count != 1 else ''}?"
        
        return jsonify(CommandController._with_nlu({
            'message': message,
            'voice': True,
            'medicine_available': True,
            'requested_medicine': requested_medicine,
            'resolved_medicine': medicine.name,
            'count': count,
            'unit': unit,
            'requires_confirmation': True
        }, intent, entities)), 200
    
    @staticmethod
    def _handle_get_stock(intent, entities, requested_medicine, medicine):
        """Handle get_stock intent"""
        # Get all inventory items for this medicine
        inventory_items = InventoryService.get_inventory_by_medicine(medicine.id)
        
        if not inventory_items:
            return jsonify(CommandController._with_nlu({
                'message': f"There is no stock available for {medicine.name}.",
                'voice': True,
                'medicine_available': True,
                'requested_medicine': requested_medicine,
                'resolved_medicine': medicine.name,
                'stock': []
            }, intent, entities)), 200
        
        # Build detailed stock message
        stock_details = []
        total_quantity = {}
        
        for item in inventory_items:
            stock_details.append({
                'batch_id': item.batch_id,
                'unit': item.unit.value,
                'quantity': item.quantity,
                'expiry_date': item.expiry_date.isoformat(),
                'purchase_date': item.purchase_date.isoformat() if item.purchase_date else None
            })
            
            # Aggregate by unit
            unit_key = item.unit.value
            if unit_key not in total_quantity:
                total_quantity[unit_key] = 0
            total_quantity[unit_key] += item.quantity
        
        # Generate voice message
        batch_messages = []
        for item in inventory_items:
            batch_msg = f"Batch {item.batch_id} has {item.quantity} {item.unit.value}{'s' if item.quantity != 1 else ''}"
            if item.expiry_date:
                batch_msg += f" expiring on {item.expiry_date.strftime('%B %d, %Y')}"
            batch_messages.append(batch_msg)
        
        message = f"Stock information for {medicine.name}: " + ". ".join(batch_messages) + "."
        
        return jsonify(CommandController._with_nlu({
            'message': message,
            'voice': True,
            'medicine_available': True,
            'requested_medicine': requested_medicine,
            'resolved_medicine': medicine.name,
            'total_by_unit': total_quantity
        }, intent, entities)), 200
    
    @staticmethod
    def _handle_know_expiration(intent, entities, requested_medicine, medicine):
        """Handle know_expiration intent"""
        # Get all inventory items for this medicine
        inventory_items = InventoryService.get_inventory_by_medicine(medicine.id)
        
        if not inventory_items:
            return jsonify(CommandController._with_nlu({
                'message': f"There is no inventory information available for {medicine.name}.",
                'voice': True,
                'medicine_available': True,
                'requested_medicine': requested_medicine,
                'resolved_medicine': medicine.name,
                'expiration_info': []
            }, intent, entities)), 200
        
        # Build expiration info
        expiration_details = []
        expired_count = 0
        expiring_soon_count = 0
        today = date.today()
        
        for item in inventory_items:
            is_expired = item.expiry_date < today
            days_until_expiry = (item.expiry_date - today).days
            
            status = 'expired' if is_expired else ('expiring_soon' if days_until_expiry <= 30 else 'valid')
            
            if is_expired:
                expired_count += 1
            elif days_until_expiry <= 30:
                expiring_soon_count += 1
            
            expiration_details.append({
                'batch_id': item.batch_id,
                'unit': item.unit.value,
                'quantity': item.quantity,
                'expiry_date': item.expiry_date.isoformat(),
                'days_until_expiry': days_until_expiry,
                'status': status,
                'purchase_date': item.purchase_date.isoformat() if item.purchase_date else None
            })
        
        # Generate voice message
        batch_messages = []
        for item in inventory_items:
            days_until = (item.expiry_date - today).days
            
            if days_until < 0:
                status_msg = f"expired {abs(days_until)} days ago"
            elif days_until == 0:
                status_msg = "expires today"
            elif days_until <= 30:
                status_msg = f"expires in {days_until} days"
            else:
                status_msg = f"expires on {item.expiry_date.strftime('%B %d, %Y')}"
            
            batch_msg = f"Batch {item.batch_id} with {item.quantity} {item.unit.value}{'s' if item.quantity != 1 else ''} {status_msg}"
            batch_messages.append(batch_msg)
        
        summary = f"Expiration information for {medicine.name}: "
        if expired_count > 0:
            summary += f"{expired_count} batch{'es' if expired_count != 1 else ''} expired. "
        if expiring_soon_count > 0:
            summary += f"{expiring_soon_count} batch{'es' if expiring_soon_count != 1 else ''} expiring soon. "
        
        message = summary + ". ".join(batch_messages) + "."
        
        return jsonify(CommandController._with_nlu({
            'message': message,
            'voice': True,
            'medicine_available': True,
            'requested_medicine': requested_medicine,
            'resolved_medicine': medicine.name,
            'expiration_info': expiration_details,
            'summary': {
                'total_batches': len(inventory_items),
                'expired': expired_count,
                'expiring_soon': expiring_soon_count,
                'valid': len(inventory_items) - expired_count - expiring_soon_count
            }
        }, intent, entities)), 200
    
    @staticmethod
    def get_model_info():
        """Get information about the loaded NLU model"""
        info = NLUService.get_model_info()
        
        if info is None:
            return jsonify({
                'loaded': False,
                'error': 'No model loaded'
            }), 503
        
        return jsonify(info), 200
