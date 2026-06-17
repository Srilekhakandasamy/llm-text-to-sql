import React from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { Sparkles, Terminal, BarChart3, LogOut, User } from 'lucide-react';

export default function Navbar() {
  const navigate = useNavigate();
  const location = useLocation();
  
  // Retrieve current user info
  const userString = localStorage.getItem('user');
  const user = userString ? JSON.parse(userString) : { username: 'Guest' };

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    navigate('/login');
  };

  const isActive = (path: string) => location.pathname === path;

  return (
    <header className="bg-slate-900/40 backdrop-blur-md border-b border-slate-900 px-6 py-4 flex items-center justify-between shadow-lg">
      <div className="flex items-center gap-8">
        <Link to="/query" className="flex items-center gap-3 hover:opacity-90 transition-opacity">
          <div className="h-9 w-9 rounded-xl bg-gradient-to-tr from-indigo-600 to-violet-500 flex items-center justify-center shadow-md shadow-indigo-500/20">
            <Sparkles className="h-5 w-5 text-white" />
          </div>
          <div>
            <h1 className="text-lg font-bold tracking-tight bg-gradient-to-r from-slate-50 to-slate-200 bg-clip-text text-transparent">
              SQLGenius AI
            </h1>
            <span className="text-[10px] font-semibold text-indigo-400 tracking-wider uppercase">
              Capstone Research Dashboard
            </span>
          </div>
        </Link>

        {/* Navigation tabs */}
        <nav className="hidden sm:flex items-center gap-1.5">
          <Link
            to="/query"
            className={`flex items-center gap-1.5 text-xs font-semibold px-4 py-2 rounded-lg transition-colors ${
              isActive('/query')
                ? 'bg-indigo-950/30 border border-indigo-900/50 text-indigo-300'
                : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900/30 border border-transparent'
            }`}
          >
            <Terminal className="h-4 w-4" />
            <span>Query Builder</span>
          </Link>
          <Link
            to="/evaluation"
            className={`flex items-center gap-1.5 text-xs font-semibold px-4 py-2 rounded-lg transition-colors ${
              isActive('/evaluation')
                ? 'bg-indigo-950/30 border border-indigo-900/50 text-indigo-300'
                : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900/30 border border-transparent'
            }`}
          >
            <BarChart3 className="h-4 w-4" />
            <span>Model Evaluation</span>
          </Link>
        </nav>
      </div>

      {/* User profile & Actions */}
      <div className="flex items-center gap-4 text-xs">
        <div className="flex items-center gap-2 bg-slate-900/60 border border-slate-800 px-3 py-1.5 rounded-xl text-slate-300">
          <User className="h-3.5 w-3.5 text-indigo-400" />
          <span className="font-bold">{user.username}</span>
        </div>
        <button
          onClick={handleLogout}
          className="flex items-center gap-1.5 border border-slate-900 bg-slate-950/40 hover:bg-slate-900 hover:border-slate-800 text-slate-400 hover:text-rose-400 px-3 py-1.5 rounded-xl cursor-pointer transition-colors"
          title="Sign Out"
        >
          <LogOut className="h-3.5 w-3.5" />
          <span className="hidden md:inline font-semibold">Logout</span>
        </button>
      </div>
    </header>
  );
}
