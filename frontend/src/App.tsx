import { useState } from 'react';
import './App.css';

interface Intent {
  name: string;
  confidence: number;
}

interface Entity {
  entity: string;
  value: string;
  confidence?: number;
}

interface ApiResponse {
  intent?: Intent;
  entities?: Entity[];
  medicine_available?: boolean;
  requested_medicine?: string;
  resolved_medicine?: string;
  message?: string;
  voice?: boolean;
  error?: string;
}

function App() {
  const [inputText, setInputText] = useState('');
  const [response, setResponse] = useState<ApiResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [statusCode, setStatusCode] = useState<number | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!inputText.trim()) {
      setResponse({ error: 'Please enter a command' });
      setStatusCode(400);
      return;
    }

    setLoading(true);
    setResponse(null);
    setStatusCode(null);

    try {
      const res = await fetch('http://localhost:5000/api/command', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ text: inputText }),
      });

      setStatusCode(res.status);
      const data = await res.json();
      setResponse(data);
    } catch (error) {
      setResponse({ 
        error: 'Network error: Unable to connect to the server. Make sure the API server is running on http://localhost:5000' 
      });
      setStatusCode(0);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status: number | null) => {
    if (status === null || status === 0) return 'error';
    if (status >= 200 && status < 300) return 'success';
    if (status >= 400 && status < 500) return 'warning';
    return 'error';
  };

  const renderResponse = () => {
    if (!response) return null;

    const intentName = response.intent?.name || 'Not detected';
    const confidence = response.intent?.confidence ?? 0;
    const confidencePercent = (confidence * 100).toFixed(1);
    const entities = response.entities || [];
    const medicineNotAvailable = response.medicine_available === false;

    return (
      <div className="response-container">
        <div className={`status-badge ${getStatusColor(statusCode)}`}>
          {statusCode ? `Status: ${statusCode}` : 'Network Error'}
        </div>

        {/* Error Message */}
        {response.error && (
          <div className="response-section">
            <h3>Error</h3>
            <div className="error-box">{response.error}</div>
          </div>
        )}

        {/* Intent Information */}
        <div className="response-section">
          <h3>Detected Intent</h3>
          <div className="intent-summary">
            <div className="info-box intent-badge">{intentName}</div>
            <div className="confidence-text">Confidence: {confidencePercent}%</div>
          </div>
        </div>

        {/* Entities */}
        <div className="response-section">
          <h3>Detected Entities</h3>
          {entities.length > 0 ? (
            <div className="entities-list">
              {entities.map((entity, index) => (
                <div key={`${entity.entity}-${index}`} className="entity-item">
                  <span className="entity-name">{entity.entity}:</span>
                  <span className="entity-value">{entity.value}</span>
                </div>
              ))}
            </div>
          ) : (
            <div className="info-box">No entities detected.</div>
          )}
        </div>

        {/* Medicine availability message */}
        {medicineNotAvailable && (
          <div className="response-section">
            <h3>Medicine Status</h3>
            <div className="message-box">
              {response.message || 'The requested medicine is not available in the database.'}
            </div>
          </div>
        )}
      </div>
    );
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>🏥 Voice Inventory Management</h1>
        <p className="subtitle">Natural Language Command Interface</p>
      </header>

      <main className="app-main">
        <div className="command-section">
          <h2>Enter Command</h2>
          <form onSubmit={handleSubmit} className="command-form">
            <div className="input-group">
              <input
                type="text"
                value={inputText}
                onChange={(e) => setInputText(e.target.value)}
                placeholder='e.g., "Add 10 tablets of Paracetamol"'
                className="command-input"
                disabled={loading}
              />
              <button 
                type="submit" 
                className="submit-button"
                disabled={loading}
              >
                {loading ? 'Processing...' : 'Send Command'}
              </button>
            </div>
          </form>

          <div className="examples">
            <h4>Example Commands:</h4>
            <ul>
              <li onClick={() => setInputText("Add 10 tablets of Paracetamol")}>
                Add 10 tablets of Paracetamol
              </li>
              <li onClick={() => setInputText("What's the stock of Paracetamol?")}>
                What's the stock of Paracetamol?
              </li>
              <li onClick={() => setInputText("When does Paracetamol expire?")}>
                When does Paracetamol expire?
              </li>
            </ul>
          </div>
        </div>

        {renderResponse()}
      </main>
    </div>
  );
}

export default App;
