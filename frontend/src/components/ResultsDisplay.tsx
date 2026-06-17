import React from 'react';

type Props = {
  response: {
    generated_sql: string;
    results: Array<Record<string, unknown>>;
    metadata?: {
      execution_time_ms?: number;
      generation_time_ms?: number;
      num_rows?: number;
    };
  };
};

export default function ResultsDisplay({ response }: Props) {
  const columns = response.results.length ? Object.keys(response.results[0]) : [];

  return (
    <div className="mt-6">
      <div className="rounded bg-slate-900 border border-slate-800 p-4">
        <div className="text-sm text-slate-300">Generated SQL</div>
        <pre className="mt-2 whitespace-pre-wrap text-slate-100 text-sm">
          {response.generated_sql}
        </pre>
      </div>

      <div className="mt-4 text-sm text-slate-300">
        {response.metadata?.generation_time_ms != null && (
          <span className="mr-4">Generation: {response.metadata.generation_time_ms}ms</span>
        )}
        {response.metadata?.execution_time_ms != null && (
          <span className="mr-4">Execution: {response.metadata.execution_time_ms}ms</span>
        )}
        {response.metadata?.num_rows != null && <span>Rows: {response.metadata.num_rows}</span>}
      </div>

      <div className="mt-4 overflow-auto rounded border border-slate-800">
        {response.results.length === 0 ? (
          <div className="p-4 text-slate-400">No rows returned.</div>
        ) : (
          <table className="min-w-full text-sm">
            <thead className="bg-slate-950">
              <tr>
                {columns.map((c) => (
                  <th key={c} className="text-left p-3 text-slate-300 border-b border-slate-800">
                    {c}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {response.results.map((row, idx) => (
                <tr key={idx} className="even:bg-slate-900">
                  {columns.map((c) => (
                    <td key={c} className="p-3 border-b border-slate-800 text-slate-100">
                      {String(row[c] ?? '')}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}

