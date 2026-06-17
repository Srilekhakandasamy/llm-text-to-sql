import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import Home from './pages/Home';
import QueryBuilder from './pages/QueryBuilder';
import Login from './pages/Login';
import Register from './pages/Register';
import EvaluationDashboard from './pages/EvaluationDashboard';

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const token = localStorage.getItem('token');
  if (!token) {
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route 
        path="/query" 
        element={
          <ProtectedRoute>
            <QueryBuilder />
          </ProtectedRoute>
        } 
      />
      <Route 
        path="/evaluation" 
        element={
          <ProtectedRoute>
            <EvaluationDashboard />
          </ProtectedRoute>
        } 
      />
    </Routes>
  );
}

