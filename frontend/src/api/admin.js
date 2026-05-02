import api from './index'

export function getDashboardStats() {
  return api.get('/admin/dashboard/stats')
}

export function getUsers(params) {
  return api.get('/admin/users', { params })
}

export function toggleUserActive(userId) {
  return api.put(`/admin/users/${userId}/toggle-active`)
}

export function getPendingStrategies(params) {
  return api.get('/admin/strategies/pending', { params })
}

export function approveStrategy(strategyId) {
  return api.post(`/admin/strategies/${strategyId}/approve`)
}

export function rejectStrategy(strategyId) {
  return api.post(`/admin/strategies/${strategyId}/reject`)
}

export function getUnapprovedComments(params) {
  return api.get('/admin/comments/unapproved', { params })
}

export function approveComment(commentId) {
  return api.post(`/admin/comments/${commentId}/approve`)
}

export function deleteCommentAdmin(commentId) {
  return api.delete(`/admin/comments/${commentId}`)
}
