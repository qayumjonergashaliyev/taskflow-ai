
import api from './api'

export interface Notification {
  id: number
  notification_type: string
  title: string
  message: string
  is_read: boolean
  related_task: number | null
  created_at: string
}

export const getNotifications = async (accessToken: string) => {
  const response = await api.get('notifications/', {
    headers: {
      Authorization: `Bearer ${accessToken}`,
    },
  })

  return response.data
}

export const getUnreadNotifications = async (accessToken: string) => {
  const response = await api.get('notifications/unread/', {
    headers: {
      Authorization: `Bearer ${accessToken}`,
    },
  })

  return response.data
}

export const markNotificationRead = async (
  accessToken: string,
  notificationId: number
) => {
  const response = await api.patch(
    `notifications/${notificationId}/read/`,
    {},
    {
      headers: {
        Authorization: `Bearer ${accessToken}`,
      },
    }
  )

  return response.data
}

export const markAllNotificationsRead = async (accessToken: string) => {
  const response = await api.patch(
    'notifications/read-all/',
    {},
    {
      headers: {
        Authorization: `Bearer ${accessToken}`,
      },
    }
  )

  return response.data
}

export const deleteNotification = async (
  accessToken: string,
  notificationId: number
) => {
  const response = await api.delete(
    `notifications/${notificationId}/`,
    {
      headers: {
        Authorization: `Bearer ${accessToken}`,
      },
    }
  )

  return response.data
}
