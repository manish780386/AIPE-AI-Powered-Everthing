import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
})

// ── Attach access token to every request ─────────────────────────────────────
api.interceptors.request.use(config => {
  const token = localStorage.getItem('access')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// ── Auto-refresh on 401 ──────────────────────────────────────────────────────
let isRefreshing = false
let failedQueue  = []

const processQueue = (error, token = null) => {
  failedQueue.forEach(p => error ? p.reject(error) : p.resolve(token))
  failedQueue = []
}

api.interceptors.response.use(
  res => res,
  async err => {
    const original = err.config

    if (err.response?.status === 401 && !original._retry) {
      const refresh = localStorage.getItem('refresh')
      if (!refresh) {
        window.location.href = '/login'
        return Promise.reject(err)
      }

      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject })
        }).then(token => {
          original.headers.Authorization = `Bearer ${token}`
          return api(original)
        })
      }

      original._retry  = true
      isRefreshing      = true

      try {
        const { data } = await axios.post('/api/auth/token/refresh/', { refresh })
        localStorage.setItem('access', data.access)
        api.defaults.headers.common.Authorization = `Bearer ${data.access}`
        processQueue(null, data.access)
        return api(original)
      } catch (refreshErr) {
        processQueue(refreshErr, null)
        localStorage.clear()
        window.location.href = '/login'
        return Promise.reject(refreshErr)
      } finally {
        isRefreshing = false
      }
    }

    return Promise.reject(err)
  }
)

export default api

// ── Named endpoint helpers ────────────────────────────────────────────────────
export const authAPI = {
  login:          d => api.post('/auth/login/', d),
  register:       d => api.post('/auth/register/', d),
  logout:         d => api.post('/auth/logout/', d),
  me:             ()  => api.get('/auth/me/'),
  updateMe:       d  => api.patch('/auth/me/', d),
  updateProfile:  d  => api.patch('/auth/me/profile/', d),
  changePassword: d  => api.post('/auth/me/password/', d),
  dashboardStats: ()  => api.get('/auth/me/dashboard/'),
}

export const resumeAPI = {
  upload:  (form)  => api.post('/resume/upload/', form, { headers: { 'Content-Type': 'multipart/form-data' }}),
  list:    ()      => api.get('/resume/'),
  detail:  id      => api.get(`/resume/${id}/`),
  status:  id      => api.get(`/resume/${id}/status/`),
  delete:  id      => api.delete(`/resume/${id}/delete/`),
}

export const codeAPI = {
  review:  d       => api.post('/code/review/', d),
  list:    ()      => api.get('/code/'),
  detail:  id      => api.get(`/code/${id}/`),
  status:  id      => api.get(`/code/${id}/status/`),
  delete:  id      => api.delete(`/code/${id}/delete/`),
}

export const interviewAPI = {
  create:  d       => api.post('/interview/session/', d),
  list:    ()      => api.get('/interview/sessions/'),
  detail:  id      => api.get(`/interview/sessions/${id}/`),
  delete:  id      => api.delete(`/interview/sessions/${id}/delete/`),
}

export const studyAPI = {
  create:  d       => api.post('/study/plan/', d),
  list:    ()      => api.get('/study/plans/'),
  detail:  id      => api.get(`/study/plans/${id}/`),
  status:  id      => api.get(`/study/plans/${id}/status/`),
  log:     (id, d) => api.post(`/study/plans/${id}/log/`, d),
  delete:  id      => api.delete(`/study/plans/${id}/delete/`),
}

export const notifAPI = {
  list:       ()   => api.get('/notifications/'),
  unread:     ()   => api.get('/notifications/unread/'),
  markRead:   id   => api.post(`/notifications/${id}/mark-read/`),
  markAllRead:()   => api.post('/notifications/mark-read/'),
}

export const paymentAPI = {
  plans:        ()  => api.get('/payments/plans/'),
  createOrder:  d   => api.post('/payments/create-order/', d),
  verify:       d   => api.post('/payments/verify/', d),
  history:      ()  => api.get('/payments/history/'),
}