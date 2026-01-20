import { useEffect, useState } from 'react';
import Controls from './components/Controls';
import ChartPanel from './components/ChartPanel';
import IngestPanel from './components/IngestPanel';
import { getData, trainModel, predict } from './api';

function formatDate(date, granularity) {
  const d = new Date(date);
  if (granularity === 'daily') {
    return d.toISOString().slice(0, 10);
  }
  return d.toISOString().slice(0, 16);
}

export default function App() {
  const [state, setState] = useState({
    granularity: 'hourly',
    location: '',
    variable: 'VW',
    depth_cm: 30,
    start: '',
    end: '',
  });
  const [history, setHistory] = useState([]);
  const [preds, setPreds] = useState([]);
  const [trainingStatus, setTrainingStatus] = useState(null);
  const [locationsLoaded, setLocationsLoaded] = useState(false);

  async function load() {
  const { granularity, location, variable, depth_cm, start, end } = state;

  // Don't load if location is not set yet
  if (!location) return;

  setHistory([]);
  setPreds([]);

  let histRes;

  try {
    histRes = await getData({ granularity, location, variable, depth_cm, start, end });
  } catch (err) {
    console.error("Failed to load history:", err);
    return; // stop here if backend failed
  }

  // 🔒 safety check
  if (!histRes || !histRes.rows) {
    console.error("No rows returned:", histRes);
    return;
  }

  setHistory(histRes.rows);

  if (histRes.rows.length > 0) {
    if (!start || !end) {
      const firstDate = new Date(histRes.rows[0].timestamp);
      const lastDate = new Date(histRes.rows[histRes.rows.length - 1].timestamp);

      setState(s => ({
        ...s,
        start: formatDate(firstDate, s.granularity),
        end: formatDate(lastDate, s.granularity),
      }));
    }

    const lastHistDate = new Date(histRes.rows[histRes.rows.length - 1].timestamp);

    if (end) {
      const endDate = new Date(end);

      if (endDate > lastHistDate) {
        const timeDiff = endDate.getTime() - lastHistDate.getTime();
        const steps = Math.ceil(
          timeDiff / (1000 * 60 * (granularity === 'hourly' ? 60 : 1440))
        );

        if (steps > 0) {
          try {
            const predRes = await predict({ location, granularity, variable, depth_cm, steps });
            setPreds(predRes.rows || []);
          } catch (err) {
            console.error("Prediction failed:", err);
          }
        }
      }
    }
  }
}


  async function handleTrain() {
    const { granularity, location, variable, depth_cm } = state;
    setTrainingStatus('Training in progress...');
    try {
      const res = await trainModel({ granularity, location, variable, depth_cm });
      setTrainingStatus(`Training complete. MAE: ${res.mae.toFixed(4)}`);
    } catch (error) {
      setTrainingStatus(`Training failed: ${error.message}`);
    }
  }

  useEffect(() => {
    load();
  }, [state.granularity, state.location, state.variable, state.depth_cm, state.start, state.end]);

  return (
    <div style={{ maxWidth: 1280, margin: '0 auto', padding: '2rem', minHeight: '100vh' }}>
      {/* Header */}
      <div style={{ 
        background: 'white', 
        borderRadius: 16, 
        padding: '2rem', 
        marginBottom: '2rem',
        boxShadow: '0 4px 6px rgba(0, 0, 0, 0.07), 0 1px 3px rgba(0, 0, 0, 0.06)'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          <div style={{ 
            width: 48, 
            height: 48, 
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            borderRadius: 12,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontSize: '1.5rem'
          }}>🌱</div>
          <div>
            <h1 style={{ fontSize: '1.875rem', color: '#1a202c', marginBottom: '0.25rem' }}>AI in Agriculture</h1>
            <p style={{ margin: 0, color: '#718096', fontSize: '0.9375rem' }}>Sensor Data Visualization & Forecasting</p>
          </div>
        </div>
      </div>

      {/* Controls */}
      <div className="card" style={{ marginBottom: '1.5rem' }}>
        <Controls state={state} setState={setState} />
      </div>

      {/* Actions & Stats */}
      <div className="card" style={{ marginBottom: '1.5rem' }}>
        <div style={{ display: 'flex', gap: '1rem', alignItems: 'center', flexWrap: 'wrap' }}>
          <button onClick={load} style={{ flexShrink: 0 }}>🔄 Reload Data</button>
          <div style={{ 
            padding: '0.5rem 1rem', 
            background: '#f7fafc', 
            borderRadius: 8,
            fontSize: '0.875rem',
            color: '#4a5568',
            border: '1px solid #e2e8f0'
          }}>
            📊 <strong>{history.length}</strong> history points · <strong>{preds.length}</strong> forecast points
          </div>
          {state.start && state.end && (
            <div style={{ 
              padding: '0.5rem 1rem', 
              background: '#edf2f7', 
              borderRadius: 8,
              fontSize: '0.875rem',
              color: '#4a5568',
              border: '1px solid #e2e8f0'
            }}>
              📅 {state.start.replace('T', ' ')} → {state.end.replace('T', ' ')}
            </div>
          )}
        </div>
      </div>

      {/* Chart */}
      <div className="card" style={{ marginBottom: '1.5rem', padding: '1.5rem' }}>
        <h2 style={{ fontSize: '1.25rem', marginBottom: '1rem', color: '#2d3748' }}>
          {state.location || 'Loading...'} · {state.variable} at {state.depth_cm}cm depth
        </h2>
        <div style={{ width: "100%", height: 420, minHeight: 420, position: 'relative' }}>
          {state.location ? (
            <ChartPanel
              historyRows={history}
              predRows={preds}
              label={`${state.location} ${state.variable}_${state.depth_cm}cm`}
              granularity={state.granularity}
            />
          ) : (
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100%', color: '#a0aec0' }}>
              Loading data...
            </div>
          )}
        </div>
      </div>

      {/* Ingest Panel */}
      <IngestPanel onTrain={handleTrain} trainingStatus={trainingStatus} />
    </div>
  );
}