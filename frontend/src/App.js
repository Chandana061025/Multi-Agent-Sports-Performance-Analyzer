import React, { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate, useNavigate } from 'react-router-dom';
import axios from 'axios';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import SinglePlayer from './pages/SinglePlayer';
import BulkUpload from './pages/BulkUpload';
import './App.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || 'http://127.0.0.1:5001';
const API = `${BACKEND_URL}/api`;

// Protected Route Component
const ProtectedRoute = ({ children, user }) => {
  if (!user) {
    return <Navigate to="/login" replace />;
  }
  return children;
};

function App() {
  const [user, setUser] = useState(null);
  const [sport, setSport] = useState('football');

  useEffect(() => {
    // Check if user is logged in (from localStorage)
    const savedUser = localStorage.getItem('user');
    const savedSport = localStorage.getItem('sport');

    try {
      if (savedUser && savedUser !== "undefined") {
        setUser(JSON.parse(savedUser));
      } else {
          setUser(null);
      }
    } catch (e) {
      console.error("Invalid user data in localStorage:", savedUser);
      localStorage.removeItem("user");
      setUser(null);
    }

    if (savedSport && savedSport !== "undefined") {
      setSport(savedSport);
    }

  }, []);

  const handleLogin = (userData, selectedSport) => {
    setUser(userData);
    setSport(selectedSport);
    localStorage.setItem('user', JSON.stringify(userData));
    localStorage.setItem('sport', selectedSport);
  };

  const handleLogout = async () => {
    try {
      await axios.post(`${API}/logout`);
    } catch (error) {
      console.error('Logout error:', error);
    }
    setUser(null);
    setSport('football');
    localStorage.removeItem('user');
    localStorage.removeItem('sport');
  };

  return (
    <BrowserRouter>
      <Routes>
        <Route 
          path="/login" 
          element={
            user ? 
            <Navigate to="/dashboard" replace /> : 
            <Login onLogin={handleLogin} />
          } 
        />
        <Route
          path="/dashboard"
          element={
            <ProtectedRoute user={user}>
              <Dashboard user={user} sport={sport} onLogout={handleLogout} />
            </ProtectedRoute>
          }
        />
        <Route
          path="/single-player"
          element={
            <ProtectedRoute user={user}>
              <SinglePlayer user={user} sport={sport} onLogout={handleLogout} />
            </ProtectedRoute>
          }
        />
        <Route
          path="/upload"
          element={
            <ProtectedRoute user={user}>
              <BulkUpload user={user} sport={sport} onLogout={handleLogout} />
            </ProtectedRoute>
          }
        />
        <Route path="/" element={<Navigate to="/login" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
