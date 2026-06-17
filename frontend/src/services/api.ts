import axios from 'axios';

const baseURL = import.meta.env.VITE_API_URL ?? import.meta.env.REACT_APP_API_URL ?? 'http://localhost:8000/api';

// Create custom axios instance
export const api = axios.create({
  baseURL,
});

// Request interceptor to automatically attach authorization token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle unauthorized access (logout)
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      // Redirect to login page only if not already there
      if (!window.location.pathname.includes('/login') && !window.location.pathname.includes('/register')) {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export type GenerateQueryRequest = {
  question: string;
  database_id: string;
  num_results: number;
  timeout_seconds: number;
  engine?: string;
  gemini_api_key?: string;
};

export type GenerateQueryResponse = {
  id: number;
  question: string;
  generated_sql: string;
  status: string;
  results: Array<Record<string, unknown>> | null;
  error_message?: string;
  metadata?: {
    execution_time_ms?: number;
    generation_time_ms?: number;
    num_rows?: number;
  };
};

export type ExecuteSQLRequest = {
  database_id: string;
  sql: string;
  num_results: number;
  timeout_seconds: number;
};

export type ExecuteSQLResponse = {
  results: Array<Record<string, unknown>>;
  execution_time_ms: number;
  num_rows: number;
};

export type DatabaseItem = {
  id: string;
  name: string;
  description?: string;
  schema_info?: any;
};

export type EvaluationMetrics = {
  exact_match_accuracy: number;
  execution_accuracy: number;
  success_rate: number;
  failure_rate: number;
  average_execution_latency_ms: number;
  average_generation_latency_ms: number;
  average_token_usage: number;
  total_queries_run: number;
  latency_trend: Array<{
    name: string;
    generation: number;
    execution: number;
    total: number;
  }>;
};

export async function generateQuery(payload: GenerateQueryRequest): Promise<GenerateQueryResponse> {
  const res = await api.post('/v1/queries', payload);
  return res.data;
}

export async function executeCustomSQL(payload: ExecuteSQLRequest): Promise<ExecuteSQLResponse> {
  const res = await api.post('/v1/queries/execute', payload);
  return res.data;
}

export async function fetchDatabases(): Promise<DatabaseItem[]> {
  const res = await api.get('/v1/databases');
  return res.data;
}

export async function fetchQueryHistory(): Promise<GenerateQueryResponse[]> {
  const res = await api.get('/v1/history');
  return res.data;
}

export async function fetchEvaluationMetrics(): Promise<EvaluationMetrics> {
  const res = await api.get('/v1/evaluation/metrics');
  return res.data;
}
