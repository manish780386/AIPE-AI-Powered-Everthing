import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import { authAPI } from '../../api'
import './Dashboard.css'

const QUICK = [
  { icon:'📄', label:'Analyze Resume',  to:'/resume',    color:'purple' },
  { icon:'💻', label:'Review Code',     to:'/code',      color:'teal'   },
  { icon:'🎤', label:'Start Interview', to:'/interview', color:'coral'  },
  { icon:'📅', label:'Plan Study',      to:'/study',     color:'amber'  },
]

export default function Dashboard() {
  const { user }            = useAuth()
  const [stats, setStats]   = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    authAPI.dashboardStats()
      .then(r => setStats(r.data))
      .catch(() => setStats(null))
      .finally(() => setLoading(false))
  }, [])

  const greet = () => {
    const h = new Date().getHours()
    if (h < 12) return 'Good morning'
    if (h < 18) return 'Good afternoon'
    return 'Good evening'
  }

  const name = user?.full_name?.split(' ')[0] || 'there'

  return (
    <div className="dash fade-up">
      {/* Header */}
      <div className="dash__head">
        <div>
          <h2 className="dash__greeting">{greet()}, {name} 👋</h2>
          <p className="dash__sub">Here's your AI activity overview</p>
        </div>
        <Link to="/pricing" className="btn btn-ghost btn-sm">
          {user?.plan === 'pro' ? '⭐ Pro Plan' : '↑ Upgrade to Pro'}
        </Link>
      </div>

      {/* Stat cards */}
      {loading ? (
        <div className="spinner-page" />
      ) : (
        <>
          <div className="dash__stats">
            {[
              { label:'Resume Score',  val: stats?.resume_score  || 0,  unit:'/100', color:'purple', icon:'📄' },
              { label:'Study Hours',   val: stats?.study_hours   || 0,  unit:' hrs', color:'teal',   icon:'📅' },
              { label:'Interviews',    val: stats?.interviews    || 0,  unit:' done',color:'coral',  icon:'🎤' },
              { label:'Code Quality',  val: stats?.code_quality  || 0,  unit:'%',    color:'amber',  icon:'💻' },
            ].map(s => (
              <div key={s.label} className={`stat-card stat-card--${s.color}`}>
                <div className="stat-card__top">
                  <span className="stat-card__icon">{s.icon}</span>
                  <span className="stat-card__label">{s.label}</span>
                </div>
                <div className="stat-card__val-row">
                  <span className={`stat-card__val stat-card__val--${s.color}`}>{s.val}</span>
                  <span className="stat-card__unit">{s.unit}</span>
                </div>
              </div>
            ))}
          </div>

          {/* Mid grid */}
          <div className="dash__mid">
            {/* Quick actions */}
            <div className="card dash__panel">
              <h3 className="dash__panel-title">Quick Actions</h3>
              <div className="dash__actions">
                {QUICK.map(q => (
                  <Link key={q.to} to={q.to} className={`dash__action dash__action--${q.color}`}>
                    <span className="dash__action-icon">{q.icon}</span>
                    <span className="dash__action-label">{q.label}</span>
                    <span className="dash__action-arrow">→</span>
                  </Link>
                ))}
              </div>
            </div>

            {/* Usage */}
            <div className="card dash__panel">
              <h3 className="dash__panel-title">Monthly Usage</h3>
              <div className="dash__usage">
                {stats?.usage && Object.entries(stats.usage).map(([key, { used, max }]) => {
                  const colors = { resume:'purple', code:'teal', interview:'coral', study:'amber' }
                  const labels = { resume:'Resume AI', code:'Code AI', interview:'Interview', study:'Study Plan' }
                  const pct    = Math.min(100, Math.round((used / max) * 100))
                  return (
                    <div key={key} className="usage-item">
                      <div className="usage-item__info">
                        <span className="usage-item__label">{labels[key]}</span>
                        <span className="usage-item__count">{used} / {max}</span>
                      </div>
                      <div className="usage-bar">
                        <div
                          className={`usage-bar__fill usage-bar__fill--${colors[key]}`}
                          style={{ width: `${pct}%` }}
                        />
                      </div>
                    </div>
                  )
                })}
              </div>

              {user?.plan === 'free' && (
                <div className="dash__upgrade-hint">
                  <p>Running low? Get unlimited access on Pro.</p>
                  <Link to="/pricing" className="btn btn-primary btn-sm">Upgrade ↗</Link>
                </div>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  )
}