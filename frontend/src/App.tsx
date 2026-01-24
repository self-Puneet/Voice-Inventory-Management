import { useState } from 'react';
import './App.css';

interface Medicine {
  id: number;
  name: string;
  created_at: string;
}

interface ExpirationInfo {
  batch_id: string;
  unit: string;
  quantity: number;
  expiry_date: string;
  days_until_expiry: number;
  status: string;
  purchase_date: string;
}

interface ApiResponse {
  message?: string;
  voice?: boolean;
  intent?: string;
  medicine?: Medicine;
  count?: number | string;
  unit?: string;
  requires_confirmation?: boolean;
  total_by_unit?: Record<string, number>;
  stock?: any[];
  expiration_info?: ExpirationInfo[];
  summary?: {
    total_batches: number;
    expired: number;
    expiring_soon: number;
    valid: number;
  };
  error?: string;
  confidence?: number;
  entities?: any[];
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

  const getExpiryStatusColor = (status: string) => {
    switch (status) {
      case 'expired':
        return '#e74c3c';
      case 'expiring_soon':
        return '#f39c12';
      case 'valid':
        return '#27ae60';
      default:
        return '#95a5a6';
    }
  };

  const renderResponse = () => {
    if (!response) return null;

    return (
      <div className="response-container">
        <div className={`status-badge ${getStatusColor(statusCode)}`}>
          {statusCode ? `Status: ${statusCode}` : 'Network Error'}
        </div>

        {/* Main Message */}
        {response.message && (
          <div className="response-section">
            <h3>Response Message</h3>
            <div className="message-box">
              {response.message}
              {response.voice && <span className="voice-indicator">🔊 Voice</span>}
            </div>
          </div>
        )}

        {/* Error Message */}
        {response.error && (
          <div className="response-section">
            <h3>Error</h3>
            <div className="error-box">{response.error}</div>
          </div>
        )}

        {/* Intent Information */}
        {response.intent && (
          <div className="response-section">
            <h3>Detected Intent</h3>
            <div className="info-box intent-badge">{response.intent}</div>
          </div>
        )}

        {/* Medicine Information */}
        {response.medicine && (
          <div className="response-section">
            <h3>Medicine Details</h3>
            <div className="medicine-card">
              <div className="medicine-row">
                <span className="label">ID:</span>
                <span className="value">{response.medicine.id}</span>
              </div>
              <div className="medicine-row">
                <span className="label">Name:</span>
                <span className="value">{response.medicine.name}</span>
              </div>
              <div className="medicine-row">
                <span className="label">Created:</span>
                <span className="value">{new Date(response.medicine.created_at).toLocaleString()}</span>
              </div>
            </div>
          </div>
        )}

        {/* Update Inventory Details */}
        {response.intent === 'update_inventory' && response.count !== undefined && (
          <div className="response-section">
            <h3>Inventory Update Details</h3>
            <div className="inventory-update-card">
              <div className="update-row">
                <span className="label">Quantity:</span>
                <span className="value highlight">{response.count} {response.unit}</span>
              </div>
              {response.requires_confirmation && (
                <div className="confirmation-badge">⚠️ Requires Confirmation</div>
              )}
            </div>
          </div>
        )}

        {/* Stock Information */}
        {response.total_by_unit && (
          <div className="response-section">
            <h3>Stock Summary</h3>
            <div className="stock-summary">
              {Object.entries(response.total_by_unit).map(([unit, quantity]) => (
                <div key={unit} className="stock-item">
                  <span className="stock-unit">{unit}</span>
                  <span className="stock-quantity">{quantity}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Expiration Information */}
        {response.expiration_info && response.expiration_info.length > 0 && (
          <div className="response-section">
            <h3>Expiration Details</h3>
            
            {response.summary && (
              <div className="expiry-summary">
                <div className="summary-item">
                  <span className="summary-label">Total Batches:</span>
                  <span className="summary-value">{response.summary.total_batches}</span>
                </div>
                <div className="summary-item expired">
                  <span className="summary-label">Expired:</span>
                  <span className="summary-value">{response.summary.expired}</span>
                </div>
                <div className="summary-item expiring">
                  <span className="summary-label">Expiring Soon:</span>
                  <span className="summary-value">{response.summary.expiring_soon}</span>
                </div>
                <div className="summary-item valid">
                  <span className="summary-label">Valid:</span>
                  <span className="summary-value">{response.summary.valid}</span>
                </div>
              </div>
            )}

            <div className="expiry-table">
              <div className="table-header">
                <span>Batch ID</span>
                <span>Quantity</span>
                <span>Expiry Date</span>
                <span>Days</span>
                <span>Status</span>
              </div>
              {response.expiration_info.map((item, index) => (
                <div key={index} className="table-row">
                  <span className="batch-id">{item.batch_id}</span>
                  <span>{item.quantity} {item.unit}</span>
                  <span>{new Date(item.expiry_date).toLocaleDateString()}</span>
                  <span className={item.days_until_expiry < 0 ? 'negative' : ''}>
                    {item.days_until_expiry > 0 ? '+' : ''}{item.days_until_expiry}
                  </span>
                  <span 
                    className="status-badge-small"
                    style={{ backgroundColor: getExpiryStatusColor(item.status) }}
                  >
                    {item.status.replace('_', ' ')}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Confidence Score (when medicine not found) */}
        {response.confidence !== undefined && (
          <div className="response-section">
            <h3>Confidence Score</h3>
            <div className="confidence-box">
              <div className="confidence-bar">
                <div 
                  className="confidence-fill" 
                  style={{ 
                    width: `${response.confidence * 100}%`,
                    backgroundColor: response.confidence >= 0.85 ? '#27ae60' : '#e74c3c'
                  }}
                />
              </div>
              <span className="confidence-text">{(response.confidence * 100).toFixed(1)}%</span>
              {response.confidence < 0.85 && (
                <div className="confidence-note">Below threshold (85%)</div>
              )}
            </div>
          </div>
        )}

        {/* Entities (for debugging) */}
        {response.entities && response.entities.length > 0 && (
          <div className="response-section">
            <h3>Detected Entities</h3>
            <div className="entities-list">
              {response.entities.map((entity, index) => (
                <div key={index} className="entity-item">
                  <span className="entity-name">{entity.entity}:</span>
                  <span className="entity-value">{entity.value}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Raw JSON Response */}
        <div className="response-section">
          <h3>Raw JSON Response</h3>
          <textarea 
            className="json-response"
            value={JSON.stringify(response, null, 2)}
            readOnly
          />
        </div>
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
