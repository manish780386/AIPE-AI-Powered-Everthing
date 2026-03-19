import { useState, useEffect } from 'react'
import { studyAPI } from '../../api'
import { useToast } from '../../context/ToastContext'
import '../resume/Resume.css'
import './Study.css'

const LEVELS = ['beginner','intermediate','advanced']

export default function StudyPage() {
  const [plans,    setPlans]    = useState([])
  const [selected, setSelected] = useState(null)
  const [polling,  setPolling]  = useState(null)
  const [form,     setForm]     = useState({ title:'', goal:'', current_level:'beginner', duration_weeks:4, hours_per_day:2, topics:'' })
  const [creating, setCreating] = useState(false)
  const [showForm, setShowForm] = useState(false)
  const toast = useToast()

  useEffect(() => {
    studyAPI.list().then(r => setPlans(Array.isArray(r.data) ? r.data : Array.isArray(r.data?.results) ? r.data.results : [])).catch(() => {})
  }, [])

  useEffect(() => {
    if (!polling) return
    const id = setInterval(async () => {
      try {
        const r = await studyAPI.status(polling)
        if (r.data.status === 'active' || r.data.status === 'failed') {
          clearInterval(id); setPolling(null)
          const detail = await studyAPI.detail(polling)
          setSelected(detail.data)
          setPlans(prev => prev.map(p => p.id === polling ? detail.data : p))
          if (r.data.status === 'active') toast.success('Your study plan is ready! 📅')
          else toast.error('Plan generation failed.')
        }
      } catch { clearInterval(id); setPolling(null) }
    }, 3000)
    return () => clearInterval(id)
  }, [polling])

  const handleCreate = async () => {
    if (!form.goal.trim()) { toast.error('Please enter your learning goal.'); return }
    setCreating(true)
    try {
      const payload = {
        ...form,
        title: form.title || `Study Plan: ${form.goal.slice(0,40)}`,
        topics: form.topics ? form.topics.split(',').map(t => t.trim()).filter(Boolean) : [],
        duration_weeks: Number(form.duration_weeks),
        hours_per_day:  Number(form.hours_per_day),
      }
      const r = await studyAPI.create(payload)
      const stub = { id: r.data.id, title: payload.title, goal: form.goal, status: 'pending', progress_percent: 0 }
      setPlans(prev => [stub, ...prev])
      setSelected(stub)
      setPolling(r.data.id)
      setShowForm(false)
      toast.info('AI is generating your study plan…')
    } catch (err) {
      toast.error(err.response?.data?.error || 'Failed to create plan.')
    } finally {
      setCreating(false)
    }
  }

  return (
    <div className="module-page fade-up">
      <div className="module-page__left">
        <button className="btn btn-primary" style={{ width:'100%', marginBottom:14 }} onClick={() => setShowForm(!showForm)}>
          {showForm ? '✕ Cancel' : '+ Generate Study Plan'}
        </button>

        {showForm && (
          <div className="card" style={{ marginBottom:14, display:'flex', flexDirection:'column', gap:10 }}>
            <input className="upload-card__role" placeholder="Plan title (optional)" value={form.title} onChange={e => setForm({...form, title:e.target.value})} />
            <textarea
              className="upload-card__role"
              placeholder="Learning goal * e.g. 'Learn Django REST Framework from scratch'"
              value={form.goal}
              onChange={e => setForm({...form, goal:e.target.value})}
              rows={3}
              style={{ resize:'none' }}
              required
            />
            <select className="upload-card__role" value={form.current_level} onChange={e => setForm({...form, current_level:e.target.value})}>
              {LEVELS.map(l => <option key={l} value={l}>{l.charAt(0).toUpperCase()+l.slice(1)}</option>)}
            </select>
            <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr', gap:8 }}>
              <div>
                <label style={{ fontSize:11, color:'var(--t3)', display:'block', marginBottom:4 }}>Duration (weeks)</label>
                <input type="number" className="upload-card__role" min={1} max={52} value={form.duration_weeks} onChange={e => setForm({...form, duration_weeks:e.target.value})} />
              </div>
              <div>
                <label style={{ fontSize:11, color:'var(--t3)', display:'block', marginBottom:4 }}>Hours / day</label>
                <input type="number" className="upload-card__role" min={0.5} max={12} step={0.5} value={form.hours_per_day} onChange={e => setForm({...form, hours_per_day:e.target.value})} />
              </div>
            </div>
            <input className="upload-card__role" placeholder="Topics (comma separated, optional)" value={form.topics} onChange={e => setForm({...form, topics:e.target.value})} />
            <button className="btn btn-primary" style={{ width:'100%' }} onClick={handleCreate} disabled={creating}>
              {creating ? <><span className="spinner" /> Generating…</> : '📅 Generate Plan'}
            </button>
          </div>
        )}

        {plans.length > 0 && (
          <div className="card" style={{ padding:'16px' }}>
            <p className="module-page__list-title">My Plans</p>
            {plans.map(p => (
              <div
                key={p.id}
                className={`history-item ${selected?.id === p.id ? 'history-item--active' : ''}`}
                onClick={() => { setSelected(p); if (p.status === 'active') studyAPI.detail(p.id).then(r => setSelected(r.data)) }}
              >
                <div style={{ flex:1, minWidth:0 }}>
                  <div className="history-item__name">{p.title}</div>
                  <div style={{ fontSize:11, color:'var(--t3)', marginTop:2 }}>{p.progress_percent}% complete</div>
                </div>
                {p.status === 'active'
                  ? <span className="badge badge-teal">{p.progress_percent}%</span>
                  : p.status === 'pending' || p.status === 'processing'
                  ? <span className="badge badge-amber">…</span>
                  : <span className="badge badge-green">Done</span>
                }
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="module-page__right">
        {!selected ? (
          <div className="empty-state"><span>📅</span><p>Generate a study plan to see your AI-powered timetable</p></div>
        ) : selected.status === 'pending' || selected.status === 'processing' ? (
          <div className="empty-state">
            <div className="spinner-page" />
            <p style={{ color:'var(--t2)', marginTop:12 }}>AI is building your personalised plan…</p>
          </div>
        ) : selected.status === 'failed' ? (
          <div className="empty-state"><span>❌</span><p>Plan generation failed. Try again.</p></div>
        ) : (
          <StudyPlanResult data={selected} onLogUpdate={updated => setSelected(updated)} />
        )}
      </div>
    </div>
  )
}

function StudyPlanResult({ data, onLogUpdate }) {
  const [week, setWeek]   = useState(0)
  const toast             = useToast()
  const weeks             = data.weekly_plan || []
  const current           = weeks[week]

  const logDay = async (wNum, dNum) => {
    try {
      await studyAPI.log(data.id, { week_number: wNum, day_number: dNum, completed: true, hours_spent: data.hours_per_day })
      const r = await studyAPI.detail(data.id)
      onLogUpdate(r.data)
      toast.success('Day logged! Keep going 💪')
    } catch {
      toast.error('Could not log day.')
    }
  }

  return (
    <div className="result fade-in" style={{ gap:20 }}>
      {/* Header */}
      <div className="card study-header">
        <h3 style={{ fontSize:18, fontWeight:800 }}>{data.title}</h3>
        <p style={{ fontSize:13, color:'var(--t2)', marginTop:4 }}>{data.goal}</p>
        <div className="study-meta">
          <span className="badge badge-teal">{data.duration_weeks} weeks</span>
          <span className="badge badge-purple">{data.hours_per_day}h/day</span>
          <span className="badge badge-amber">{data.current_level}</span>
        </div>
        <div style={{ marginTop:14 }}>
          <div style={{ display:'flex', justifyContent:'space-between', fontSize:12, color:'var(--t2)', marginBottom:6 }}>
            <span>Progress</span><span>{data.progress_percent}%</span>
          </div>
          <div className="usage-bar" style={{ height:8 }}>
            <div className="usage-bar__fill usage-bar__fill--teal" style={{ width:`${data.progress_percent}%` }} />
          </div>
        </div>
      </div>

      {data.overview && <p className="result__summary">{data.overview}</p>}

      {/* Week selector */}
      {weeks.length > 0 && (
        <div className="card">
          <div className="week-tabs">
            {weeks.map((w, i) => (
              <button key={i} className={`week-tab ${week === i ? 'week-tab--active' : ''}`} onClick={() => setWeek(i)}>
                Wk {w.week}
              </button>
            ))}
          </div>

          {current && (
            <div style={{ marginTop:16 }}>
              <h4 style={{ fontSize:14, fontWeight:700, marginBottom:12, color:'var(--teal-l)' }}>{current.theme}</h4>
              <div className="day-grid">
                {current.days?.map((d, i) => (
                  <div key={i} className="day-card">
                    <div className="day-card__label">{d.label || `Day ${d.day}`}</div>
                    <div className="day-card__topics">
                      {d.topics?.map((t, j) => <span key={j} className="badge badge-purple" style={{ fontSize:10 }}>{t}</span>)}
                    </div>
                    <div style={{ fontSize:11, color:'var(--t3)', marginTop:6 }}>{d.hours}h</div>
                    <div className="day-card__tasks">
                      {d.tasks?.slice(0,2).map((t,j) => <div key={j} className="day-card__task">• {t}</div>)}
                    </div>
                    <button className="btn btn-ghost btn-sm day-card__btn" onClick={() => logDay(current.week, d.day)}>
                      ✓ Done
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Milestones */}
      {data.milestones?.length > 0 && (
        <div className="card result__section">
          <h4 className="result__section-title">🏆 Milestones</h4>
          {data.milestones.map((m, i) => (
            <div key={i} className="suggestion">
              <span className="badge badge-amber">Week {m.week}</span>
              <div>
                <div className="suggestion__title">{m.milestone}</div>
                <div className="suggestion__detail">{m.check}</div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Resources */}
      {data.resources?.length > 0 && (
        <div className="card result__section">
          <h4 className="result__section-title">📚 Resources</h4>
          <div style={{ display:'flex', flexDirection:'column', gap:10 }}>
            {data.resources.map((r, i) => (
              <div key={i} style={{ display:'flex', alignItems:'center', gap:10 }}>
                <span className={`badge badge-${r.type==='video'?'coral':r.type==='course'?'purple':r.type==='book'?'amber':'teal'}`}>{r.type}</span>
                <span style={{ fontSize:13, color:'var(--t1)', flex:1 }}>{r.title}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}