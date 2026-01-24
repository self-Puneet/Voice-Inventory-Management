import os
import requests
import logging
from typing import Optional, Dict, Any, Tuple

# Configure logging
logger = logging.getLogger(__name__)

class NLUService:
    """Service for NLU processing using Rasa HTTP API"""
    
    _rasa_url = None
    
    @classmethod
    def configure(cls, rasa_url: str = None):
        """Configure Rasa server URL"""
        if rasa_url is None:
            rasa_url = os.getenv('RASA_SERVER_URL', 'http://localhost:5005')
        cls._rasa_url = rasa_url.rstrip('/')
        logger.info(f"NLU service configured to use Rasa at: {cls._rasa_url}")
    
    @classmethod
    def parse_text(cls, text: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
        """Parse text and extract intent and entities using Rasa HTTP API"""
        if cls._rasa_url is None:
            cls.configure()
        
        logger.info(f"Parsing text with Rasa: '{text}'")
        
        try:
            # Call Rasa's /model/parse endpoint
            logger.info(f"Sending request to: {cls._rasa_url}/model/parse")
            response = requests.post(
                f"{cls._rasa_url}/model/parse",
                json={"text": text},
                timeout=10
            )
            
            logger.info(f"Rasa response status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                logger.info(f"Rasa raw response: {result}")
                
                # Extract intent
                intent = {
                    "name": result.get("intent", {}).get("name", ""),
                    "confidence": result.get("intent", {}).get("confidence", 0.0)
                }
                logger.info(f"Extracted intent: {intent}")
                
                # Extract entities and filter duplicates
                # Keep only the highest confidence value for each entity type
                entity_map = {}
                raw_entities = result.get("entities", [])
                logger.info(f"Raw entities from Rasa: {raw_entities}")
                
                for entity in raw_entities:
                    entity_type = entity.get("entity")
                    confidence = entity.get("confidence_entity", entity.get("confidence", 0.0))
                    
                    logger.info(f"Processing entity: type={entity_type}, value={entity.get('value')}, confidence={confidence}")
                    
                    # If this entity type is new or has higher confidence, keep it
                    if entity_type not in entity_map or confidence > entity_map[entity_type]["confidence"]:
                        entity_map[entity_type] = {
                            "entity": entity_type,
                            "value": entity.get("value"),
                            "confidence": confidence
                        }
                
                # Convert map to list
                entities = list(entity_map.values())
                logger.info(f"Filtered entities: {entities}")
                
                return {
                    "intent": intent,
                    "entities": entities,
                    "text": text
                }, None
            else:
                error_msg = f"Rasa server error: {response.status_code}"
                logger.error(error_msg)
                return None, error_msg
                
        except requests.exceptions.ConnectionError as e:
            error_msg = "Cannot connect to Rasa server. Make sure it's running on " + cls._rasa_url
            logger.error(f"{error_msg}: {e}")
            return None, error_msg
        except requests.exceptions.Timeout as e:
            error_msg = "Rasa server request timeout"
            logger.error(f"{error_msg}: {e}")
            return None, error_msg
        except Exception as e:
            logger.error(f"Unexpected error in parse_text: {e}", exc_info=True)
            return None, str(e)
    
    @classmethod
    def check_server_status(cls) -> Tuple[bool, str]:
        """Check if Rasa server is running"""
        if cls._rasa_url is None:
            cls.configure()
        
        try:
            response = requests.get(f"{cls._rasa_url}/status", timeout=5)
            if response.status_code == 200:
                return True, "Rasa server is running"
            else:
                return False, f"Rasa server returned status code: {response.status_code}"
        except requests.exceptions.ConnectionError:
            return False, "Cannot connect to Rasa server at " + cls._rasa_url
        except Exception as e:
            return False, str(e)
    
    @classmethod
    def get_model_info(cls) -> Optional[Dict[str, Any]]:
        """Get information about the loaded Rasa model"""
        if cls._rasa_url is None:
            cls.configure()
        
        try:
            is_running, message = cls.check_server_status()
            return {
                "rasa_url": cls._rasa_url,
                "server_running": is_running,
                "message": message
            }
        except Exception as e:
            return {
                "rasa_url": cls._rasa_url,
                "server_running": False,
                "message": str(e)
            }
