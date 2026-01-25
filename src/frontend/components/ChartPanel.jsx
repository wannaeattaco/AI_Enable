import { useMemo } from 'react';
import {
  LineChart, Line, XAxis, YAxis, Tooltip,
  ResponsiveContainer, Legend
} from 'recharts';

export default function ChartPanel({ historyRows, predRows, label, granularity }) {

  const data = useMemo(() => {
    const historyData = historyRows.map(r => {
      const ts = new Date(r.timestamp).getTime();
      return {
        timestamp: ts,
        history: r.value,
        forecast: null
      };
    });

    const forecastData = predRows.map(r => {
      const ts = new Date(r.timestamp).getTime();
      return {
        timestamp: ts,
        history: null,
        forecast: r.yhat
      };
    });

    return [...historyData, ...forecastData].sort(
      (a, b) => a.timestamp - b.timestamp
    );
  }, [historyRows, predRows]);

  return (
    <div style={{ height: 420, width: '100%', minHeight: 420, minWidth: 300 }}>
      <ResponsiveContainer width="100%" height={420}>
        <LineChart data={data} margin={{ top: 10, right: 30, bottom: 20, left: 10 }}>
          
          <XAxis
            dataKey="timestamp"
            type="number"
            scale="time"
            domain={['auto', 'auto']}
            tick={{ fontSize: 11, fill: '#718096' }}
            stroke="#cbd5e0"
            tickFormatter={(ts) =>
              new Date(ts).toISOString().slice(0, 16).replace('T', ' ')
            }
          />

          <YAxis
            tick={{ fontSize: 11, fill: '#718096' }}
            stroke="#cbd5e0"
          />

          <Tooltip
            formatter={(v) => v?.toFixed ? v.toFixed(3) : v}
            labelFormatter={(l) =>
              `Time: ${new Date(Number(l)).toISOString().replace('T', ' ').slice(0, 16)}`
            }
            contentStyle={{
              backgroundColor: 'white',
              border: '1px solid #e2e8f0',
              borderRadius: 8,
              boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)'
            }}
          />

          <Legend wrapperStyle={{ paddingTop: '10px' }} iconType="line" />

          <Line
            type="linear"
            dataKey="history"
            name="Historical Data"
            stroke="#667eea"
            strokeWidth={1}
            dot={false}
            isAnimationActive={false}
            connectNulls={true}
          />

          <Line
            type="linear"
            dataKey="forecast"
            name="AI Forecast"
            stroke="#48bb78"
            strokeWidth={1}
            strokeDasharray="8 4"
            dot={false}
            isAnimationActive={false}
            connectNulls={true}
          />

        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
