import React from 'react';
import { Link } from 'react-router-dom';

export default function Home() {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex items-center justify-center p-6">
      <div className="max-w-xl text-center">
        <h1 className="text-3xl font-bold">Text-to-SQL Query Generator</h1>
        <p className="mt-3 text-slate-300">
          Convert natural language into safe SQL, execute, and return results.
        </p>
        <div className="mt-6">
          <Link
            to="/query"
            className="inline-flex items-center justify-center rounded bg-indigo-600 hover:bg-indigo-500 px-5 py-2 font-semibold"
          >
            Start Query
          </Link>
        </div>
      </div>
    </div>
  );
}

