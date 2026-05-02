import api from './index'
import { useUserStore } from '@/store/user'

export function getUserProfile() {
  return api.get('/users/profile')
}

export function updateUserProfile(data) {
  return api.put('/users/profile', data)
}

export function getUserById(userId) {
  return api.get(`/users/${userId}`)
}

export function followUser(userId) {
  return api.post(`/users/${userId}/follow`)
}

export function unfollowUser(userId) {
  return api.delete(`/users/${userId}/follow`)
}

export function getUserStrategies(userId) {
  return api.get(`/users/${userId}/strategies`)
}

export function getUserFollowers(userId) {
  return api.get(`/users/${userId}/followers`)
}

export function getUserFollowing(userId) {
  return api.get(`/users/${userId}/following`)
}

export function getFollowing() {
  const userStore = useUserStore()
  const userId = userStore.user?.id
  if (!userId) {
    return Promise.resolve({ data: { items: [], total: 0 } })
  }
  return api.get(`/users/${userId}/following`)
}

export function getFollowers() {
  const userStore = useUserStore()
  const userId = userStore.user?.id
  if (!userId) {
    return Promise.resolve({ data: { items: [], total: 0 } })
  }
  return api.get(`/users/${userId}/followers`)
}
