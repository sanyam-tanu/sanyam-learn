import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { apiClient, PortfolioValue, PortfolioHoldings } from '../api/client'

interface DashboardProps {
  broker: 'kite' | 'robinhood'
  accessToken: string
  onLogout: () => void
}

const Dashboard: React.FC<DashboardProps> = ({ broker, accessToken, onLogout }) => {
  const [portfolioValue, setPortfolioValue] = useState<PortfolioValue | null>(null)
  const [holdings, setHoldings] = useState<PortfolioHoldings | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const navigate = useNavigate()

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true)
        setError(null)

        const valueData =
          broker === 'kite'
            ? await apiClient.getKitePortfolioValue()
            : await apiClient.getRobinhoodPortfolioValue()

        const holdingsData =
          broker === 'kite'
            ? await apiClient.getKiteHoldings()
            : await apiClient.getRobinhoodHoldings()

        setPortfolioValue(valueData)
        setHoldings(holdingsData)
      } catch (err) {
        setError(`Failed to fetch ${broker} portfolio data. Make sure credentials are configured.`)
        console.error(err)
      } finally {
        setLoading(false)
      }
    }

    fetchData()
  }, [broker])

  const handleLogout = () => {
    onLogout()
    navigate('/login')
  }

  if (loading) {
    return (
      <div className="container">
        <div className="header">
          <h1>Portfolio Health - {broker.toUpperCase()}</h1>
          <button onClick={handleLogout}>Logout</button>
        </div>
        <div className="loading">Loading portfolio data...</div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="container">
        <div className="header">
          <h1>Portfolio Health - {broker.toUpperCase()}</h1>
          <button onClick={handleLogout}>Logout</button>
        </div>
        <div className="error">{error}</div>
      </div>
    )
  }

  return (
    <div className="container">
      <div className="header">
        <h1>Portfolio Health - {broker.toUpperCase()}</h1>
        <button onClick={handleLogout}>Logout</button>
      </div>

      {portfolioValue && (
        <div className="portfolio-grid">
          <div className="card">
            <h3>Portfolio Value</h3>
            <div className="card-value">${portfolioValue.portfolio_value.toFixed(2)}</div>
          </div>
          <div className="card">
            <h3>Cash Available</h3>
            <div className="card-value">${portfolioValue.cash.toFixed(2)}</div>
          </div>
          <div className="card">
            <h3>Buying Power</h3>
            <div className="card-value">${portfolioValue.buying_power.toFixed(2)}</div>
          </div>
        </div>
      )}

      {holdings && (
        <div style={{ marginTop: '2rem' }}>
          <h2>Holdings ({holdings.total_holdings})</h2>
          {holdings.total_holdings > 0 ? (
            <table className="holdings-table">
              <thead>
                <tr>
                  <th>Symbol</th>
                  <th>Quantity</th>
                  <th>Price</th>
                  <th>Value</th>
                </tr>
              </thead>
              <tbody>
                {holdings.holdings.map((holding, index) => (
                  <tr key={index}>
                    <td>{holding.tradingsymbol || holding.symbol || 'N/A'}</td>
                    <td>{holding.quantity}</td>
                    <td>${holding.last_price || holding.price || 0}</td>
                    <td>${(holding.quantity * (holding.last_price || holding.price || 0)).toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p>No holdings found</p>
          )}
        </div>
      )}
    </div>
  )
}

export default Dashboard
