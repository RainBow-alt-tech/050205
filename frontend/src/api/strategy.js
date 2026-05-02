import api from './index'

export function getStrategies(params) {
  return api.get('/strategies', { params })
}

export function getMyStrategies(params) {
  return api.get('/strategies/my', { params })
}

export function getStrategy(id) {
  return api.get(`/strategies/${id}`)
}

export function createStrategy(data) {
  return api.post('/strategies', data)
}

export function updateStrategy(id, data) {
  return api.put(`/strategies/${id}`, data)
}

export function deleteStrategy(id) {
  return api.delete(`/strategies/${id}`)
}

export function uploadImage(file) {
  const formData = new FormData()
  formData.append('file', file)
  return api.post('/strategies/upload-image', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

export function likeStrategy(id) {
  return api.post(`/social/like/${id}`)
}

export function favoriteStrategy(id) {
  return api.post(`/social/favorite/${id}`)
}

export function getMyFavorites(params) {
  return api.get('/strategies/my/favorites', { params })
}

export function checkLikeStatus(id) {
  return api.get(`/social/check-like/${id}`)
}

export function checkFavoriteStatus(id) {
  return api.get(`/social/check-favorite/${id}`)
}
