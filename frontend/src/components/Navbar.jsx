import { useAuth } from '../context/AuthContext'

export default function Navbar({ onLoginClick }) {
  const { user, logout } = useAuth()

  return (
    <nav className="navbar">
      <h1>RhythmHub</h1>
      {user ? (
        <div className="row">
          <span>{user.username}</span>
          <span className="badge">{user.role}</span>
          <button onClick={logout}>Logout</button>
        </div>
      ) : (
        <button onClick={onLoginClick}>Login / Register</button>
      )}
    </nav>
  )
}