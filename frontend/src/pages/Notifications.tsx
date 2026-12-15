
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  getNotifications,
  markNotificationRead,
  markAllNotificationsRead,
  deleteNotification,
  type Notification,
} from '../services/notifications'

function Notifications() {
  const token = localStorage.getItem('accessToken') || ''

  const [notifications, setNotifications] = useState<Notification[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const unreadCount = notifications.filter(
    notification => !notification.is_read
  ).length

  const loadNotifications = async () => {
    try {
      const data = await getNotifications(token)
      setNotifications(Array.isArray(data) ? data : data.results || [])
    } catch (err: any) {
      console.error('NOTIFICATION ERROR:', err.response?.data || err.message)
      setError('Could not load notifications.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadNotifications()
  }, [])

  const handleMarkRead = async (id: number) => {
    try {
      await markNotificationRead(token, id)

      setNotifications(prev =>
        prev.map(notification =>
          notification.id === id
            ? { ...notification, is_read: true }
            : notification
        )
      )
    } catch (err: any) {
      console.error('MARK READ ERROR:', err.response?.data || err.message)
      setError('Could not mark notification as read.')
    }
  }

  const handleMarkAllRead = async () => {
    try {
      await markAllNotificationsRead(token)

      setNotifications(prev =>
        prev.map(notification => ({
          ...notification,
          is_read: true,
        }))
      )
    } catch (err: any) {
      console.error('MARK ALL READ ERROR:', err.response?.data || err.message)
      setError('Could not mark all notifications as read.')
    }
  }

  const handleDelete = async (id: number) => {
    if (!window.confirm('Delete this notification?')) return

    try {
      await deleteNotification(token, id)

      setNotifications(prev =>
        prev.filter(notification => notification.id !== id)
      )
    } catch (err: any) {
      console.error('DELETE ERROR:', err.response?.data || err.message)
      setError('Could not delete notification.')
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 p-8 text-white">
      <div className="mx-auto max-w-5xl">

        <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-3xl font-bold">Notifications</h1>
            <p className="mt-2 text-slate-400">
              You have {unreadCount} unread notifications.
            </p>
          </div>

          <div className="flex gap-3">
            <Link
              to="/dashboard"
              className="rounded-lg bg-slate-800 px-4 py-2 hover:bg-slate-700"
            >
              Dashboard
            </Link>

            <button
              onClick={handleMarkAllRead}
              disabled={unreadCount === 0}
              className="rounded-lg bg-indigo-600 px-4 py-2 hover:bg-indigo-500 disabled:opacity-50"
            >
              Mark All Read
            </button>
          </div>
        </div>

        {error && (
          <p className="mb-5 rounded-lg bg-red-500/10 p-3 text-red-400">
            {error}
          </p>
        )}

        {loading ? (
          <p className="text-slate-400">Loading notifications...</p>
        ) : notifications.length === 0 ? (
          <div className="rounded-xl border border-slate-800 bg-slate-900 p-10 text-center">
            <h2 className="text-xl font-semibold">No notifications</h2>
            <p className="mt-2 text-slate-400">
              You're all caught up!
            </p>
          </div>
        ) : (
          <div className="space-y-4">
            {notifications.map(notification => (
              <div
                key={notification.id}
                className={`rounded-xl border p-5 ${
                  notification.is_read
                    ? 'border-slate-800 bg-slate-900'
                    : 'border-indigo-500/40 bg-indigo-500/5'
                }`}
              >
                <div className="flex flex-wrap items-start justify-between gap-4">
                  <div className="flex-1">
                    <div className="mb-2 flex items-center gap-2">
                      <h3 className="font-semibold">
                        {notification.title}
                      </h3>

                      {!notification.is_read && (
                        <span className="rounded-full bg-indigo-500/20 px-2 py-1 text-xs text-indigo-400">
                          Unread
                        </span>
                      )}
                    </div>

                    <p className="text-sm text-slate-300">
                      {notification.message}
                    </p>

                    <p className="mt-3 text-xs text-slate-500">
                      {new Date(notification.created_at).toLocaleString()}
                    </p>
                  </div>

                  <div className="flex gap-2">
                    {!notification.is_read && (
                      <button
                        onClick={() => handleMarkRead(notification.id)}
                        className="rounded-lg bg-indigo-600/10 px-3 py-2 text-sm text-indigo-400 hover:bg-indigo-600/20"
                      >
                        Mark Read
                      </button>
                    )}

                    <button
                      onClick={() => handleDelete(notification.id)}
                      className="rounded-lg bg-red-600/10 px-3 py-2 text-sm text-red-400 hover:bg-red-600/20"
                    >
                      Delete
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default Notifications
