import api from './index'

export function toggleLike(strategyId) {
  return api.post(`/social/like/${strategyId}`)
}

export function toggleFavorite(strategyId) {
  return api.post(`/social/favorite/${strategyId}`)
}

export function toggleFollow(userId) {
  return api.post(`/social/follow/${userId}`)
}

export function checkLikeStatus(strategyId) {
  return api.get(`/social/check-like/${strategyId}`)
}

export function checkFavoriteStatus(strategyId) {
  return api.get(`/social/check-favorite/${strategyId}`)
}

export function checkFollowStatus(userId) {
  return api.get(`/social/check-follow/${userId}`)
}
