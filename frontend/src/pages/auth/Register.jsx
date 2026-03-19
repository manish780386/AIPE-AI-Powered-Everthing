import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import { useToast } from '../../context/ToastContext'
import './Auth.css'

export default function Register() {
  const [form,    setForm]    = useState({ full_name:'', email:'', password:'', password2:'' })
  const [loading, setLoading] = useState(false)
  const [errors,  setErrors]  = useState({})

  const { register } = useAuth()
  const toast        = useToast()
  const navigate     = useNavigate()

  const handleSubmit = async e => {
    e.preventDefault()
    setErrors({})
    if (form.password !== form.password2) {
      setErrors({ password2: 'Passwords do not match.' })
      return
    }
    setLoading(true)
    try {
      await register(form)
      toast.success('Account created! Welcome to AIPE 🎉')
      navigate('/dashboard')
    } catch (err) {
      const data = err.response?.data || {}
      if (typeof data === 'object') setErrors(data)
      else setErrors({ non_field: 'Registration failed. Please try again.' })
    } finally {
      setLoading(false)
    }
  }

  const field = (name, label, type='text', placeholder='') => (
    <div className="auth-field">
      <label>{label}</label>
      <input
        type={type}
        value={form[name]}
        onChange={e => setForm({...form, [name]: e.target.value})}
        placeholder={placeholder}
        required
      />
      {errors[name] && <span className="auth-field__error">{errors[name]}</span>}
    </div>
  )

  return (
    <div className="auth-page">
      <div className="orb" style={{ width:500, height:500, background:'rgba(124,111,247,0.08)', top:-120, right:-80, filter:'blur(100px)' }} />

      <Link to="/" className="auth__logo">
        <span style={{ color:'var(--purple)', fontSize:18 }}>✦</span>
        <span className="auth__logo-text">AIPE</span>
      </Link>

      <div className="auth-card fade-up">
        <h1 className="auth-card__title">Create your account</h1>
        <p className="auth-card__sub">Free forever. No credit card required.</p>

        {errors.non_field && <div className="auth-error">{errors.non_field}</div>}

        <form onSubmit={handleSubmit} className="auth-form">
          {field('full_name', 'Full name', 'text', 'Your Name')}
          {field('email',     'Email address', 'email', 'you@example.com')}

          <div className="auth-row">
            {field('password',  'Password',         'password', 'Min 8 characters')}
            {field('password2', 'Confirm password', 'password', '••••••••')}
          </div>

          <p className="auth-terms">
            By signing up you agree to our{' '}
            <Link to="/terms" className="auth-link">Terms</Link> and{' '}
            <Link to="/privacy" className="auth-link">Privacy Policy</Link>.
          </p>

          <button type="submit" className="btn btn-primary" style={{width:'100%', marginTop:4}} disabled={loading}>
            {loading ? <span className="spinner" /> : 'Create Account →'}
          </button>
        </form>

        <p className="auth-switch">
          Already have an account? <Link to="/login" className="auth-link">Sign in</Link>
        </p>
      </div>
    </div>
  )
}