import React, { useState } from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import './App.css'
import LoginPage from './pages/LoginPage'
import Dashboard from './pages/Dashboard'

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false)
  const [broker, setBroker] = useState<'kite' | 'robinhood' | null>(null)
  const [accessToken, setAccessToken] = useState<string | null>(null)

  const handleLogin = (brokerType: 'kite' | 'robinhood', token: string) => {
    setBroker(brokerType)
    setAccessToken(token)
    setIsAuthenticated(true)
  }

  const handleLogout = () => {
    setIsAuthenticated(false)
    setBroker(null)
    setAccessToken(null)
  }

  return (
    <BrowserRouter>
      <div className="app">
        <Routes>
          <Route
            path="/login"
            element={<LoginPage onLogin={handleLogin} />}
          />
          <Route
            path="/dashboard"
            element={isAuthenticated ? (
              <Dashboard
                broker={broker!}
                accessToken={accessToken!}
                onLogout={handleLogout}
              />
            ) : (
              <Navigate to="/login" replace />
            )}
          />
          <Route path="/" element={<Navigate to={isAuthenticated ? "/dashboard" : "/login"} replace />} />
        </Routes>
      </div>
    </BrowserRouter>
  )
}

export default App
