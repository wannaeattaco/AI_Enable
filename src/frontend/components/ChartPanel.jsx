import { useMemo } from 'react';
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend } from 'recharts';

export default function ChartPanel({ historyRows, predRows, label, granularity }) {
  const data = useMemo(() => {
    const allTimestamps = [
      ...historyRows.map(r => new Date(r.timestamp)),
      ...predRows.map(r => new Date(r.timestamp))
    ];

    const uniqueTimestamps = [...new Set(allTimestamps.map(ts => ts.getTime()))].sort((a, b) => a - b);

    const historyMap = new Map(historyRows.map(r => [new Date(r.timestamp).getTime(), r.value]));
    const predMap = new Map(predRows.map(r => [new Date(r.timestamp).getTime(), r.yhat]));

    return uniqueTimestamps.map(tsMillis => {
      const ts = new Date(tsMillis);
      const tsLabel = granularity === 'hourly'
        ? ts.toISOString().replace('T', ' ').slice(0, 16)
        : ts.toISOString().slice(0, 10);

      return {
        timestamp: ts.toISOString(),
        tsLabel,
        history: historyMap.has(tsMillis) ? historyMap.get(tsMillis) : null,
        forecast: predMap.has(tsMillis) ? predMap.get(tsMillis) : null,
      };
    });
  }, [historyRows, predRows, granularity]);

  return (
    <div style={{ height: 420, width: '100%', minHeight: 420, minWidth: 300 }}>
      <ResponsiveContainer width="100%" height={420}>
        <LineChart data={data} margin={{ top: 10, right: 30, bottom: 20, left: 10 }}>
          <XAxis 
            dataKey="tsLabel" 
            tick={{ fontSize: 11, fill: '#718096' }} 
            stroke="#cbd5e0"
            hide={false} 
            angle={0} 
            height={50} 
            interval="preserveStartEnd" 
          />
          <YAxis 
            tick={{ fontSize: 11, fill: '#718096' }} 
            stroke="#cbd5e0"
          />
          <Tooltip 
            formatter={(v) => v?.toFixed ? v.toFixed(3) : v} 
            labelFormatter={(l) => `Time: ${l}`}
            contentStyle={{
              backgroundColor: 'white',
              border: '1px solid #e2e8f0',
              borderRadius: 8,
              boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)'
            }}
          />
          <Legend 
            wrapperStyle={{ paddingTop: '10px' }}
            iconType="line"
          />
          <Line
            type="monotone"
            dataKey="history"
            name="Historical Data"
            stroke="#667eea"
            strokeWidth={2.5}
            dot={false}
            isAnimationActive={false}
            connectNulls={false}
          />
          <Line
            type="monotone"
            dataKey="forecast"
            name="AI Forecast"
            stroke="#48bb78"
            strokeWidth={2.5}
            strokeDasharray="8 4"
            dot={false}
            isAnimationActive={false}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}