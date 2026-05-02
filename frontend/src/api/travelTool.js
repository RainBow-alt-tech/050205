import api from './index'

export function getTravelPlans(params) {
  return api.get('/travel-tools/plans', { params })
}

export function getTravelPlan(id) {
  return api.get(`/travel-tools/plans/${id}`)
}

export function createTravelPlan(data) {
  return api.post('/travel-tools/plans', data)
}

export function updateTravelPlan(id, data) {
  return api.put(`/travel-tools/plans/${id}`, data)
}

export function deleteTravelPlan(id) {
  return api.delete(`/travel-tools/plans/${id}`)
}

export function createBudgetItem(data) {
  return api.post('/travel-tools/budget-items', data)
}

export function deleteBudgetItem(id) {
  return api.delete(`/travel-tools/budget-items/${id}`)
}

export function getPlanBudgetItems(planId) {
  return api.get(`/travel-tools/plans/${planId}/budget-items`)
}
