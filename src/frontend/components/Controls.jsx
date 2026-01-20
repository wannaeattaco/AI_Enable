import { useEffect, useState } from 'react';
import { getMeta } from '../api';

function formatDate(date, granularity) {
  if (!date) return '';
  const d = new Date(date);
  if (granularity === 'daily') {
    return d.toISOString().slice(0, 10);
  }
  return d.toISOString().slice(0, 16);
}

export default function Controls({ state, setState }) {
  const [meta, setMeta] = useState({ locations: [], depths_cm: [30, 60, 90, 120, 150] });
  const [loading, setLoading] = useState(true);
  const { location, granularity, variable, depth_cm, start, end } = state;

  useEffect(() => {
    getMeta()
      .then((data) => {
        setMeta(data);
        // Set first location if none is set
        if (!location && data.locations && data.locations.length > 0) {
          setState(s => ({ ...s, location: data.locations[0] }));
        }
      })
      .finally(() => setLoading(false));
  }, []);

  const dateType = granularity === 'hourly' ? 'datetime-local' : 'date';

  function handleGranularityChange(e) {
    const newGranularity = e.target.value;
    setState(s => ({
      ...s,
      granularity: newGranularity,
      start: formatDate(s.start, newGranularity),
      end: formatDate(s.end, newGranularity),
    }));
  }

  return (
    <div>
      <h3 style={{ fontSize: '1.125rem', marginBottom: '1rem', color: '#2d3748' }}>🎛️ Query Parameters</h3>
      <div style={{ 
        display: 'grid', 
        gap: '1rem', 
        gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', 
        alignItems: 'end' 
      }}>
        <div>
          <label>🕒 Granularity</label>
          <select value={granularity} onChange={handleGranularityChange}>
            <option value="hourly">Hourly</option>
            <option value="daily">Daily</option>
          </select>
        </div>
        <div>
          <label>📍 Location</label>
          <select value={location} onChange={e => setState(s => ({ ...s, location: e.target.value }))}>
            {loading && <option value={location}>{location}</option>}
            {!loading && meta.locations.length === 0 && <option value={location}>{location}</option>}
            {meta.locations.map(loc => <option key={loc} value={loc}>{loc}</option>)}
          </select>
        </div>
        <div>
          <label>📊 Variable</label>
          <select value={variable} onChange={e => setState(s => ({ ...s, variable: e.target.value }))}>
            <option value="VW">VW (Volumetric Water)</option>
            <option value="T">T (Temperature)</option>
          </select>
        </div>
        <div>
          <label>📏 Depth (cm)</label>
          <select value={depth_cm} onChange={e => setState(s => ({ ...s, depth_cm: parseInt(e.target.value) }))}>
            {meta.depths_cm.map(d => <option key={d} value={d}>{d} cm</option>)}
          </select>
        </div>
        <div>
          <label>📅 Start Date</label>
          <input type={dateType} value={start} onChange={e => setState(s => ({ ...s, start: e.target.value }))} />
        </div>
        <div>
          <label>📅 End Date</label>
          <input type={dateType} value={end} onChange={e => setState(s => ({ ...s, end: e.target.value }))} />
        </div>
      </div>
    </div>
  );
}