# Voice-Inventory-Management

A voice-enabled assistant for retail shops that helps staff check stock levels, track expiry dates, generate low-stock alerts, and log sales hands-free during busy hours.

## Overview
Voice-based inventory management system using Rasa NLU for intent and entity recognition. This project enables natural language understanding for pharmacy inventory operations.

## Project Structure
```
Intent-Entity-Recognition/
├── data.py                 # Single source of truth for all training data
├── data_generation.py      # Automated Rasa NLU file generator
├── config.yml             # NLU pipeline configuration (auto-generated)
├── domain.yml             # Intents, entities, responses (auto-generated)
├── credentials.yml        # Channel credentials (auto-generated)
├── endpoints.yml          # Endpoint configurations (auto-generated)
├── data/
│   └── nlu.yml           # Training data with entity annotations (auto-generated)
└── models/               # Trained models directory
```

## Intents Supported
1. **update_inventory** - Track inventory changes (sales, dispensing)
2. **get_stock** - Query current stock levels
3. **know_expiration** - Check medicine expiration status

## Entities Recognized
- **count** - Numeric quantities (e.g., "10", "5") - *only in update_inventory*
- **unit** - Measurement units (tablets, capsules, strips, units) - *only in update_inventory*
- **medicine** - Medicine names (100 common medicines) - *in all intents*

**Entity Distribution:**
- `update_inventory`: 3 entities (count, unit, medicine)
- `get_stock`: 1 entity (medicine only)
- `know_expiration`: 1 entity (medicine only)

## Quick Start

### 1. Generate Training Data
```bash
cd Intent-Entity-Management
python data_generation.py
```

This will automatically:
- Read sentence templates from `data.py`
- Replace `<MEDICINE>` placeholders with actual medicine names
- Auto-annotate entities (count, unit, medicine)
- Generate all required Rasa NLU files

### 2. Train the NLU Model
```bash
rasa train nlu
```

### 3. Test the Model
```bash
rasa shell nlu
```

### 4. Example Queries
Try these in the Rasa shell:
- "gave 10 tablets of Paracetamol"
- "how many capsules of Ibuprofen are left"
- "check if Aspirin strips are expired"

## Data Customization

### Adding New Medicines
Edit `data.py` and add medicine names to the `medicines` list:
```python
medicines = [
    "Paracetamol",
    "Ibuprofen",
    "YourNewMedicine",  # Add here
    ...
]
```

### Adding New Sentence Templates
Edit `data.py` and add templates to the intent lists:
```python
training_sentences = [
    "gave <COUNT> <UNIT> of <MEDICINE>",
    "your new template here",  # Add here
    ...
]
```

### Regenerate Files
After any changes to `data.py`, simply run:
```bash
python data_generation.py
```

## Features
- ✅ 100% automated training data generation
- ✅ Entity auto-annotation in Rasa format
- ✅ Deterministic output (seed=42)
- ✅ NLU-only configuration (no stories/rules)
- ✅ 100 medicine names included
- ✅ 50+ examples per intent
- ✅ Single source of truth (data.py)

## Technical Details
- **Framework**: Rasa 3.1
- **Language**: English
- **NLU Pipeline**: DIETClassifier with entity recognition
- **Training Examples**: ~200 annotated samples
- **Entity Extraction**: Count, Unit, Medicine

---

## Problem Statement

1. **Shop Operations Inventory Management Assistant** - A voice agent for shop staff that:
   - Takes voice commands to check stock levels while they're with customers
   - Creates low-stock alerts and automatic reorder lists
   - Handles expiry date tracking and alerts for near-expiry medicines
   - Logs sales by voice input during busy periods

2. **Prescription Reminder & Refill Assistant** - Build a voice agent that:
   - Calls patients to remind them to take medications at scheduled times
   - Reminds them when it's time to refill chronic medication (diabetes, BP, thyroid meds)
   - Handles simple refill orders over phone ("I need my Thyronorm 50mcg refill")
   - Collects information about whether the patient needs home delivery