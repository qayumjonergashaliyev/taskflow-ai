
import api from './api'

export interface Comment {
  id: number
  task: number
  author: number
  author_username: string
  content: string
  created_at: string
  updated_at: string
}


export const getComments = async (
  token: string,
  taskId?: number
) => {
  const response = await api.get('comments/', {
    params: taskId ? { task: taskId } : {},
    headers: { Authorization: `Bearer ${token}` },
  })

  return response.data
}

export const createComment = async (
  token: string,
  data: { task: number; content: string }
) => {
  const response = await api.post('comments/', data, {
    headers: { Authorization: `Bearer ${token}` },
  })

  return response.data
}

export const updateComment = async (
  token: string,
  commentId: number,
  content: string
) => {
  const response = await api.patch(
    `comments/${commentId}/`,
    { content },
    {
      headers: { Authorization: `Bearer ${token}` },
    }
  )

  return response.data
}

export const deleteComment = async (
  token: string,
  commentId: number
) => {
  const response = await api.delete(
    `comments/${commentId}/`,
    {
      headers: { Authorization: `Bearer ${token}` },
    }
  )

  return response.data
}
