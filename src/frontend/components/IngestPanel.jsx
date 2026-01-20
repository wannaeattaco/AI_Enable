import { useState, useEffect } from 'react';
import { getMeta, ingest } from '../api';

const all_columns = ['VW_30cm', 'VW_60cm', 'VW_90cm', 'VW_120cm', 'VW_150cm', 'T_30cm', 'T_60cm', 'T_90cm', 'T_120cm', 'T_150cm'];
const example_row = ['0.25', '0.28', '0.30', '0.32', '0.33', '15.5', '14.2', '13.8', '13.5', '13.2'];

const hourly_placeholder = `Location Date Time ${all_columns.join(' ')}\nCAF003 09/15/2025 14:00 ${example_row.join(' ')}`;
const daily_placeholder = `Date Location ${all_columns.join(' ')}\n09/15/2025 CAF003 ${example_row.join(' ')}`;

export default function IngestPanel({ onTrain, trainingStatus }) {
  const [locations, setLocations] = useState([]);
  const [granularity, setGranularity] = useState('hourly');
  const [location, setLocation] = useState('');
  const [tsvText, setTsvText] = useState('');
  const [status, setStatus] = useState('');
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    async function fetchMeta() {
      const meta = await getMeta();
      setLocations(meta.locations);
      if (meta.locations.length > 0) {
        setLocation(meta.locations[0]);
      }
    }
    fetchMeta();
  }, []);

  async function handleSubmit(e) {
    e.preventDefault();
    if (!tsvText.trim()) {
      setStatus('Text area is empty.');
      return;
    }
    setBusy(true);
    setStatus('Ingesting data...');
    try {
      await ingest({ location, granularity, tsv_text: tsvText });
      setStatus('Data ingested successfully!');
      setTsvText('');
    } catch (error) {
      setStatus(`Ingestion failed: ${error.message}`);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="card">
      <h2 style={{ fontSize: '1.25rem', marginBottom: '1.25rem', color: '#2d3748' }}>📥 Add New Data</h2>
      <form onSubmit={handleSubmit}>
        <div style={{ display: 'flex', gap: '1rem', marginBottom: '1.25rem', flexWrap: 'wrap' }}>
          <div style={{ minWidth: 200 }}>
            <label>📍 Location</label>
            <select 
              value={location} 
              onChange={e => setLocation(e.target.value)}
            >
              {location && locations.length === 0 && <option value={location}>{location}</option>}
              {locations.map(loc => <option key={loc} value={loc}>{loc}</option>)}
            </select>
          </div>
          <div style={{ minWidth: 200 }}>
            <label>🕒 Granularity</label>
            <select 
              value={granularity} 
              onChange={e => setGranularity(e.target.value)}
            >
              <option value="hourly">Hourly</option>
              <option value="daily">Daily</option>
            </select>
          </div>
        </div>
        <div>
          <label>📝 TSV Data (Tab-Separated Values)</label>
          <textarea
            value={tsvText}
            onChange={e => setTsvText(e.target.value)}
            placeholder={granularity === 'hourly' ? hourly_placeholder : daily_placeholder}
            style={{ height: 180, fontFamily: 'Consolas, Monaco, "Courier New", monospace', fontSize: '0.875rem' }}
          />
        </div>
        <div style={{ marginTop: '1.25rem', display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
          <button type="submit" disabled={busy}>
            {busy ? '⏳ Processing...' : '🚀 Ingest Data'}
          </button>
          <button type="button" disabled={busy} onClick={onTrain} className="secondary-button">
            {busy ? '⏳ Training...' : '🧠 Retrain Model'}
          </button>
          {status && (
            <div style={{ 
              padding: '0.5rem 1rem', 
              background: status.includes('failed') ? '#fed7d7' : status.includes('successfully') ? '#c6f6d5' : '#edf2f7',
              color: status.includes('failed') ? '#c53030' : status.includes('successfully') ? '#22543d' : '#4a5568',
              borderRadius: 8,
              fontSize: '0.875rem',
              fontWeight: 500
            }}>
              {status}
            </div>
          )}
        </div>
      </form>
      {trainingStatus && (
        <div style={{ 
          marginTop: '1.25rem', 
          padding: '1rem', 
          background: trainingStatus.includes('failed') ? '#fed7d7' : trainingStatus.includes('complete') ? '#c6f6d5' : '#bee3f8',
          color: trainingStatus.includes('failed') ? '#c53030' : trainingStatus.includes('complete') ? '#22543d' : '#2c5282',
          borderRadius: 8,
          fontWeight: 500
        }}>
          {trainingStatus}
        </div>
      )}
    </div>
  );
}