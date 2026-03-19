import { useState } from 'react'
import { Link, useNavigate, useLocation } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import { useToast } from '../../context/ToastContext'
import './Auth.css'

export default function Login() {
  const [form,    setForm]    = useState({ email: '', password: '' })
  const [loading, setLoading] = useState(false)
  const [error,   setError]   = useState('')

  const { login }  = useAuth()
  const toast      = useToast()
  const navigate   = useNavigate()
  const location   = useLocation()
  const from       = location.state?.from?.pathname || '/dashboard'

  const handleSubmit = async e => {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      await login(form.email, form.password)
      toast.success('Welcome back!')
      navigate(from, { replace: true })
    } catch (err) {
      const msg = err.response?.data?.detail || 'Invalid email or password.'
      setError(msg)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-page">
      <div className="orb auth__orb1" style={{ width:500, height:500, background:'rgba(124,111,247,0.08)', top:-150, left:-80 }} />
      <div className="orb auth__orb2" style={{ width:350, height:350, background:'rgba(62,207,202,0.06)', bottom:-100, right:-60 }} />

      <Link to="/" className="auth__logo">
        <span style={{ color:'var(--purple)', fontSize:18 }}>✦</span>
        <span className="auth__logo-text">AIPE</span>
      </Link>

      <div className="auth-card fade-up">
        <h1 className="auth-card__title">Welcome back</h1>
        <p className="auth-card__sub">Sign in to your AIPE account</p>

        {error && <div className="auth-error">{error}</div>}

        <form onSubmit={handleSubmit} className="auth-form">
          <div className="auth-field">
            <label>Email address</label>
            <input
              type="email"
              value={form.email}
              onChange={e => setForm({...form, email: e.target.value})}
              placeholder="you@example.com"
              required
              autoFocus
            />
          </div>

          <div className="auth-field">
            <div className="auth-field__labelrow">
              <label>Password</label>
              <Link to="/forgot-password" className="auth-link">Forgot password?</Link>
            </div>
            <input
              type="password"
              value={form.password}
              onChange={e => setForm({...form, password: e.target.value})}
              placeholder="••••••••"
              required
            />
          </div>

          <button type="submit" className="btn btn-primary" style={{width:'100%', marginTop:8}} disabled={loading}>
            {loading ? <span className="spinner" /> : 'Sign In →'}
          </button>
        </form>

        <p className="auth-switch">
          Don't have an account? <Link to="/register" className="auth-link">Create one free</Link>
        </p>
      </div>
    </div>
  )
}