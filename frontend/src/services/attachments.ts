
import api from './api'

export interface Attachment {
  id: number
  task: number
  uploaded_by: number
  uploaded_by_username: string
  file: string
  original_name: string
  file_size: number
  created_at: string
}

export const getAttachments = async (
  token: string,
  taskId: number
): Promise<Attachment[]> => {
  const response = await api.get(`attachments/?task=${taskId}`, {
    headers: { Authorization: `Bearer ${token}` },
  })

  return response.data.results ?? response.data
}

export const uploadAttachment = async (
  token: string,
  taskId: number,
  file: File
): Promise<Attachment> => {
  const formData = new FormData()
  formData.append('task', String(taskId))
  formData.append('file', file)

  const response = await api.post('attachments/', formData, {
    headers: {
      Authorization: `Bearer ${token}`,
      'Content-Type': undefined,
    },
  })

  return response.data
}

export const deleteAttachment = async (
  token: string,
  attachmentId: number
): Promise<void> => {
  await api.delete(`attachments/${attachmentId}/`, {
    headers: { Authorization: `Bearer ${token}` },
  })
}
