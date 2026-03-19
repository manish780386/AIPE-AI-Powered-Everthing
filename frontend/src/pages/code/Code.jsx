import { useState, useEffect } from 'react'
import { codeAPI } from '../../api'
import { useToast } from '../../context/ToastContext'
import '../resume/Resume.css'
import './Code.css'

const LANGS = ['python','javascript','typescript','java','cpp','c','go','rust','php','ruby','swift','kotlin','other']

export default function CodePage() {
  const [reviews,  setReviews]  = useState([])
  const [selected, setSelected] = useState(null)
  const [form,     setForm]     = useState({ title:'', code:'', language:'python', context:'' })
  const [submitting, setSubmitting] = useState(false)
  const [polling,  setPolling]  = useState(null)
  const toast = useToast()

  useEffect(() => {
    codeAPI.list().then(r => setReviews(Array.isArray(r.data) ? r.data : Array.isArray(r.data?.results) ? r.data.results : [])).catch(() => {})
  }, [])

  useEffect(() => {
    if (!polling) return
    const id = setInterval(async () => {
      try {
        const r = await codeAPI.status(polling)
        if (r.data.status === 'done' || r.data.status === 'failed') {
          clearInterval(id); setPolling(null)
          const detail = await codeAPI.detail(polling)
          setSelected(detail.data)
          setReviews(prev => prev.map(x => x.id === polling ? detail.data : x))
          if (r.data.status === 'done') toast.success(`Code reviewed! Quality: ${r.data.quality_score}/100`)
          else toast.error('Review failed.')
        }
      } catch { clearInterval(id); setPolling(null) }
    }, 2500)
    return () => clearInterval(id)
  }, [polling])

  const handleSubmit = async () => {
    if (!form.code.trim()) { toast.error('Please paste your code.'); return }
    setSubmitting(true)
    try {
      const r = await codeAPI.review(form)
      const stub = { id: r.data.id, title: form.title || 'Untitled', language: form.language, status: 'pending', quality_score: 0, total_issues: 0 }
      setReviews(prev => [stub, ...prev])
      setSelected(stub)
      setPolling(r.data.id)
      toast.info('Code submitted — AI is reviewing…')
    } catch (err) {
      toast.error(err.response?.data?.error || 'Submission failed.')
    } finally {
      setSubmitting(false)
    }
  }

  const handleDelete = async id => {
    await codeAPI.delete(id).catch(() => {})
    setReviews(prev => prev.filter(x => x.id !== id))
    if (selected?.id === id) setSelected(null)
  }

  return (
    <div className="module-page fade-up">
      <div className="module-page__left">
        <div className="card" style={{ display:'flex', flexDirection:'column', gap:12 }}>
          <div style={{ display:'flex', alignItems:'center', gap:8 }}>
            <span style={{ fontSize:28 }}>💻</span>
            <div>
              <h3 style={{ fontSize:16, fontWeight:700 }}>Code Analyzer</h3>
              <p style={{ fontSize:12, color:'var(--t2)' }}>Paste code, get AI review</p>
            </div>
          </div>

          <input
            className="upload-card__role"
            placeholder="Title (optional)"
            value={form.title}
            onChange={e => setForm({...form, title:e.target.value})}
          />

          <select
            className="upload-card__role"
            value={form.language}
            onChange={e => setForm({...form, language:e.target.value})}
          >
            {LANGS.map(l => <option key={l} value={l}>{l.charAt(0).toUpperCase()+l.slice(1)}</option>)}
          </select>

          <textarea
            className="code-editor"
            placeholder={`# Paste your ${form.language} code here…`}
            value={form.code}
            onChange={e => setForm({...form, code:e.target.value})}
          />

          <textarea
            className="upload-card__role"
            placeholder="Context (optional) — what does this code do?"
            value={form.context}
            onChange={e => setForm({...form, context:e.target.value})}
            rows={2}
            style={{ resize:'none' }}
          />

          <button
            className="btn btn-primary"
            style={{ width:'100%' }}
            onClick={handleSubmit}
            disabled={submitting || !!polling}
          >
            {submitting || polling ? <><span className="spinner" /> Reviewing…</> : '🔍 Review Code'}
          </button>
        </div>

        {reviews.length > 0 && (
          <div className="card" style={{ marginTop:16, padding:'16px' }}>
            <p className="module-page__list-title">History</p>
            {reviews.map(r => (
              <div
                key={r.id}
                className={`history-item ${selected?.id === r.id ? 'history-item--active' : ''}`}
                onClick={() => { setSelected(r); if (r.status === 'done') codeAPI.detail(r.id).then(res => setSelected(res.data)) }}
              >
                <span className="history-item__name">{r.title} <span style={{ color:'var(--t3)', fontSize:11 }}>({r.language})</span></span>
                <StatusBadge status={r.status} score={r.quality_score} />
                <button className="history-item__del" onClick={e => { e.stopPropagation(); handleDelete(r.id) }}>✕</button>
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="module-page__right">
        {!selected ? (
          <div className="empty-state"><span>💻</span><p>Submit code to see your AI review here</p></div>
        ) : selected.status !== 'done' ? (
          <div className="empty-state">
            {selected.status === 'failed'
              ? <><span>❌</span><p>Review failed. Try again.</p></>
              : <><div className="spinner-page" /><p style={{ color:'var(--t2)',marginTop:12 }}>AI is reviewing your code…</p></>
            }
          </div>
        ) : (
          <CodeResult data={selected} />
        )}
      </div>
    </div>
  )
}

function CodeResult({ data }) {
  const [tab, setTab] = useState('bugs')
  const tabs = [
    { id:'bugs',     label:`🐛 Bugs (${data.bugs?.length || 0})` },
    { id:'security', label:`🔒 Security (${data.security_issues?.length || 0})` },
    { id:'optimize', label:'⚡ Optimize' },
    { id:'refactor', label:'✨ Refactored' },
  ]

  return (
    <div className="result fade-in">
      <div className="result__score-wrap">
        <div className={`result__score ${data.quality_score >= 80 ? 'result__score--green' : data.quality_score >= 60 ? 'result__score--amber' : 'result__score--coral'}`}>
          {data.quality_score}
        </div>
        <div className="result__score-label">Quality Score</div>
        <div className="result__ats">{data.total_issues} issue{data.total_issues !== 1 ? 's' : ''} found</div>
      </div>

      {data.summary && <p className="result__summary">{data.summary}</p>}

      <div className="code-tabs">
        {tabs.map(t => (
          <button key={t.id} className={`code-tab ${tab === t.id ? 'code-tab--active' : ''}`} onClick={() => setTab(t.id)}>
            {t.label}
          </button>
        ))}
      </div>

      <div className="card">
        {tab === 'bugs' && (
          data.bugs?.length
            ? data.bugs.map((b,i) => <IssueCard key={i} item={b} type="bug" />)
            : <p style={{ color:'var(--green)', fontSize:14 }}>✓ No bugs found!</p>
        )}
        {tab === 'security' && (
          data.security_issues?.length
            ? data.security_issues.map((s,i) => <IssueCard key={i} item={s} type="security" />)
            : <p style={{ color:'var(--green)', fontSize:14 }}>✓ No security issues found!</p>
        )}
        {tab === 'optimize' && (
          data.optimizations?.length
            ? data.optimizations.map((o,i) => (
                <div key={i} className="suggestion" style={{ flexDirection:'column', gap:4 }}>
                  <span className={`badge badge-${o.type==='performance'?'amber':o.type==='security'?'coral':'teal'}`}>{o.type}</span>
                  <div className="suggestion__title">{o.description}</div>
                  <div className="suggestion__detail">{o.suggestion}</div>
                </div>
              ))
            : <p style={{ color:'var(--green)', fontSize:14 }}>✓ No optimizations needed!</p>
        )}
        {tab === 'refactor' && (
          data.refactored_code
            ? <pre className="code-pre">{data.refactored_code}</pre>
            : <p style={{ color:'var(--t2)', fontSize:14 }}>No refactored version available.</p>
        )}
      </div>
    </div>
  )
}

function IssueCard({ item, type }) {
  const sev = item.severity || 'medium'
  const colors = { critical:'coral', high:'coral', medium:'amber', low:'teal' }
  return (
    <div className="suggestion">
      <span className={`badge badge-${colors[sev]}`}>{sev}</span>
      <div>
        {item.line && <div style={{ fontSize:11, color:'var(--t3)', marginBottom:3 }}>Line {item.line}</div>}
        <div className="suggestion__title">{item.description || item.type}</div>
        <div className="suggestion__detail">{item.fix || item.recommendation || ''}</div>
      </div>
    </div>
  )
}

function StatusBadge({ status, score }) {
  if (status === 'done')   return <span className="badge badge-teal">{score}/100</span>
  if (status === 'failed') return <span className="badge badge-coral">Failed</span>
  return <span className="badge badge-amber">…</span>
}