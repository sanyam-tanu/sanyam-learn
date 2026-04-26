import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000/api'

const api = axios.create({
  baseURL: API_BASE_URL,
})

export interface PortfolioValue {
  portfolio_value: number
  cash: number
  buying_power: number
}

export interface Holding {
  [key: string]: any
}

export interface PortfolioHoldings {
  broker: string
  total_holdings: number
  holdings: Holding[]
}

export const apiClient = {
  // Kite endpoints
  getKiteLoginUrl: async () => {
    const response = await api.get('/auth/kite/login-url')
    return response.data
  },

  getKiteHoldings: async () => {
    const response = await api.get<PortfolioHoldings>('/portfolio/kite/holdings')
    return response.data
  },

  getKitePortfolioValue: async () => {
    const response = await api.get<PortfolioValue>('/portfolio/kite/value')
    return response.data
  },

  // Robinhood endpoints
  getRobinhoodHoldings: async () => {
    const response = await api.get<PortfolioHoldings>('/portfolio/robinhood/holdings')
    return response.data
  },

  getRobinhoodPortfolioValue: async () => {
    const response = await api.get<PortfolioValue>('/portfolio/robinhood/value')
    return response.data
  },

  // Health check
  healthCheck: async () => {
    const response = await api.get('/auth/kite/login-url')
    return response.status === 200
  },
}

export default api
