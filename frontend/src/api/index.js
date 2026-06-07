import api from './client'

// Auth
export const register = (data) => api.post('/auth/register', data)
export const login = (email, password) => {
  const form = new FormData()
  form.append('username', email)
  form.append('password', password)
  return api.post('/auth/login', form, { headers: { 'Content-Type': 'multipart/form-data' } })
}
export const getMe = () => api.get('/auth/me')

// Profile
export const getProfile = () => api.get('/profile')
export const updateProfile = (data) => api.put('/profile', data)

// Tracker
export const submitLog = (message, log_date) => api.post('/tracker/log', { message, log_date })
export const getDashboard = () => api.get('/tracker/dashboard')
export const getLogs = (start_date, end_date) => api.get('/tracker/logs', { params: { start_date, end_date } })
export const getLogByDate = (date) => api.get(`/tracker/logs/${date}`)
export const getBudget = () => api.get('/tracker/budget')
export const setBudget = (data) => api.post('/tracker/budget', data)
export const getMonthlySummaries = () => api.get('/tracker/summary/monthly')
export const generateSummary = (month) => api.post('/tracker/summary/generate', null, { params: { month } })
export const getNotifications = () => api.get('/tracker/notifications')
export const markNotificationRead = (id) => api.patch(`/tracker/notifications/${id}/read`)
