import { useState } from 'react'
import { Outlet, useLocation } from 'react-router-dom'
import Sidebar from './Sidebar.jsx'
import './AppLayout.css'

const TITLES = {
  '/dashboard': 'Dashboard',
  '/resume':    'Resume Analyzer',
  '/code':      'Code Analyzer',
  '/interview': 'Interview Coach',
  '/study':     'Study Planner',
  '/pricing':   'Upgrade Plan',
  '/settings':  'Settings',
}

export default function AppLayout() {
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const location = useLocation()
  const title = Object.entries(TITLES).find(([k]) => location.pathname.startsWith(k))?.[1] || 'AIPE'

  return (
    <div className="app-layout">
      <Sidebar open={sidebarOpen} onClose={() => setSidebarOpen(false)} />

      <div className="app-layout__main">
        {/* Topbar */}
        <header className="topbar">
          <button className="topbar__menu" onClick={() => setSidebarOpen(true)}>☰</button>
          <h1 className="topbar__title">{title}</h1>
          <div className="topbar__right">
            <span className="topbar__version">v1.0</span>
          </div>
        </header>

        {/* Page content */}
        <div className="app-layout__content">
          <Outlet />
        </div>
      </div>
    </div>
  )
}