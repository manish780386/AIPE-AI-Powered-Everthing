import { useState } from 'react'
import { NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import { useToast } from '../../context/ToastContext'
import './Sidebar.css'

const NAV = [
  { icon: '⊞',  label: 'Dashboard',    to: '/dashboard'  },
  { icon: '📄',  label: 'Resume AI',    to: '/resume'     },
  { icon: '💻',  label: 'Code AI',      to: '/code'       },
  { icon: '🎤',  label: 'Interview',    to: '/interview'  },
  { icon: '📅',  label: 'Study Plan',   to: '/study'      },
  { icon: '💳',  label: 'Upgrade',      to: '/pricing',   accent: true },
]

const BOTTOM = [
  { icon: '⚙',  label: 'Settings',    to: '/settings'   },
]

export default function Sidebar({ open, onClose }) {
  const { user, logout } = useAuth()
  const toast    = useToast()
  const navigate = useNavigate()

  const handleLogout = async () => {
    await logout()
    toast.success('Logged out successfully')
    navigate('/login')
  }

  const initials = user?.full_name
    ? user.full_name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0,2)
    : '??'

  return (
    <>
      <aside className={`sidebar ${open ? 'sidebar--open' : ''}`}>
        {/* Logo */}
        <NavLink to="/dashboard" className="sidebar__logo">
          <span className="sidebar__logo-star">✦</span>
          <span className="sidebar__logo-text">AIPE</span>
        </NavLink>

        {/* Plan badge */}
        <div className={`sidebar__plan sidebar__plan--${user?.plan || 'free'}`}>
          <span className="dot-pulse" style={{ background: user?.plan === 'pro' ? 'var(--amber)' : 'var(--teal)' }} />
          {user?.plan === 'pro' ? 'Pro Plan' : 'Free Plan'}
        </div>

        {/* Main nav */}
        <nav className="sidebar__nav">
          {NAV.map(item => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `sidebar__link ${isActive ? 'sidebar__link--active' : ''} ${item.accent ? 'sidebar__link--accent' : ''}`
              }
              onClick={onClose}
            >
              <span className="sidebar__link-icon">{item.icon}</span>
              <span className="sidebar__link-label">{item.label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="sidebar__divider" />

        {/* Bottom nav */}
        <nav className="sidebar__nav">
          {BOTTOM.map(item => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) => `sidebar__link ${isActive ? 'sidebar__link--active' : ''}`}
              onClick={onClose}
            >
              <span className="sidebar__link-icon">{item.icon}</span>
              <span className="sidebar__link-label">{item.label}</span>
            </NavLink>
          ))}
        </nav>

        {/* User card */}
        <div className="sidebar__user">
          <div className="sidebar__avatar">{initials}</div>
          <div className="sidebar__user-info">
            <div className="sidebar__user-name">{user?.full_name || 'User'}</div>
            <div className="sidebar__user-email">{user?.email}</div>
          </div>
          <button className="sidebar__logout" onClick={handleLogout} title="Logout">⏻</button>
        </div>
      </aside>

      {/* Mobile overlay */}
      {open && <div className="sidebar__overlay" onClick={onClose} />}
    </>
  )
}