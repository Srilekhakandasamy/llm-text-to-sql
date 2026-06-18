import React, { useState, useEffect } from 'react';
import {
  Play,
  Copy,
  Check,
  Sparkles,
  Database,
  Code,
  Edit3,
  History,
  ArrowRight,
  RefreshCw,
  Clock,
  Layers,
  CheckCircle2,
  XCircle,
  BarChart3,
  List
} from 'lucide-react';
import {
  generateQuery,
  executeCustomSQL,
  fetchDatabases,
  fetchQueryHistory,
  DatabaseItem
} from '../services/api';
import ResultsDisplay from '../components/ResultsDisplay';
import ErrorAlert from '../components/ErrorAlert';
import SchemaExplorer from '../components/SchemaExplorer';
import SettingsPanel, { SettingsState } from '../components/SettingsPanel';
import AnalyticsChart from '../components/AnalyticsChart';
import Navbar from '../components/Navbar';

// Syntax highlighter for SQL keywords
const highlightSQL = (sql: string): string => {
  if (!sql) return '';
  // Escape HTML tags to prevent security issues
  let escaped = sql
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');

  const keywords = /\b(SELECT|FROM|WHERE|JOIN|LEFT\s+JOIN|RIGHT\s+JOIN|INNER\s+JOIN|ON|GROUP\s+BY|ORDER\s+BY|HAVING|LIMIT|OFFSET|AND|OR|NOT|AS|IN|SUM|AVG|COUNT|MAX|MIN|ON\s+CONFLICT|DO\s+NOTHING)\b/gi;
  return escaped.replace(keywords, '<span class="text-indigo-400 font-semibold">$1</span>');
};

type QueryHistoryItem = {
  timestamp: string;
  question: string;
  sql: string;
  database: string;
  status: 'success' | 'error';
  results?: any[];
};

