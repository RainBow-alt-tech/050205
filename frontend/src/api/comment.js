import api from './index'

export function getComments(params) {
  return api.get('/comments', { params })
}

export function createComment(data) {
  return api.post('/comments', data)
}

export function updateComment(id, data) {
  return api.put(`/comments/${id}`, data)
}

export function deleteComment(id) {
  return api.delete(`/comments/${id}`)
}

export function getCommentReplies(commentId) {
  return api.get(`/comments/replies/${commentId}`)
}
