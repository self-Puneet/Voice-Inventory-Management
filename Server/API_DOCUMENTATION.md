# Voice Inventory Management - Command API Documentation

## Base URL
```
http://localhost:5000/api
```

---

## Endpoints

### 1. Process Natural Language Command
**POST** `/command`

Process natural language voice commands for inventory management.

#### Request Body
```json
{
  "text": "string (required)"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| text | string | Yes | Natural language command text |

#### Supported Commands

##### Update Inventory
- "Add 10 tablets of Paracetamol"
- "Give 5 strips of Aspirin"
- "Update 20 capsules of Ibuprofen"

##### Check Stock
- "What's the stock of Paracetamol?"
- "How much Aspirin do we have?"
- "Check stock for Ibuprofen"

##### Check Expiration
- "When does Paracetamol expire?"
- "Check expiration of Aspirin"
- "Is Ibuprofen expired?"

---

## Response Scenarios

### Scenario 1: Update Inventory - Success
**Request:**
```json
{
  "text": "Add 10 tablets of Paracetamol"
}
```

**Response:** `200 OK`
```json
{
  "message": "Are you talking about Paracetamol 500mg, giving 10 tablets?",
  "voice": true,
  "intent": "update_inventory",
  "medicine": {
    "id": 1,
    "name": "Paracetamol 500mg",
    "created_at": "2026-01-15T10:30:00"
  },
  "count": 10,
  "unit": "tablet",
  "requires_confirmation": true
}
```

**Frontend Actions:**
- Display confirmation message to user
- Show medicine details
- Provide "Confirm" and "Cancel" buttons
- Use `medicine.id`, `count`, and `unit` for actual inventory update upon confirmation

---

### Scenario 2: Update Inventory - Missing Quantity
**Request:**
```json
{
  "text": "Add Paracetamol"
}
```

**Response:** `400 Bad Request`
```json
{
  "message": "Please specify the quantity.",
  "voice": true
}
```

**Frontend Actions:**
- Display error message
- Prompt user to speak again with quantity
- Example prompt: "Please say the command with quantity, like 'Add 10 tablets of Paracetamol'"

---

### Scenario 3: Update Inventory - Missing Unit
**Request:**
```json
{
  "text": "Add 10 Paracetamol"
}
```

**Response:** `400 Bad Request`
```json
{
  "message": "Please specify the unit (tablet, strip, capsule, or unit).",
  "voice": true
}
```

**Frontend Actions:**
- Display error message
- Show supported units: `tablet`, `strip`, `capsule`, `unit`
- Prompt user to include unit in command

---

### Scenario 4: Get Stock - Medicine Available
**Request:**
```json
{
  "text": "What's the stock of Paracetamol?"
}
```

**Response:** `200 OK`
```json
{
  "message": "Stock information for Paracetamol 500mg: Batch B001 has 50 tablets expiring on January 30, 2026. Batch B002 has 30 tablets expiring on February 15, 2026.",
  "voice": true,
  "total_by_unit": {
    "tablet": 80
  }
}
```

**Frontend Actions:**
- Display/speak the message
- Show total quantities by unit type
- Optionally display batch details in a table:
  - Batch ID
  - Quantity
  - Unit
  - Expiry Date

---

### Scenario 5: Get Stock - No Stock Available
**Request:**
```json
{
  "text": "Check stock for Aspirin"
}
```

**Response:** `200 OK`
```json
{
  "message": "There is no stock available for Aspirin 100mg.",
  "voice": true,
  "medicine": {
    "id": 2,
    "name": "Aspirin 100mg",
    "created_at": "2026-01-15T10:30:00"
  },
  "stock": []
}
```

**Frontend Actions:**
- Display/speak message indicating no stock
- Suggest ordering or adding new inventory
- Show medicine details for reference

---

### Scenario 6: Know Expiration - With Expired Batches
**Request:**
```json
{
  "text": "When does Paracetamol expire?"
}
```

**Response:** `200 OK`
```json
{
  "message": "Expiration information for Paracetamol 500mg: 1 batch expired. Batch B001 with 20 tablets expired 5 days ago. Batch B002 with 50 tablets expires in 15 days.",
  "voice": true,
  "medicine": {
    "id": 1,
    "name": "Paracetamol 500mg",
    "created_at": "2026-01-15T10:30:00"
  },
  "expiration_info": [
    {
      "batch_id": "B001",
      "unit": "tablet",
      "quantity": 20,
      "expiry_date": "2026-01-19",
      "days_until_expiry": -5,
      "status": "expired",
      "purchase_date": "2025-12-01"
    },
    {
      "batch_id": "B002",
      "unit": "tablet",
      "quantity": 50,
      "expiry_date": "2026-02-08",
      "days_until_expiry": 15,
      "status": "expiring_soon",
      "purchase_date": "2025-12-15"
    }
  ],
  "summary": {
    "total_batches": 2,
    "expired": 1,
    "expiring_soon": 1,
    "valid": 0
  }
}
```

**Frontend Actions:**
- Display/speak summary message
- Show color-coded status:
  - **Red**: `expired` (days_until_expiry < 0)
  - **Yellow/Orange**: `expiring_soon` (days_until_expiry ≤ 30)
  - **Green**: `valid` (days_until_expiry > 30)
- Display expiration details in a table or cards
- Highlight urgent items needing attention
- Provide "Remove Expired" action button

---

### Scenario 7: Know Expiration - No Inventory
**Request:**
```json
{
  "text": "Check expiration for Aspirin"
}
```

**Response:** `200 OK`
```json
{
  "message": "There is no inventory information available for Aspirin 100mg.",
  "voice": true,
  "medicine": {
    "id": 2,
    "name": "Aspirin 100mg",
    "created_at": "2026-01-15T10:30:00"
  },
  "expiration_info": []
}
```

**Frontend Actions:**
- Display message indicating no inventory
- Show medicine details
- Suggest adding inventory

---

### Scenario 8: Medicine Not Found
**Request:**
```json
{
  "text": "Add 10 tablets of Xyz123Medicine"
}
```

**Response:** `404 Not Found`
```json
{
  "message": "Sorry, I couldn't find any medicine matching 'Xyz123Medicine' in the database. Please check the name and try again.",
  "voice": true,
  "confidence": 0.45,
  "intent": "update_inventory",
  "entities": [
    {
      "entity": "medicine",
      "value": "Xyz123Medicine"
    },
    {
      "entity": "count",
      "value": "10"
    },
    {
      "entity": "unit",
      "value": "tablet"
    }
  ]
}
```

**Frontend Actions:**
- Display error message
- Show confidence score (below threshold of 0.85)
- Suggest checking medicine name spelling
- Optionally show list of similar medicine names
- Provide "Add New Medicine" option

---

### Scenario 9: No Medicine Mentioned
**Request:**
```json
{
  "text": "Add 10 tablets"
}
```

**Response:** `400 Bad Request`
```json
{
  "error": "No medicine mentioned in the command",
  "voice": true,
  "intent": "update_inventory",
  "entities": [
    {
      "entity": "count",
      "value": "10"
    },
    {
      "entity": "unit",
      "value": "tablet"
    }
  ]
}
```

**Frontend Actions:**
- Display error message
- Prompt user to include medicine name
- Example: "Please say which medicine, like 'Add 10 tablets of Paracetamol'"

---

### Scenario 10: Empty or Invalid Request
**Request:**
```json
{
  "text": ""
}
```

**Response:** `400 Bad Request`
```json
{
  "error": "Text cannot be empty"
}
```

**Frontend Actions:**
- Display error message
- Prompt user to speak again
- Check microphone permissions if voice input

---

### Scenario 11: Missing Request Body
**Request:**
```json
{}
```

**Response:** `400 Bad Request`
```json
{
  "error": "Text is required"
}
```

**Frontend Actions:**
- Display error message
- Ensure request body is properly formatted

---

### Scenario 12: Unknown Intent
**Request:**
```json
{
  "text": "Delete all medicines"
}
```

**Response:** `200 OK`
```json
{
  "message": "I understood you want to delete_all, but I don't know how to handle that yet.",
  "voice": true,
  "intent": "delete_all",
  "medicine": {
    "id": 1,
    "name": "Medicine Name",
    "created_at": "2026-01-15T10:30:00"
  }
}
```

**Frontend Actions:**
- Display message that intent is not supported
- Log for analytics/feature requests
- Show available commands to user

---

### Scenario 13: NLU Service Error
**Request:**
```json
{
  "text": "Add medicine"
}
```

**Response:** `500 Internal Server Error`
```json
{
  "error": "NLU model not loaded or connection failed"
}
```

**Frontend Actions:**
- Display generic error message: "Service temporarily unavailable"
- Retry mechanism (1-2 retries with exponential backoff)
- Show fallback manual input option
- Log error for monitoring

---

## Additional Endpoint

### 2. Get Model Information
**GET** `/command/model-info`

Check NLU model status and information.

#### Response - Model Loaded
**Response:** `200 OK`
```json
{
  "loaded": true,
  "model_path": "path/to/model",
  "version": "1.0.0",
  "last_loaded": "2026-01-24T10:00:00"
}
```

#### Response - Model Not Loaded
**Response:** `503 Service Unavailable`
```json
{
  "loaded": false,
  "error": "No model loaded"
}
```

**Frontend Actions:**
- Use this endpoint on app initialization
- Show warning if model is not loaded
- Disable voice commands feature if unavailable
- Display model version for debugging

---

## Frontend Integration Guidelines

### Voice Input Workflow

```javascript
// 1. Capture voice input
const voiceText = captureVoiceInput();

