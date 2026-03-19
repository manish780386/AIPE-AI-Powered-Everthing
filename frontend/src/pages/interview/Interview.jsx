import { useState, useEffect, useRef } from 'react'
import { interviewAPI } from '../../api'
import { useToast } from '../../context/ToastContext'
import '../resume/Resume.css'
import './Interview.css'

const TYPES = ['technical','behavioral','hr','system_design']
const DIFFS = ['easy','medium','hard']

export default function InterviewPage() {
  const [sessions,  setSessions]  = useState([])
  const [active,    setActive]    = useState(null)   // active session obj
  const [messages,  setMessages]  = useState([])
  const [answer,    setAnswer]    = useState('')
  const [typing,    setTyping]    = useState(false)
  const [form,      setForm]      = useState({ title:'', role:'', company:'', interview_type:'technical', difficulty:'medium' })
  const [creating,  setCreating]  = useState(false)
  const [showForm,  setShowForm]  = useState(false)
  const wsRef     = useRef(null)
  const bottomRef = useRef(null)
  const toast     = useToast()

  useEffect(() => {
    interviewAPI.list().then(r => setSessions(Array.isArray(r.data) ? r.data : Array.isArray(r.data?.results) ? r.data.results : [])).catch(() => {})
  }, [])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, typing])

  // Connect WebSocket for active session
  useEffect(() => {
    if (!active) return
    // Send JWT token as query param — Django Channels reads it for auth
    const token = localStorage.getItem('access') || ''
    const wsUrl = import.meta.env.DEV
      ? `ws://localhost:8000/ws/interview/${active.id}/?token=${token}`
      : `ws://${window.location.host}/ws/interview/${active.id}/?token=${token}`
    const ws = new WebSocket(wsUrl)
    wsRef.current = ws

    ws.onmessage = ({ data }) => {
      const msg = JSON.parse(data)
      if (msg.type === 'history') {
        setMessages(msg.messages)
      } else if (msg.type === 'message') {
        setMessages(prev => [...prev, { role: msg.role, content: msg.content, id: Date.now() }])
        if (msg.role === 'ai' && msg.score) {
          toast.info(`Answer scored ${msg.score}/100`)
        }
        if (msg.is_complete) toast.success('Interview complete! Check your report.')
      } else if (msg.type === 'typing') {
        setTyping(msg.is_typing)
      } else if (msg.type === 'session_complete') {
        const report = msg.report
        interviewAPI.list().then(r => setSessions(Array.isArray(r.data) ? r.data : Array.isArray(r.data?.results) ? r.data.results : []))
        toast.success(`Interview complete! Overall: ${report.overall_score}/100 🎉`)
      }
    }
    ws.onerror = () => toast.error('Connection error. Please refresh.')
    ws.onclose = () => {}

    return () => ws.close()
  }, [active])

  const handleCreate = async () => {
    if (!form.role) { toast.error('Please enter target role.'); return }
    setCreating(true)
    try {
      const r  = await interviewAPI.create({ ...form, title: form.title || `${form.role} — ${form.interview_type}` })
      const detail = await interviewAPI.detail(r.data.id)
      setActive(detail.data)
      setMessages([])
      setSessions(prev => [detail.data, ...prev])
      setShowForm(false)
    } catch (err) {
      toast.error(err.response?.data?.error || 'Failed to start session.')
    } finally {
      setCreating(false)
    }
  }

  const sendAnswer = () => {
    if (!answer.trim() || !wsRef.current) return
    wsRef.current.send(JSON.stringify({ type: 'answer', content: answer }))
    setAnswer('')
  }

  const endSession = () => {
    if (!wsRef.current) return
    wsRef.current.send(JSON.stringify({ type: 'end_session' }))
    toast.info('Generating your performance report…')
  }

  const loadSession = async session => {
    const r = await interviewAPI.detail(session.id)
    setActive(r.data)
    setMessages(r.data.messages || [])
  }

  return (
    <div className="module-page fade-up">
      {/* Left panel */}
      <div className="module-page__left">
        <button className="btn btn-primary" style={{ width:'100%', marginBottom:14 }} onClick={() => setShowForm(!showForm)}>
          {showForm ? '✕ Cancel' : '+ New Interview Session'}
        </button>

        {showForm && (
          <div className="card" style={{ marginBottom:14, display:'flex', flexDirection:'column', gap:10 }}>
            <input className="upload-card__role" placeholder="Session title (optional)" value={form.title} onChange={e => setForm({...form, title:e.target.value})} />
            <input className="upload-card__role" placeholder="Target role *" value={form.role} onChange={e => setForm({...form, role:e.target.value})} required />
            <input className="upload-card__role" placeholder="Company (optional)" value={form.company} onChange={e => setForm({...form, company:e.target.value})} />
            <select className="upload-card__role" value={form.interview_type} onChange={e => setForm({...form, interview_type:e.target.value})}>
              {TYPES.map(t => <option key={t} value={t}>{t.replace('_',' ').replace(/\b\w/g,c=>c.toUpperCase())}</option>)}
            </select>
            <select className="upload-card__role" value={form.difficulty} onChange={e => setForm({...form, difficulty:e.target.value})}>
              {DIFFS.map(d => <option key={d} value={d}>{d.charAt(0).toUpperCase()+d.slice(1)}</option>)}
            </select>
            <button className="btn btn-primary" style={{ width:'100%' }} onClick={handleCreate} disabled={creating}>
              {creating ? <><span className="spinner" /> Starting…</> : '🎤 Start Interview'}
            </button>
          </div>
        )}

        {sessions.length > 0 && (
          <div className="card" style={{ padding:'16px' }}>
            <p className="module-page__list-title">Sessions</p>
            {sessions.map(s => (
              <div
                key={s.id}
                className={`history-item ${active?.id === s.id ? 'history-item--active' : ''}`}
                onClick={() => loadSession(s)}
              >
                <div style={{ flex:1, minWidth:0 }}>
                  <div className="history-item__name">{s.title}</div>
                  <div style={{ fontSize:11, color:'var(--t3)', marginTop:2 }}>{s.interview_type} · {s.difficulty}</div>
                </div>
                {s.status === 'completed'
                  ? <span className="badge badge-purple">{s.overall_score}/100</span>
                  : <span className="badge badge-amber">Active</span>
                }
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Right — chat panel */}
      <div className="module-page__right">
        {!active ? (
          <div className="empty-state"><span>🎤</span><p>Start a new interview session to begin practicing</p></div>
        ) : (
          <div className="interview-panel card">
            {/* Header */}
            <div className="interview-panel__header">
              <div>
                <div style={{ fontWeight:700, fontSize:15 }}>{active.title}</div>
                <div style={{ fontSize:12, color:'var(--t2)', marginTop:2 }}>{active.interview_type} · {active.difficulty}</div>
              </div>
              {active.status === 'active' && (
                <button className="btn btn-ghost btn-sm" onClick={endSession}>End Session</button>
              )}
              {active.status === 'completed' && (
                <span className="badge badge-green">Completed · {active.overall_score}/100</span>
              )}
            </div>

            {/* Messages */}
            <div className="chat-window">
              {messages.length === 0 && <p style={{ color:'var(--t3)', fontSize:13, textAlign:'center', marginTop:20 }}>Connecting…</p>}
              {messages.map((m, i) => (
                <div key={m.id || i} className={`chat-bubble chat-bubble--${m.role}`}>
                  {m.content}
                  {m.score && <div className="chat-bubble__meta">Score: {m.score}/100</div>}
                  {m.ai_feedback && <div className="chat-bubble__meta">{m.ai_feedback}</div>}
                </div>
              ))}
              {typing && (
                <div className="chat-bubble chat-bubble--ai">
                  <span className="typing-dots"><span /><span /><span /></span>
                </div>
              )}
              <div ref={bottomRef} />
            </div>

            {/* Input */}
            {active.status === 'active' && (
              <div className="chat-input-wrap">
                <textarea
                  className="chat-input"
                  placeholder="Type your answer…"
                  value={answer}
                  onChange={e => setAnswer(e.target.value)}
                  onKeyDown={e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendAnswer() } }}
                  rows={3}
                />
                <button className="btn btn-primary" onClick={sendAnswer} disabled={!answer.trim() || typing}>Send →</button>
              </div>
            )}

            {/* Completed report */}
            {active.status === 'completed' && active.feedback_summary && (
              <div className="interview-report">
                <h4>Performance Report</h4>
                <p>{active.feedback_summary}</p>
                {active.strengths?.length > 0 && (
                  <div><strong style={{ color:'var(--green)' }}>Strengths:</strong>
                    <ul>{active.strengths.map((s,i) => <li key={i}>{s}</li>)}</ul>
                  </div>
                )}
                {active.improvements?.length > 0 && (
                  <div><strong style={{ color:'var(--amber-l)' }}>Areas to improve:</strong>
                    <ul>{active.improvements.map((s,i) => <li key={i}>{s}</li>)}</ul>
                  </div>
                )}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}