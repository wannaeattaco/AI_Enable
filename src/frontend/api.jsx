const API = import.meta.env.VITE_API_BASE || 'http://localhost:8000';

export async function getMeta() {
  const res = await fetch(`${API}/meta`);
  return res.json();
}

export async function getData(params) {
  const cleanParams = { ...params };
  if (!cleanParams.start) delete cleanParams.start;
  if (!cleanParams.end) delete cleanParams.end;
  const q = new URLSearchParams(cleanParams);
  const res = await fetch(`${API}/data?${q.toString()}`);
  return res.json();
}

export async function trainModel(payload) {
  const res = await fetch(`${API}/train`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  if (!res.ok) throw new Error((await res.json()).detail || 'train failed');
  return res.json();
}

export async function predict(payload) {
  const res = await fetch(`${API}/predict`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  if (!res.ok) throw new Error((await res.json()).detail || 'predict failed');
  return res.json();
}

export async function ingest(payload) {
  const res = await fetch(`${API}/ingest`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  if (!res.ok) throw new Error((await res.json()).detail || 'ingest failed');
  return res.json();
}