import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'

import { AuthProvider }  from './context/AuthContext.jsx'
import { ToastProvider } from './context/ToastContext.jsx'
import PrivateRoute      from './components/ui/PrivateRoute.jsx'
import AppLayout         from './components/layout/AppLayout.jsx'

// Auth pages
import Login    from './pages/auth/Login.jsx'
import Register from './pages/auth/Register.jsx'

// App pages
import Dashboard  from './pages/dashboard/Dashboard.jsx'
import ResumePage from './pages/resume/Resume.jsx'
import CodePage   from './pages/code/Code.jsx'
import InterviewPage from './pages/interview/Interview.jsx'
import StudyPage  from './pages/study/Study.jsx'

// Landing (simple redirect to dashboard or login)
function Landing() {
  const token = localStorage.getItem('access')
  return <Navigate to={token ? '/dashboard' : '/login'} replace />
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <ToastProvider>
          <Routes>
            {/* Public */}
            <Route path="/"         element={<Landing />} />
            <Route path="/login"    element={<Login />} />
            <Route path="/register" element={<Register />} />

            {/* Protected — all inside AppLayout (sidebar + topbar) */}
            <Route
              path="/"
              element={
                <PrivateRoute>
                  <AppLayout />
                </PrivateRoute>
              }
            >
              <Route path="dashboard"  element={<Dashboard />} />
              <Route path="resume"     element={<ResumePage />} />
              <Route path="code"       element={<CodePage />} />
              <Route path="interview"  element={<InterviewPage />} />
              <Route path="study"      element={<StudyPage />} />

              {/* Fallback inside app */}
              <Route path="*" element={<Navigate to="/dashboard" replace />} />
            </Route>

            {/* Global fallback */}
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </ToastProvider>
      </AuthProvider>
    </BrowserRouter>
  )
}