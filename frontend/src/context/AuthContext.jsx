import { createContext, useContext, useState } from 'react'
import { jwtDecode } from 'jwt-decode'
import api from '../api/axios'

const AuthContext = createContext(null)

// Token -> { username, role }, or null if missing, broken or expired
function readUser(token) {
  if (!token) return null
  try {
    const data = jwtDecode(token)
    if (data.exp * 1000 < Date.now()) return null
    return { username: data.sub, role: data.role }
  } catch {
    return null
  }
}

export function AuthProvider({ children }) {
  // On page load, read the saved token so a refresh keeps you logged in
  const [user, setUser] = useState(() => readUser(localStorage.getItem('token')))

  async function login(username, password) {
    const response = await api.post('/login', { username, password })
    const token = response.data.access_token
    localStorage.setItem('token', token)
    setUser(readUser(token))
  }

  async function register(username, password) {
    await api.post('/register', { username, password })
    await login(username, password)
  }

  function logout() {
    localStorage.removeItem('token')
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

// Any component can call useAuth() to get the user and these functions
export function useAuth() {
  return useContext(AuthContext)
}