// 2. Send to API
const response = await fetch('http://localhost:5000/api/command', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({ text: voiceText })
});

// 3. Handle response
const data = await response.json();

if (data.voice) {
  // Use text-to-speech for message
  speakMessage(data.message);
}

// 4. Display results based on intent
if (data.intent === 'update_inventory' && data.requires_confirmation) {
  showConfirmationDialog(data);
} else if (data.intent === 'get_stock') {
  displayStockInformation(data);
} else if (data.intent === 'know_expiration') {
  displayExpirationInformation(data);
}
```

### Error Handling

```javascript
try {
  const response = await fetch('http://localhost:5000/api/command', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text: voiceText })
  });

  const data = await response.json();

  switch (response.status) {
    case 200:
      handleSuccess(data);
      break;
    case 400:
      handleBadRequest(data); // Show user-friendly error
      break;
    case 404:
      handleNotFound(data); // Medicine not found
      break;
    case 500:
    case 503:
      handleServerError(data); // Service error, show retry
      break;
  }
} catch (error) {
  handleNetworkError(error); // Connection failed
}
```

### Response Field Reference

#### Common Fields
| Field | Type | Always Present | Description |
|-------|------|----------------|-------------|
| message | string | Yes (most responses) | Human-readable message for display/voice |
| voice | boolean | Yes (most responses) | Whether message should be spoken |
| intent | string | Yes (success cases) | Detected intent name |
| medicine | object | Yes (when medicine found) | Medicine details |
| error | string | Yes (error responses) | Error description |

#### Intent-Specific Fields

**update_inventory:**
- `count` (number/string): Quantity value
- `unit` (string): Unit type (tablet/strip/capsule/unit)
- `requires_confirmation` (boolean): Always true

**get_stock:**
- `total_by_unit` (object): Aggregated quantities per unit type
- `stock` (array): Empty array when no stock

**know_expiration:**
- `expiration_info` (array): Detailed batch expiration data
- `summary` (object): Counts of expired/expiring/valid batches

### Unit Types
Valid unit values in the system:
- `tablet`
- `strip`
- `capsule`
- `unit`

### Medicine Matching
The system uses fuzzy matching with 85% confidence threshold:
- Confidence ≥ 0.85: Medicine matched successfully
- Confidence < 0.85: Medicine not found (404 response)
- Partial names work: "para" matches "Paracetamol 500mg"
- Case-insensitive matching

### Date Formats
All dates in responses use ISO 8601 format:
- `YYYY-MM-DD` for dates (e.g., "2026-01-24")
- `YYYY-MM-DDTHH:MM:SS` for timestamps (e.g., "2026-01-24T10:30:00")

---

## Testing Examples

```bash
# Update inventory
curl -X POST http://localhost:5000/api/command \
  -H "Content-Type: application/json" \
  -d '{"text": "Add 10 tablets of Paracetamol"}'

# Check stock
curl -X POST http://localhost:5000/api/command \
  -H "Content-Type: application/json" \
  -d '{"text": "What is the stock of Paracetamol?"}'

# Check expiration
curl -X POST http://localhost:5000/api/command \
  -H "Content-Type: application/json" \
  -d '{"text": "When does Paracetamol expire?"}'

# Get model info
curl -X GET http://localhost:5000/api/command/model-info
```

---

## Notes

1. **Voice Field**: When `voice: true`, the message is optimized for text-to-speech output
2. **Confirmation Required**: For update_inventory intent, always show confirmation before making actual database changes
3. **Medicine Names**: System supports fuzzy matching, so partial/misspelled names may still work
4. **Batch Information**: Multiple batches of the same medicine are listed separately with individual expiry dates
5. **Status Color Coding**: Use status field in expiration_info for visual indicators:
   - `expired`: Red/danger
   - `expiring_soon`: Yellow/warning (≤ 30 days)
   - `valid`: Green/success (> 30 days)

---

## Support

For issues or questions:
- Check server logs for detailed error messages
- Verify NLU model is loaded via `/command/model-info`
- Ensure database connection is active
- Validate medicine names exist in database