export default function QueryBuilder() {
  // Databases state
  const [databases, setDatabases] = useState<DatabaseItem[]>([]);
  const [selectedDbId, setSelectedDbId] = useState<string>('customers_db');
  const [dbLoading, setDbLoading] = useState(true);

  // Settings state
  const [settings, setSettings] = useState<SettingsState>({
    engine: 'mock',
    geminiApiKey: '',
    maxRows: 10,
    timeoutSeconds: 30,
    temperature: 0.1,
  });

  // Query generation state
  const [question, setQuestion] = useState('Top 10 customers by total spending');
  const [sqlQuery, setSqlQuery] = useState('');
  const [isEditingSql, setIsEditingSql] = useState(false);
  const [loading, setLoading] = useState(false);
  const [executing, setExecuting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Results & Metrics state
  const [results, setResults] = useState<any[] | null>(null);
  const [generationTime, setGenerationTime] = useState<number | null>(null);
  const [executionTime, setExecutionTime] = useState<number | null>(null);
  const [copied, setCopied] = useState(false);
  const [activeTab, setActiveTab] = useState<'table' | 'chart'>('table');

  // Client-side history log
  const [history, setHistory] = useState<QueryHistoryItem[]>([]);

  // Load databases and query history on mount
  useEffect(() => {
    async function loadInitialData() {
      try {
        setDbLoading(true);
        const data = await fetchDatabases();
        setDatabases(data);
        if (data.length > 0) {
          setSelectedDbId(data[0].id);
        }

        // Fetch history
        try {
          const historyData = await fetchQueryHistory();
          const mappedHistory: QueryHistoryItem[] = historyData.map(q => ({
            timestamp: q.metadata?.execution_time_ms ? `${q.metadata.execution_time_ms}ms` : 'Recent',
            question: q.question,
            sql: q.generated_sql,
            database: q.metadata?.num_rows ? `Rows: ${q.metadata.num_rows}` : 'Result',
            status: q.status === 'success' ? 'success' : 'error',
            results: q.results || undefined
          }));
          setHistory(mappedHistory);
        } catch (hErr) {
          console.error('Failed to fetch history:', hErr);
        }
      } catch (err) {
        console.error('Failed to fetch databases:', err);
        setError('Could not connect to backend database service. Ensure backend is running.');
      } finally {
        setDbLoading(false);
      }
    }
    loadInitialData();
  }, []);

  // Update default question when database changes
  useEffect(() => {
    if (selectedDbId.includes('customer')) {
      setQuestion('Top 10 customers by total spending');
    } else if (selectedDbId.includes('library')) {
      setQuestion('List all books available in the library');
    } else if (selectedDbId.includes('hr')) {
      setQuestion('Show average salary of staff per department');
    } else {
      setQuestion('Total quantity sold per product');
    }
    setSqlQuery('');
    setResults(null);
    setGenerationTime(null);
    setExecutionTime(null);
    setError(null);
  }, [selectedDbId]);

  // Selected database object
  const activeDb = databases.find((db) => db.id === selectedDbId);

  // Suggested questions based on selected database
  const getSuggestions = () => {
    if (selectedDbId.includes('customer')) {
      return [
        'Top 10 customers by total spending',
        'Top 3 customers by spending',
        'Show customers in Boston',
        'Show customers in New York',
        'List orders placed in May 2026',
      ];
    } else if (selectedDbId.includes('library')) {
      return [
        'List all books available in the library',
        'Show active loans',
        'Who borrowed the book "The Great Gatsby"?',
        'Most popular book genres',
        'Members who joined in 2026',
      ];
    } else if (selectedDbId.includes('hr')) {
      return [
        'Show average salary of staff per department',
        'List staff hired in 2026',
        'Show departments located in New York',
        'Projects with a budget greater than 100000',
        'List staff along with their department name',
      ];
    } else {
      return [
        'List all products',
        'Products cheaper than 100 dollars',
        'Total quantity sold per product',
        'Orders placed on May 5th',
      ];
    }
  };

  // Run full Text-to-SQL generation and execution
  const onGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (loading) return;

    setLoading(true);
    setError(null);
    setResults(null);
    setSqlQuery('');
    setGenerationTime(null);
    setExecutionTime(null);

    try {
      const res = await generateQuery({
        question,
        database_id: selectedDbId,
        num_results: settings.maxRows,
        timeout_seconds: settings.timeoutSeconds,
        engine: settings.engine,
        gemini_api_key: settings.geminiApiKey,
      });

      setSqlQuery(res.generated_sql);
      setResults(res.results);
      if (res.metadata) {
        setGenerationTime(res.metadata.generation_time_ms ?? null);
        setExecutionTime(res.metadata.execution_time_ms ?? null);
      }
      setIsEditingSql(false);

      // Add to history
      const newHistoryItem: QueryHistoryItem = {
        timestamp: new Date().toLocaleTimeString(),
        question,
        sql: res.generated_sql,
        database: selectedDbId,
        status: res.status === 'success' ? 'success' : 'error',
        results: res.results,
      };
      setHistory((prev) => [newHistoryItem, ...prev].slice(0, 10)); // keep last 10

      // Auto toggle to chart if numerical data exists
      if (res.results && res.results.length > 0) {
        const hasNumbers = Object.values(res.results[0]).some(val => typeof val === 'number');
        if (hasNumbers) {
          setActiveTab('chart');
        } else {
          setActiveTab('table');
        }
      }

    } catch (err: any) {
      const errMsg = err.response?.data?.detail || err.message || String(err);
      setError(errMsg);

      // Log failed item in history
      const failedHistoryItem: QueryHistoryItem = {
        timestamp: new Date().toLocaleTimeString(),
        question,
        sql: '',
        database: selectedDbId,
        status: 'error',
      };
      setHistory((prev) => [failedHistoryItem, ...prev]);
    } finally {
      setLoading(false);
    }
  };

  // Run user-modified SQL statement directly
  const onExecuteSql = async () => {
    if (!sqlQuery || executing) return;

    setExecuting(true);
    setError(null);
    setResults(null);
    setExecutionTime(null);

    try {
      const res = await executeCustomSQL({
        database_id: selectedDbId,
        sql: sqlQuery,
        num_results: settings.maxRows,
        timeout_seconds: settings.timeoutSeconds,
      });

      setResults(res.results);
      setExecutionTime(res.execution_time_ms);
      setIsEditingSql(false);

      // Update history matching the SQL change
      const newHistoryItem: QueryHistoryItem = {
        timestamp: new Date().toLocaleTimeString(),
        question: `Custom: ${sqlQuery.substring(0, 30)}...`,
        sql: sqlQuery,
        database: selectedDbId,
        status: 'success',
        results: res.results,
      };
      setHistory((prev) => [newHistoryItem, ...prev].slice(0, 10));

    } catch (err: any) {
      const errMsg = err.response?.data?.detail || err.message || String(err);
      setError(`SQL Execution Error: ${errMsg}`);
    } finally {
      setExecuting(false);
    }
  };

  const copyToClipboard = () => {
    navigator.clipboard.writeText(sqlQuery);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const loadHistoryItem = (item: QueryHistoryItem) => {
    setQuestion(item.question.startsWith('Custom:') ? '' : item.question);
    setSqlQuery(item.sql);
    setResults(item.results ?? null);
    setSelectedDbId(item.database);
    setIsEditingSql(false);
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans">
      <Navbar />

      {/* Main layout */}
      <div className="flex-1 grid grid-cols-1 lg:grid-cols-12 gap-6 p-6 max-w-[1600px] mx-full w-full">

        {/* LEFT COLUMN: Sidebar controls (span 4) */}
        <aside className="lg:col-span-4 space-y-6 flex flex-col">

          {/* Database Selector Card */}
          <div className="bg-slate-900/50 backdrop-blur-md border border-slate-800/80 rounded-xl p-4 shadow-xl">
            <label className="text-xs font-bold text-slate-400 uppercase tracking-wider block mb-2">
              Select Dataset
            </label>
            <div className="relative">
              {dbLoading ? (
                <div className="h-10 bg-slate-950 border border-slate-800 rounded-lg animate-pulse" />
              ) : (
                <select
                  value={selectedDbId}
                  onChange={(e) => setSelectedDbId(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2.5 text-xs text-slate-100 font-semibold focus:outline-none focus:border-indigo-500"
                >
                  {databases.map((db) => (
                    <option key={db.id} value={db.id}>
                      📁 {db.name} ({db.id})
                    </option>
                  ))}
                </select>
              )}
            </div>
          </div>

          {/* Database Schema Explorer */}
          <SchemaExplorer
            dbId={selectedDbId}
            dbName={activeDb?.name || ''}
            dbDescription={activeDb?.description}
            schemaInfo={activeDb?.schema_info}
          />

          {/* Inference Settings */}
          <SettingsPanel
            settings={settings}
            onChange={setSettings}
          />
        </aside>

        {/* RIGHT COLUMN: Query Builder & Results (span 8) */}
        <main className="lg:col-span-8 space-y-6 flex flex-col">

          {/* Query Formulation Card */}
          <div className="bg-slate-900/50 backdrop-blur-md border border-slate-800/80 rounded-xl p-5 shadow-xl">
            <h3 className="font-semibold text-slate-100 text-sm tracking-wide uppercase flex items-center gap-2 mb-3">
              <Sparkles className="h-4.5 w-4.5 text-indigo-400" />
              Ask your database
            </h3>

            <form onSubmit={onGenerate} className="space-y-4">
              <div className="relative">
                <textarea
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                  placeholder="Ask a question about the active schema..."
                  className="w-full bg-slate-950/70 border border-slate-800 rounded-lg p-3.5 pr-20 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 min-h-[90px] resize-none"
                  required
                />
                <button
                  type="submit"
                  disabled={loading || dbLoading}
                  className="absolute right-3.5 bottom-3.5 bg-indigo-600 hover:bg-indigo-500 active:bg-indigo-700 text-white rounded-lg px-4 py-2 text-xs font-semibold shadow-md flex items-center gap-1.5 disabled:opacity-50 transition-all hover:scale-[1.02] cursor-pointer"
                >
                  {loading ? (
                    <>
                      <RefreshCw className="h-3.5 w-3.5 animate-spin" />
                      <span>Generating...</span>
                    </>
                  ) : (
                    <>
                      <Sparkles className="h-3.5 w-3.5" />
                      <span>Translate</span>
                    </>
                  )}
                </button>
              </div>

              {/* Suggestion Chips */}
              <div>
                <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider block mb-2">
                  Suggestions (click to run)
                </span>
                <div className="flex flex-wrap gap-2">
                  {getSuggestions().map((sug, i) => (
                    <button
                      key={i}
                      type="button"
                      onClick={() => setQuestion(sug)}
                      className="text-xs bg-slate-900 border border-slate-800 hover:border-slate-700 hover:bg-slate-850 px-3 py-1.5 rounded-full text-slate-300 transition-colors"
                    >
                      {sug}
                    </button>
                  ))}
                </div>
              </div>
            </form>
          </div>

          {/* Generated SQL & Editor Section */}
          {sqlQuery && (
            <div className="bg-slate-900/50 backdrop-blur-md border border-slate-800/80 rounded-xl p-5 shadow-xl space-y-4">
              <div className="flex items-center justify-between border-b border-slate-850 pb-3">
                <div className="flex items-center gap-2">
                  <Code className="h-5 w-5 text-indigo-400" />
                  <h4 className="font-semibold text-slate-200 text-sm">
                    Generated SQL Query
                  </h4>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => setIsEditingSql(!isEditingSql)}
                    className={`flex items-center gap-1 text-xs border rounded-lg px-2.5 py-1.5 transition-colors cursor-pointer ${isEditingSql
                      ? 'bg-amber-950/20 border-amber-800/60 text-amber-300'
                      : 'border-slate-800 text-slate-400 hover:text-slate-200'
                      }`}
                  >
                    <Edit3 className="h-3.5 w-3.5" />
                    <span>{isEditingSql ? 'Lock Editor' : 'Modify SQL'}</span>
                  </button>

                  <button
                    type="button"
                    onClick={copyToClipboard}
                    className="border border-slate-800 hover:bg-slate-850 text-slate-400 hover:text-slate-200 rounded-lg p-1.5 transition-colors"
                    title="Copy SQL to Clipboard"
                  >
                    {copied ? <Check className="h-4 w-4 text-emerald-400" /> : <Copy className="h-4 w-4" />}
                  </button>
                </div>
              </div>

              {/* Editable area */}
              {isEditingSql ? (
                <div className="space-y-3">
                  <textarea
                    value={sqlQuery}
                    onChange={(e) => setSqlQuery(e.target.value)}
                    className="w-full bg-slate-950 border border-amber-900/50 rounded-lg p-3 text-xs text-slate-100 font-mono focus:outline-none focus:border-amber-600 min-h-[100px] resize-y"
                  />
                  <div className="flex justify-between items-center bg-amber-950/10 border border-amber-900/30 rounded-lg p-2.5 text-[10px] text-amber-400">
                    <span>⚠️ Double-check syntax constraints. Valid SELECT statements only.</span>
                    <button
                      type="button"
                      onClick={onExecuteSql}
                      disabled={executing}
                      className="bg-amber-600 hover:bg-amber-500 active:bg-amber-700 text-slate-950 rounded px-3 py-1 font-bold flex items-center gap-1.5 disabled:opacity-50"
                    >
                      {executing ? (
                        <RefreshCw className="h-3 w-3 animate-spin" />
                      ) : (
                        <Play className="h-3 w-3 fill-slate-950" />
                      )}
                      <span>Execute Custom SQL</span>
                    </button>
                  </div>
                </div>
              ) : (
                <div className="bg-slate-950/80 rounded-lg p-4 border border-slate-850 overflow-auto max-h-[180px]">
                  <pre
                    className="text-xs font-mono text-slate-300 whitespace-pre-wrap leading-relaxed"
                    dangerouslySetInnerHTML={{ __html: highlightSQL(sqlQuery) }}
                  />
                </div>
              )}

              {/* Execution Performance Metrics */}
              {(generationTime !== null || executionTime !== null || results !== null) && (
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 bg-slate-950/50 p-3 rounded-lg border border-slate-850/60">
                  <div className="text-center">
                    <span className="text-[9px] text-slate-500 uppercase tracking-wider block">Query Status</span>
                    <span className="text-xs font-semibold text-emerald-400 flex items-center justify-center gap-1 mt-0.5">
                      <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
                      Executed
                    </span>
                  </div>
                  <div className="text-center border-l border-slate-850">
                    <span className="text-[9px] text-slate-500 uppercase tracking-wider block">Translation</span>
                    <span className="text-xs font-semibold text-slate-200 block mt-0.5">
                      {generationTime !== null ? `${generationTime} ms` : 'N/A'}
                    </span>
                  </div>
                  <div className="text-center border-l border-slate-850">
                    <span className="text-[9px] text-slate-500 uppercase tracking-wider block">DB Execution</span>
                    <span className="text-xs font-semibold text-slate-200 block mt-0.5">
                      {executionTime !== null ? `${executionTime} ms` : 'N/A'}
                    </span>
                  </div>
                  <div className="text-center border-l border-slate-850">
                    <span className="text-[9px] text-slate-500 uppercase tracking-wider block">Rows Returned</span>
                    <span className="text-xs font-semibold text-indigo-400 block mt-0.5">
                      {results !== null ? results.length : '0'}
                    </span>
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Errors, if any */}
          {error && <ErrorAlert message={error} />}

          {/* Results Workspace Tabs */}
          {results && (
            <div className="space-y-4">
              <div className="flex border-b border-slate-900">
                <button
                  type="button"
                  onClick={() => setActiveTab('table')}
                  className={`flex items-center gap-1.5 px-4 py-2 border-b-2 text-xs font-medium transition-colors ${activeTab === 'table'
                    ? 'border-indigo-500 text-indigo-400'
                    : 'border-transparent text-slate-400 hover:text-slate-200'
                    }`}
                >
                  <List className="h-4 w-4" />
                  <span>Results Table</span>
                </button>
                <button
                  type="button"
                  onClick={() => setActiveTab('chart')}
                  className={`flex items-center gap-1.5 px-4 py-2 border-b-2 text-xs font-medium transition-colors ${activeTab === 'chart'
                    ? 'border-indigo-500 text-indigo-400'
                    : 'border-transparent text-slate-400 hover:text-slate-200'
                    }`}
                >
                  <BarChart3 className="h-4 w-4" />
                  <span>Analytics Chart</span>
                </button>
              </div>

              <div className="transition-all duration-300">
                {activeTab === 'table' ? (
                  <ResultsDisplay response={{ generated_sql: sqlQuery, results, metadata: { num_rows: results.length } }} />
                ) : (
                  <AnalyticsChart results={results} />
                )}
              </div>
            </div>
          )}

          {/* Query Session History Card */}
          {history.length > 0 && (
            <div className="bg-slate-900/50 backdrop-blur-md border border-slate-800/80 rounded-xl p-5 shadow-xl">
              <h4 className="font-semibold text-slate-200 text-sm tracking-wide uppercase flex items-center gap-2 mb-3">
                <History className="h-4.5 w-4.5 text-indigo-400" />
                Session Query History
              </h4>
              <div className="space-y-2 max-h-[180px] overflow-y-auto pr-1 custom-scrollbar">
                {history.map((item, idx) => (
                  <div
                    key={idx}
                    className="flex flex-col sm:flex-row sm:items-center justify-between border border-slate-850 hover:border-slate-800 p-2.5 rounded-lg text-xs bg-slate-950/30 hover:bg-slate-950/70 transition-all gap-2"
                  >
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2">
                        {item.status === 'success' ? (
                          <span className="w-1.5 h-1.5 rounded-full bg-emerald-400" />
                        ) : (
                          <span className="w-1.5 h-1.5 rounded-full bg-rose-500" />
                        )}
                        <span className="text-[10px] text-slate-500 font-mono">{item.timestamp}</span>
                        <span className="text-[10px] uppercase font-bold text-slate-400 bg-slate-900 px-1.5 rounded">
                          {item.database.replace('_db', '')}
                        </span>
                      </div>
                      <p className="text-slate-300 font-medium truncate mt-1">
                        {item.question || <span className="italic text-slate-500">Custom SQL query</span>}
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => loadHistoryItem(item)}
                      className="text-indigo-400 hover:text-indigo-300 flex items-center gap-0.5 text-[11px] self-end sm:self-auto hover:underline"
                    >
                      <span>Load Session</span>
                      <ArrowRight className="h-3 w-3" />
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}

        </main>
      </div>
    </div>
  );
}
