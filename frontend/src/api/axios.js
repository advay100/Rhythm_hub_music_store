import axios from 'axios'

const api = axios.create({ baseURL: 'http://127.0.0.1:8000' })

// Runs before every request: attach the token if we have one
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Turns any API error into one readable sentence
export function getErrorMessage(error) {
  const detail = error.response?.data?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) return detail[0].msg
  return 'Cannot reach the server. Is the backend running?'
}

export default api