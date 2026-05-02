import api from './index'

export function getDestinations(params) {
  return api.get('/destinations', { params })
}

export function getDestination(id) {
  return api.get(`/destinations/${id}`)
}

export function createDestination(data) {
  return api.post('/destinations', data)
}

export function updateDestination(id, data) {
  return api.put(`/destinations/${id}`, data)
}

export function deleteDestination(id) {
  return api.delete(`/destinations/${id}`)
}

export function searchDestinations(keyword) {
  return api.get('/destinations/search', { params: { keyword } })
}
