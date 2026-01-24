# Voice Inventory Management - Frontend

React-based web interface for testing the Voice Inventory Management API.

## Features

- 🎯 Natural language command input
- 📊 Comprehensive response display for all API scenarios
- 🎨 Modern, responsive UI design
- 📋 Uneditable text fields showing formatted responses
- 🔄 Real-time API status indicators
- 💊 Medicine details visualization
- 📅 Expiration tracking with color-coded status
- 📦 Stock summary display
- 🔍 Confidence score visualization
- 📄 Raw JSON response view

## Prerequisites

- Node.js 18+ installed
- Backend API server running on http://localhost:5000

## Installation

Already installed during project creation. If you need to reinstall:

```bash
cd frontend
npm install
```

## Running the Application

The development server is already running, but if you need to start it:

```bash
cd frontend
npm run dev
```

Then open http://localhost:5173 in your browser.

## Usage

1. **Enter a command** in the text input field
2. **Click "Send Command"** to submit
3. **View the response** displayed below with:
   - Status code badge
   - Formatted response message
   - Medicine details (if applicable)
   - Intent information
   - Stock/expiration details
   - Raw JSON response

### Example Commands

- `Add 10 tablets of Paracetamol`
- `What's the stock of Paracetamol?`
- `When does Paracetamol expire?`

Click on any example command to auto-fill the input field.

## API Response Handling

The application handles all documented API scenarios:

### Success Responses (200 OK)
- ✅ Update inventory with confirmation
- ✅ Get stock information
- ✅ Check expiration details
- ✅ Unknown intent messages

### Error Responses
- ⚠️ 400 Bad Request - Missing quantity/unit/medicine
- ❌ 404 Not Found - Medicine not found
- 🔴 500/503 Server Error - Service unavailable
- 🌐 Network Error - Connection failed

## UI Components

### Status Badges
- **Green** - Successful response (200)
- **Yellow** - Client error (400-499)
- **Red** - Server error (500+) or network error

### Expiration Status
- **Red** - Expired batches
- **Orange** - Expiring soon (≤30 days)
- **Green** - Valid batches (>30 days)

### Response Sections
1. Response Message (with voice indicator if applicable)
2. Error Messages
3. Detected Intent
4. Medicine Details
5. Inventory Update Details (with confirmation badge)
6. Stock Summary (by unit type)
7. Expiration Details (table with color-coded status)
8. Confidence Score (with progress bar)
9. Detected Entities
10. Raw JSON Response

## Building for Production

```bash
npm run build
```

The build output will be in the `dist/` folder.

## Technologies Used

- **React 18** with TypeScript
- **Vite** for fast development and building
- **CSS3** with modern features (Grid, Flexbox, Gradients)
- **Fetch API** for HTTP requests

## Project Structure

```
frontend/
├── src/
│   ├── App.tsx          # Main application component
│   ├── App.css          # Application styles
│   ├── index.css        # Global styles
│   └── main.tsx         # Entry point
├── public/              # Static assets
└── package.json         # Dependencies
```

## Notes

- The application expects the backend API to be running on `http://localhost:5000`
- All response fields are displayed as uneditable text fields/areas
- The design is responsive and works on mobile devices
- Text-to-speech functionality is indicated but not implemented (requires additional browser API integration)

## Troubleshooting

**Can't connect to API:**
- Ensure the backend server is running on http://localhost:5000
- Check for CORS issues in browser console
- Verify network connectivity

**Development server not starting:**
- Delete `node_modules` and run `npm install` again
- Check if port 5173 is already in use
- Try `npm run dev -- --port 5174` to use a different port
