import React, { useState, useMemo } from 'react';
import { BarChart3, LineChart, Info } from 'lucide-react';

type Props = {
  results: Array<Record<string, unknown>>;
};

export default function AnalyticsChart({ results }: Props) {
  const [chartType, setChartType] = useState<'bar' | 'line'>('bar');
  const [hoveredIdx, setHoveredIdx] = useState<number | null>(null);

  // 1. Analyze results for suitable columns
  const chartData = useMemo(() => {
    if (!results || results.length === 0) return null;

    const firstRow = results[0];
    const keys = Object.keys(firstRow);

    // Identify numerical columns (metrics) and string columns (dimensions)
    const numericKeys: string[] = [];
    const labelKeys: string[] = [];

    keys.forEach((key) => {
      const val = firstRow[key];
      if (typeof val === 'number') {
        numericKeys.push(key);
      } else if (val !== null && val !== undefined) {
        // Check if string can be parsed as float, if so it might be numeric
        const num = parseFloat(String(val));
        if (!isNaN(num) && String(num) === String(val).trim()) {
          numericKeys.push(key);
        } else {
          labelKeys.push(key);
        }
      }
    });

    if (numericKeys.length === 0) return null;

    // Default label: first non-numeric key, or ID if nothing else
    const labelKey = labelKeys[0] || keys.find(k => k.toLowerCase() === 'id') || keys[0];
    // Default value: first numeric key
    const valKey = numericKeys[0];

    // Map results to chart items
    const data = results.map((row) => {
      const label = String(row[labelKey] ?? 'Unknown');
      const value = parseFloat(String(row[valKey] ?? 0));
      return { label, value };
    });

    return {
      labelKey,
      valKey,
      data,
    };
  }, [results]);

  if (!chartData || chartData.data.length === 0) {
    return (
      <div className="bg-slate-900/40 border border-slate-800/80 rounded-xl p-6 flex flex-col items-center justify-center text-center">
        <Info className="h-8 w-8 text-slate-500 mb-2" />
        <h4 className="text-slate-300 font-semibold text-sm">Visual Analytics Unavailable</h4>
        <p className="text-xs text-slate-500 max-w-sm mt-1">
          To display a chart, the query results must include at least one text column (e.g. name, city, date) and one numeric column (e.g. amount, price, total).
        </p>
      </div>
    );
  }

  const { labelKey, valKey, data } = chartData;

  // Find max value for scaling
  const maxValue = Math.max(...data.map((d) => d.value), 1) * 1.1; // Add 10% padding on top

  // Chart configuration
  const width = 600;
  const height = 280;
  const paddingLeft = 60;
  const paddingRight = 20;
  const paddingTop = 30;
  const paddingBottom = 50;

  const chartWidth = width - paddingLeft - paddingRight;
  const chartHeight = height - paddingTop - paddingBottom;

  // Calculate coordinates
  const points = data.map((item, idx) => {
    const x = paddingLeft + (idx / (data.length - 1 || 1)) * chartWidth;
    const y = paddingTop + chartHeight - (item.value / maxValue) * chartHeight;
    return { x, y, ...item };
  });

  return (
    <div className="bg-slate-900/40 border border-slate-800/80 rounded-xl p-5 shadow-lg">
      <div className="flex items-center justify-between mb-5">
        <div>
          <h4 className="text-slate-200 font-semibold text-sm capitalize">
            Visual Summary: {valKey.replace(/_/g, ' ')} by {labelKey.replace(/_/g, ' ')}
          </h4>
          <span className="text-[10px] text-slate-500 font-mono">
            Metric: {valKey} | Dimension: {labelKey}
          </span>
        </div>

        <div className="flex bg-slate-950 p-1 border border-slate-800 rounded-lg">
          <button
            type="button"
            onClick={() => setChartType('bar')}
            className={`p-1.5 rounded-md transition-colors ${
              chartType === 'bar' ? 'bg-indigo-600 text-white' : 'text-slate-400 hover:text-slate-200'
            }`}
            title="Bar Chart"
          >
            <BarChart3 className="h-4 w-4" />
          </button>
          <button
            type="button"
            onClick={() => setChartType('line')}
            className={`p-1.5 rounded-md transition-colors ${
              chartType === 'line' ? 'bg-indigo-600 text-white' : 'text-slate-400 hover:text-slate-200'
            }`}
            title="Line Chart"
          >
            <LineChart className="h-4 w-4" />
          </button>
        </div>
      </div>

      <div className="relative">
        <svg
          viewBox={`0 0 ${width} ${height}`}
          className="w-full h-auto overflow-visible select-none"
        >
          {/* Gradients */}
          <defs>
            <linearGradient id="barGradient" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#6366f1" />
              <stop offset="100%" stopColor="#4338ca" stopOpacity="0.4" />
            </linearGradient>
            <linearGradient id="lineAreaGradient" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#6366f1" stopOpacity="0.3" />
              <stop offset="100%" stopColor="#6366f1" stopOpacity="0.0" />
            </linearGradient>
          </defs>

          {/* Grid Lines */}
          {[0, 0.25, 0.5, 0.75, 1].map((pct, i) => {
            const y = paddingTop + chartHeight * pct;
            const val = (maxValue * (1 - pct)).toFixed(0);
            return (
              <g key={i} className="opacity-40">
                <line
                  x1={paddingLeft}
                  y1={y}
                  x2={width - paddingRight}
                  y2={y}
                  stroke="#334155"
                  strokeWidth="1"
                  strokeDasharray="4 4"
                />
                <text
                  x={paddingLeft - 8}
                  y={y + 4}
                  fill="#94a3b8"
                  fontSize="10"
                  textAnchor="end"
                  className="font-mono"
                >
                  {val}
                </text>
              </g>
            );
          })}

          {/* Bar Chart rendering */}
          {chartType === 'bar' &&
            data.map((item, idx) => {
              const barWidth = Math.min((chartWidth / data.length) * 0.65, 40);
              const barSpacing = chartWidth / data.length;
              const x = paddingLeft + idx * barSpacing + (barSpacing - barWidth) / 2;
              const barHeight = (item.value / maxValue) * chartHeight;
              const y = paddingTop + chartHeight - barHeight;

              const isHovered = hoveredIdx === idx;

              return (
                <g
                  key={idx}
                  onMouseEnter={() => setHoveredIdx(idx)}
                  onMouseLeave={() => setHoveredIdx(null)}
                  className="cursor-pointer"
                >
                  {/* Glowing hover card effect */}
                  {isHovered && (
                    <rect
                      x={x - 4}
                      y={y - 4}
                      width={barWidth + 8}
                      height={barHeight + 8}
                      rx="6"
                      fill="#6366f1"
                      fillOpacity="0.1"
                      className="transition-all duration-200"
                    />
                  )}
                  {/* Main Bar */}
                  <rect
                    x={x}
                    y={y}
                    width={barWidth}
                    height={barHeight}
                    rx="4"
                    fill="url(#barGradient)"
                    className="transition-all duration-300 ease-out hover:fill-indigo-400"
                  />
                  {/* Invisible broad hitbox for easier hovering */}
                  <rect
                    x={x - (barSpacing - barWidth) / 2}
                    y={paddingTop}
                    width={barSpacing}
                    height={chartHeight}
                    fill="transparent"
                  />
                </g>
              );
            })}

          {/* Line Chart Area path rendering */}
          {chartType === 'line' && data.length > 1 && (
            <>
              {/* Shaded area path */}
              <path
                d={`
                  M ${points[0].x} ${paddingTop + chartHeight}
                  L ${points.map((p) => `${p.x} ${p.y}`).join(' L ')}
                  L ${points[points.length - 1].x} ${paddingTop + chartHeight}
                  Z
                `}
                fill="url(#lineAreaGradient)"
              />
              {/* Smooth curve line path */}
              <path
                d={points.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p.x} ${p.y}`).join(' ')}
                fill="none"
                stroke="#6366f1"
                strokeWidth="3"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </>
          )}

          {/* Line Chart interactive nodes */}
          {chartType === 'line' &&
            points.map((p, idx) => {
              const isHovered = hoveredIdx === idx;
              return (
                <g
                  key={idx}
                  onMouseEnter={() => setHoveredIdx(idx)}
                  onMouseLeave={() => setHoveredIdx(null)}
                  className="cursor-pointer"
                >
                  {isHovered && (
                    <circle cx={p.x} cy={p.y} r="8" fill="#6366f1" fillOpacity="0.3" />
                  )}
                  <circle
                    cx={p.x}
                    cy={p.y}
                    r={isHovered ? '5' : '4'}
                    fill={isHovered ? '#818cf8' : '#1e1b4b'}
                    stroke="#6366f1"
                    strokeWidth="2"
                    className="transition-all duration-150"
                  />
                  {/* Hover hitbox */}
                  <circle cx={p.x} cy={p.y} r="20" fill="transparent" />
                </g>
              );
            })}

          {/* X Axis Labels */}
          {data.map((item, idx) => {
            const barSpacing = chartWidth / data.length;
            const x =
              chartType === 'bar'
                ? paddingLeft + idx * barSpacing + barSpacing / 2
                : paddingLeft + (idx / (data.length - 1 || 1)) * chartWidth;
            const y = paddingTop + chartHeight + 15;

            // Handle labels that are too long
            const labelText =
              item.label.length > 12 ? `${item.label.substring(0, 10)}...` : item.label;

            return (
              <g key={idx} className="opacity-75">
                <text
                  x={x}
                  y={y}
                  fill="#94a3b8"
                  fontSize="9"
                  textAnchor="middle"
                  transform={data.length > 8 ? `rotate(-25, ${x}, ${y})` : undefined}
                  className="font-sans font-medium"
                >
                  {labelText}
                </text>
              </g>
            );
          })}
        </svg>

        {/* Hover Tooltip Overlay */}
        {hoveredIdx !== null && data[hoveredIdx] && (
          <div
            className="absolute bg-slate-950/95 border border-indigo-500/30 text-white rounded-lg p-2.5 shadow-2xl text-xs font-mono z-20 pointer-events-none transition-opacity duration-150 animate-fadeIn"
            style={{
              left: `${
                (chartType === 'bar'
                  ? paddingLeft + hoveredIdx * (chartWidth / data.length) + chartWidth / data.length / 2
                  : points[hoveredIdx].x) /
                  width *
                  100
              }%`,
              top: `${(points[hoveredIdx].y - 50) / height * 100}%`,
              transform: 'translate(-50%, -100%)',
            }}
          >
            <div className="text-slate-400 text-[10px] mb-0.5">{data[hoveredIdx].label}</div>
            <div className="font-semibold text-indigo-300">
              {valKey}: <span className="text-slate-100">{data[hoveredIdx].value.toLocaleString()}</span>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
