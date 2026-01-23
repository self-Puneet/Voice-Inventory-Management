"""
Data Generation Script for Rasa NLU Voice Inventory Management Project

This script automatically generates Rasa NLU training data and configuration files
from the sentence templates and medicine list defined in data.py.

Features:
- Replaces <MEDICINE> placeholders with actual medicine names
- Auto-annotates entities (count, unit, medicine) in Rasa format
- Generates nlu.yml with properly formatted training data
- Updates domain.yml with intents and entities
- Creates config.yml with NLU pipeline
- Updates endpoints.yml and credentials.yml with defaults

Usage:
    python data_generation.py
"""

import re
import random
from pathlib import Path
import yaml

# Import the raw data
from data import get_stock_sentences, know_expiration_sentences, training_sentences, medicines


class RasaNLUDataGenerator:
    """Generates Rasa NLU training data from sentence templates"""
    
    def __init__(self):
        self.medicines = medicines
        self.intents = {
            'update_inventory': training_sentences,
            'get_stock': get_stock_sentences,
            'know_expiration': know_expiration_sentences
        }
        
        # Entity extraction patterns
        self.count_pattern = re.compile(r'\b(\d+)\b')
        self.unit_pattern = re.compile(r'\b(tablets?|capsules?|strips?|units?)\b', re.IGNORECASE)
        
    def annotate_entities(self, text, intent_name):
        """
        Auto-annotate entities in Rasa format
        Returns text with entities marked as [entity_text](entity_type)
        
        Args:
            text: The text to annotate
            intent_name: The intent name to determine which entities to annotate
        """
        annotated_text = text
        
        # Only update_inventory intent gets count and unit entities
        if intent_name == 'update_inventory':
            # Find and annotate count (numbers)
            for match in self.count_pattern.finditer(text):
                count_value = match.group(1)
                # Replace with Rasa annotation format
                annotated_text = annotated_text.replace(
                    count_value, 
                    f"[{count_value}](count)", 
                    1  # Replace only first occurrence to avoid double replacement
                )
            
            # Find and annotate unit
            for match in self.unit_pattern.finditer(text):
                unit_value = match.group(1)
                # Check if it's not already annotated
                if f"[{unit_value}]" not in annotated_text:
                    annotated_text = annotated_text.replace(
                        unit_value,
                        f"[{unit_value}](unit)",
                        1
                    )
        
        # All intents get medicine entity (annotated separately in generate_training_examples)
        return annotated_text
    
    def generate_training_examples(self, intent_name, templates, num_samples=30):
        """
        Generate training examples for a specific intent
        
        Args:
            intent_name: Name of the intent
            templates: List of sentence templates with <MEDICINE> placeholder
            num_samples: Number of examples to generate per intent
        
        Returns:
            List of annotated training examples
        """
        examples = []
        
        # Use a subset of templates to avoid overwhelming the training data
        selected_templates = random.sample(templates, min(num_samples, len(templates)))
        
        for template in selected_templates:
            # Select a random medicine
            medicine = random.choice(self.medicines)
            
            # Replace the <MEDICINE> placeholder
            sentence = template.replace('<MEDICINE>', medicine)
            
            # Annotate entities (count and unit only for update_inventory)
            annotated = self.annotate_entities(sentence, intent_name)
            
            # Now annotate the medicine name (for all intents)
            # Find the medicine in the annotated text and mark it
            if medicine in annotated:
                annotated = annotated.replace(
                    medicine,
                    f"[{medicine}](medicine)",
                    1
                )
            
            examples.append(annotated)
        
        return examples
    
    def generate_nlu_yml(self):
        """Generate the nlu.yml file with all training data"""
        nlu_data = {
            'version': '3.1',
            'nlu': []
        }
        
        # Add basic intents (greet, goodbye, etc.)
        basic_intents = {
            'greet': [
                'hey', 'hello', 'hi', 'hello there', 'good morning', 
                'good evening', 'hey there', 'good afternoon'
            ],
            'goodbye': [
                'bye', 'goodbye', 'see you later', 'good night', 
                'have a nice day', 'bye bye'
            ],
            'affirm': [
                'yes', 'y', 'indeed', 'of course', 'that sounds good', 'correct'
            ],
            'deny': [
                'no', 'n', 'never', "I don't think so", 'no way', 'not really'
            ]
        }
        
        # Add basic intents
        for intent, examples in basic_intents.items():
            nlu_data['nlu'].append({
                'intent': intent,
                'examples': examples  # Pass as list, not formatted string
            })
        
        # Add inventory management intents with entity annotations
        for intent_name, templates in self.intents.items():
            examples = self.generate_training_examples(intent_name, templates, num_samples=50)
            
            nlu_data['nlu'].append({
                'intent': intent_name,
                'examples': examples  # Pass as list, not formatted string
            })
        
        return nlu_data
    
    def generate_domain_yml(self):
        """Generate domain.yml with intents and entities"""
        domain = {
            'version': '3.1',
            'intents': ['greet', 'goodbye', 'affirm', 'deny'] + list(self.intents.keys()),
            'entities': ['count', 'unit', 'medicine'],
            'responses': {
                'utter_greet': [{'text': 'Hello! How can I help with inventory today?'}],
                'utter_goodbye': [{'text': 'Goodbye! Have a great day!'}],
                'utter_affirm': [{'text': 'Great!'}],
                'utter_deny': [{'text': 'Okay, no problem.'}]
            },
            'session_config': {
                'session_expiration_time': 60,
                'carry_over_slots_to_new_session': True
            }
        }
        
        return domain
    
    def generate_config_yml(self):
        """Generate config.yml with NLU pipeline only"""
        config = {
            'recipe': 'default.v1',
            'assistant_id': '20260124-voice-inventory-nlu',
            'language': 'en',
            'pipeline': [
                {'name': 'WhitespaceTokenizer'},
                {'name': 'RegexFeaturizer'},
                {'name': 'LexicalSyntacticFeaturizer'},
                {'name': 'CountVectorsFeaturizer'},
                {
                    'name': 'CountVectorsFeaturizer',
                    'analyzer': 'char_wb',
                    'min_ngram': 1,
                    'max_ngram': 4
                },
                {
                    'name': 'DIETClassifier',
                    'epochs': 100,
                    'constrain_similarities': True,
                    'entity_recognition': True
                },
                {'name': 'EntitySynonymMapper'},
                {
                    'name': 'ResponseSelector',
                    'epochs': 100,
                    'constrain_similarities': True
                },
                {
                    'name': 'FallbackClassifier',
                    'threshold': 0.3,
                    'ambiguity_threshold': 0.1
                }
            ],
            'policies': None
        }
        
        return config
    
    def generate_endpoints_yml(self):
        """Generate endpoints.yml with default structure"""
        endpoints = """# This file contains the different endpoints your bot can use.

# Server where the models are pulled from.
# https://rasa.com/docs/rasa/model-storage#fetching-models-from-a-server

#models:
#  url: http://my-server.com/models/default_core@latest
#  wait_time_between_pulls:  10   # [optional](default: 100)

# Server which runs your custom actions.
# https://rasa.com/docs/rasa/custom-actions

#action_endpoint:
#  url: "http://localhost:5055/webhook"

# Tracker store which is used to store the conversations.
# By default the conversations are stored in memory.
# https://rasa.com/docs/rasa/tracker-stores

#tracker_store:
#    type: redis
#    url: <host of the redis instance, e.g. localhost>
#    port: <port of your redis instance, usually 6379>
#    db: <number of your database within redis, e.g. 0>
#    password: <password used for authentication>
#    use_ssl: <whether or not the communication is encrypted, default false>

#tracker_store:
#    type: mongod
#    url: <url to your mongo instance, e.g. mongodb://localhost:27017>
#    db: <name of the db within your mongo instance, e.g. rasa>
#    username: <username used for authentication>
#    password: <password used for authentication>

# Event broker which all conversation events should be streamed to.
# https://rasa.com/docs/rasa/event-brokers

#event_broker:
#  url: localhost
#  username: username
#  password: password
#  queue: queue
"""
        return endpoints
    
    def generate_credentials_yml(self):
        """Generate credentials.yml with default structure"""
        credentials = """# This file contains the credentials for the voice & chat platforms
# which your bot is using.
# https://rasa.com/docs/rasa/messaging-and-voice-channels

rest:
#  # you don't need to provide anything here - this channel doesn't
#  # require any credentials


#facebook:
#  verify: "<verify>"
#  secret: "<your secret>"
#  page-access-token: "<your page access token>"

#slack:
#  slack_token: "<your slack token>"
#  slack_channel: "<the slack channel>"
#  slack_signing_secret: "<your slack signing secret>"

#socketio:
#  user_message_evt: <event name for user message>
#  bot_message_evt: <event name for bot messages>
#  session_persistence: <true/false>

#mattermost:
#  url: "https://<mattermost instance>/api/v4"
#  token: "<bot token>"
#  webhook_url: "<callback URL>"

# This entry is needed if you are using Rasa Enterprise. The entry represents credentials
# for the Rasa Enterprise "channel", i.e. Talk to your bot and Share with guest testers.
rasa:
  url: "http://localhost:5002/api"
"""
        return credentials
    
    def write_yaml_file(self, filepath, data):
        """Write data to YAML file with proper formatting"""
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True, 
                     sort_keys=False, width=1000)
        
        print(f"✓ Generated: {filepath}")
    
    def write_nlu_yaml_file(self, filepath, data):
        """Write NLU YAML file with custom formatting for examples"""
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"version: '{data['version']}'\n")
            f.write("nlu:\n")
            
            for intent_data in data['nlu']:
                f.write(f"- intent: {intent_data['intent']}\n")
                f.write("  examples: |\n")
                
                examples = intent_data['examples']
                for example in examples:
                    f.write(f"    - {example}\n")
                
        print(f"✓ Generated: {filepath}")
    
    def write_text_file(self, filepath, content):
        """Write text content to file"""
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✓ Generated: {filepath}")
    
    def generate_all(self):
        """Generate all Rasa NLU files"""
        print("=" * 60)
        print("Rasa NLU Data Generation")
        print("=" * 60)
        
        # Set random seed for reproducibility
        random.seed(42)
        
        # Generate and write nlu.yml
        print("\n📝 Generating training data...")
        nlu_data = self.generate_nlu_yml()
        self.write_nlu_yaml_file('data/nlu.yml', nlu_data)
        
        # Generate and write domain.yml
        print("\n🏗️ Generating domain configuration...")
        domain_data = self.generate_domain_yml()
        self.write_yaml_file('domain.yml', domain_data)
        
        # Generate and write config.yml
        print("\n⚙️ Generating NLU pipeline configuration...")
        config_data = self.generate_config_yml()
        self.write_yaml_file('config.yml', config_data)
        
        # Generate and write endpoints.yml
        print("\n🔌 Generating endpoints configuration...")
        endpoints_content = self.generate_endpoints_yml()
        self.write_text_file('endpoints.yml', endpoints_content)
        
        # Generate and write credentials.yml
        print("\n🔑 Generating credentials configuration...")
        credentials_content = self.generate_credentials_yml()
        self.write_text_file('credentials.yml', credentials_content)
        
        # Print summary
        print("\n" + "=" * 60)
        print("✅ Generation Complete!")
        print("=" * 60)
        print(f"\nIntents Generated: {len(self.intents) + 4}")
        print(f"  - Basic intents: greet, goodbye, affirm, deny")
        print(f"  - Inventory intents: {', '.join(self.intents.keys())}")
        print(f"\nEntities: count, unit, medicine")
        print(f"Medicines in dataset: {len(self.medicines)}")
        print(f"\n📁 Files generated:")
        print(f"  - data/nlu.yml")
        print(f"  - domain.yml")
        print(f"  - config.yml")
        print(f"  - endpoints.yml")
        print(f"  - credentials.yml")
        print(f"\n🚀 Next steps:")
        print(f"  1. Review generated files")
        print(f"  2. Train the model: rasa train nlu")
        print(f"  3. Test the NLU: rasa shell nlu")
        print("=" * 60)


def main():
    """Main entry point"""
    generator = RasaNLUDataGenerator()
    generator.generate_all()


if __name__ == '__main__':
    main()
