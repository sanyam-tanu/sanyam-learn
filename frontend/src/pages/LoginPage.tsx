import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { apiClient } from '../api/client'

interface LoginPageProps {
  onLogin: (broker: 'kite' | 'robinhood', token: string) => void
}

const LoginPage: React.FC<LoginPageProps> = ({ onLogin }) => {
  const [selectedBroker, setSelectedBroker] = useState<'kite' | 'robinhood' | null>(null)
  const [robinhoodUsername, setRobinhoodUsername] = useState('')
  const [robinhoodPassword, setRobinhoodPassword] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const navigate = useNavigate()

  const handleKiteLogin = async () => {
    try {
      setLoading(true)
      setError(null)

      const response = await apiClient.getKiteLoginUrl()

      // Open Kite login URL in new window/tab
      const loginUrl = response.login_url
      const width = 600
      const height = 600
      const left = window.screenX + (window.outerWidth - width) / 2
      const top = window.screenY + (window.outerHeight - height) / 2

      window.open(
        loginUrl,
        'KiteLogin',
        `width=${width},height=${height},left=${left},top=${top}`
      )

      // In a real app, you'd handle the callback and token exchange here
      // For now, prompt user to paste access token
      const token = prompt(
        'After logging in, copy the access_token from the page and paste it here:'
      )

      if (token) {
        onLogin('kite', token)
        navigate('/dashboard')
      }
    } catch (err) {
      setError('Failed to initiate Kite login. Make sure the backend is running.')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleRobinhoodLogin = async () => {
    try {
      setLoading(true)
      setError(null)

      if (!robinhoodUsername || !robinhoodPassword) {
        setError('Please enter both username and password')
        return
      }

      // TODO: Implement actual Robinhood login flow
      // For now, just pass to dashboard
      onLogin('robinhood', robinhoodUsername)
      navigate('/dashboard')
    } catch (err) {
      setError('Failed to login to Robinhood')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="container" style={{ maxWidth: '500px', margin: '0 auto' }}>
      <h1>Portfolio Health Analysis</h1>
      <p>Select a broker to get started:</p>

      {error && <div className="error">{error}</div>}

      <div style={{ marginTop: '2rem' }}>
        <div style={{ marginBottom: '2rem' }}>
          <h2>Kite (Zerodha)</h2>
          <p>Connect to your Zerodha account for portfolio analysis in India</p>
          <button
            onClick={handleKiteLogin}
            disabled={loading}
            style={{ padding: '1rem 2rem', fontSize: '1.1em' }}
          >
            {loading ? 'Connecting...' : 'Login with Kite'}
          </button>
        </div>

        <div style={{ borderTop: '1px solid #ddd', paddingTop: '2rem' }}>
          <h2>Robinhood</h2>
          <p>Connect to your Robinhood account for US stock analysis</p>
          <input
            type="text"
            placeholder="Username"
            value={robinhoodUsername}
            onChange={(e) => setRobinhoodUsername(e.target.value)}
            style={{ display: 'block', width: '100%', padding: '0.5rem', marginBottom: '1rem' }}
          />
          <input
            type="password"
            placeholder="Password"
            value={robinhoodPassword}
            onChange={(e) => setRobinhoodPassword(e.target.value)}
            style={{ display: 'block', width: '100%', padding: '0.5rem', marginBottom: '1rem' }}
          />
          <button
            onClick={handleRobinhoodLogin}
            disabled={loading}
            style={{ padding: '1rem 2rem', fontSize: '1.1em' }}
          >
            {loading ? 'Connecting...' : 'Login with Robinhood'}
          </button>
        </div>
      </div>
    </div>
  )
}

export default LoginPage
