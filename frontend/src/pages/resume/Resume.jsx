import { useState, useEffect, useRef } from 'react'
import { resumeAPI } from '../../api'
import { useToast } from '../../context/ToastContext'
import './Resume.css'

export default function ResumePage() {
  const [analyses, setAnalyses]   = useState([])
  const [selected, setSelected]   = useState(null)
  const [uploading, setUploading] = useState(false)
  const [polling,  setPolling]    = useState(null)
  const [targetRole, setTargetRole] = useState('')
  const fileRef = useRef()
  const toast   = useToast()

  // Helper — always get array from API response
  const toArray = data => Array.isArray(data) ? data : Array.isArray(data?.results) ? data.results : []

  useEffect(() => {
    resumeAPI.list()
      .then(r => setAnalyses(toArray(r.data)))
      .catch(() => setAnalyses([]))
  }, [])

  // Poll until done
  useEffect(() => {
    if (!polling) return
    const id = setInterval(async () => {
      try {
        const r = await resumeAPI.status(polling)
        if (r.data.status === 'done' || r.data.status === 'failed') {
          clearInterval(id)
          setPolling(null)
          const detail = await resumeAPI.detail(polling)
          setSelected(detail.data)
          setAnalyses(prev => {
            const arr = Array.isArray(prev) ? prev : []
            return arr.map(a => a.id === polling ? detail.data : a)
          })
          if (r.data.status === 'done') toast.success(`Resume scored ${r.data.score}/100 ✅`)
          else toast.error('Analysis failed.')
        }
      } catch { clearInterval(id); setPolling(null) }
    }, 2500)
    return () => clearInterval(id)
  }, [polling])

  const handleUpload = async e => {
    const file = e.target.files[0]
    if (!file) return
    if (!file.name.toLowerCase().endsWith('.pdf')) {
      toast.error('Only PDF files allowed')
      return
    }
    const form = new FormData()
    form.append('file', file)
    if (targetRole) form.append('target_role', targetRole)

    setUploading(true)
    try {
      const r = await resumeAPI.upload(form)
      const stub = { id: r.data.id, file_name: file.name, status: 'pending', score: 0 }
      setAnalyses(prev => [stub, ...(Array.isArray(prev) ? prev : [])])
      setSelected(stub)
      setPolling(r.data.id)
      toast.info('Resume uploaded — AI is analyzing...')
    } catch (err) {
      toast.error(err.response?.data?.error || 'Upload failed.')
    } finally {
      setUploading(false)
      if (fileRef.current) fileRef.current.value = ''
    }
  }

  const handleDelete = async id => {
    await resumeAPI.delete(id).catch(() => {})
    setAnalyses(prev => (Array.isArray(prev) ? prev : []).filter(a => a.id !== id))
    if (selected?.id === id) setSelected(null)
    toast.success('Deleted.')
  }

  const loadDetail = async item => {
    setSelected(item)
    if (item.status === 'done') {
      try {
        const r = await resumeAPI.detail(item.id)
        setSelected(r.data)
      } catch {}
    }
  }

  return (
    <div className="module-page fade-up">
      {/* Left panel */}
      <div className="module-page__left">
        <div className="card upload-card">
          <div className="upload-card__icon">📄</div>
          <h3 className="upload-card__title">Analyze Your Resume</h3>
          <p className="upload-card__sub">Upload a PDF and get an AI score with detailed feedback</p>

          <input
            className="upload-card__role"
            placeholder="Target role (optional) e.g. Backend Engineer"
            value={targetRole}
            onChange={e => setTargetRole(e.target.value)}
          />

          <button
            className="btn btn-primary"
            style={{ width: '100%' }}
            onClick={() => fileRef.current?.click()}
            disabled={uploading || !!polling}
          >
            {uploading || polling
              ? <><span className="spinner" /> Analyzing…</>
              : '⬆ Upload PDF'}
          </button>
          <input
            ref={fileRef}
            type="file"
            accept=".pdf"
            style={{ display: 'none' }}
            onChange={handleUpload}
          />
        </div>

        {analyses.length > 0 && (
          <div className="card" style={{ marginTop: 16, padding: 16 }}>
            <p className="module-page__list-title">History</p>
            {analyses.map(a => (
              <div
                key={a.id}
                className={`history-item ${selected?.id === a.id ? 'history-item--active' : ''}`}
                onClick={() => loadDetail(a)}
              >
                <span className="history-item__name">{a.file_name}</span>
                <StatusBadge status={a.status} score={a.score} />
                <button
                  className="history-item__del"
                  onClick={e => { e.stopPropagation(); handleDelete(a.id) }}
                >✕</button>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Right panel */}
      <div className="module-page__right">
        {!selected ? (
          <EmptyState text="Upload a resume to see your AI analysis here" />
        ) : selected.status === 'pending' || selected.status === 'processing' ? (
          <AnalyzingState />
        ) : selected.status === 'failed' ? (
          <ErrorState />
        ) : (
          <ResumeResult data={selected} />
        )}
      </div>
    </div>
  )
}

function ResumeResult({ data }) {
  const scoreColor = data.score >= 80 ? 'green' : data.score >= 60 ? 'amber' : 'coral'
  return (
    <div className="result fade-in">
      <div className="result__score-wrap">
        <div className={`result__score result__score--${scoreColor}`}>{data.score}</div>
        <div className="result__score-label">Overall Score</div>
        <div className="result__ats">ATS Score: <strong>{data.ats_score}/100</strong></div>
      </div>

      {data.summary && <p className="result__summary">{data.summary}</p>}

      {data.section_scores && Object.keys(data.section_scores).length > 0 && (
        <div className="card result__section">
          <h4 className="result__section-title">Section Scores</h4>
          <div className="result__bars">
            {Object.entries(data.section_scores).map(([k, v]) => (
              <div key={k} className="result__bar-item">
                <div className="result__bar-info">
                  <span className="result__bar-label">{k.charAt(0).toUpperCase() + k.slice(1)}</span>
                  <span className="result__bar-val">{v}</span>
                </div>
                <div className="usage-bar">
                  <div className="usage-bar__fill usage-bar__fill--purple" style={{ width: `${v}%` }} />
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="result__two-col">
        {data.strengths?.length > 0 && (
          <div className="card result__list-card result__list-card--green">
            <h4>✓ Strengths</h4>
            <ul>{data.strengths.map((s, i) => <li key={i}>{s}</li>)}</ul>
          </div>
        )}
        {data.weaknesses?.length > 0 && (
          <div className="card result__list-card result__list-card--coral">
            <h4>✕ Weaknesses</h4>
            <ul>{data.weaknesses.map((w, i) => <li key={i}>{w}</li>)}</ul>
          </div>
        )}
      </div>

      {data.suggestions?.length > 0 && (
        <div className="card result__section">
          <h4 className="result__section-title">💡 Suggestions</h4>
          {data.suggestions.map((s, i) => (
            <div key={i} className={`suggestion suggestion--${s.priority}`}>
              <span className={`badge badge-${s.priority === 'high' ? 'coral' : s.priority === 'medium' ? 'amber' : 'teal'}`}>
                {s.priority}
              </span>
              <div>
                <div className="suggestion__title">{s.title}</div>
                <div className="suggestion__detail">{s.detail}</div>
              </div>
            </div>
          ))}
        </div>
      )}

      {data.missing_keywords?.length > 0 && (
        <div className="card result__section">
          <h4 className="result__section-title">🔑 Missing Keywords</h4>
          <div className="keyword-wrap">
            {data.missing_keywords.map((k, i) => (
              <span key={i} className="badge badge-purple">{k}</span>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

function StatusBadge({ status, score }) {
  if (status === 'done')   return <span className="badge badge-green">{score}/100</span>
  if (status === 'failed') return <span className="badge badge-coral">Failed</span>
  return <span className="badge badge-amber">Analyzing…</span>
}
function EmptyState({ text }) {
  return <div className="empty-state"><span>📊</span><p>{text}</p></div>
}
function AnalyzingState() {
  return (
    <div className="empty-state">
      <div className="spinner-page" />
      <p style={{ color: 'var(--t2)', marginTop: 12 }}>AI is analyzing your resume…</p>
    </div>
  )
}
function ErrorState() {
  return <div className="empty-state"><span>❌</span><p>Analysis failed. Please try again.</p></div>
}