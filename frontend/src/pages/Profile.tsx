import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { getCurrentUser } from '../services/auth'

interface User {
  id: number
  username: string
  email: string
  avatar: string | null
}

export default function Profile() {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const token = localStorage.getItem('accessToken')

  useEffect(() => {
    const loadProfile = async () => {
      if (!token) {
        setError('Please log in first.')
        setLoading(false)
        return
      }

      try {
        const data = await getCurrentUser(token)
        setUser(data)
      } catch {
        setError('Failed to load profile.')
      } finally {
        setLoading(false)
      }
    }

    loadProfile()
  }, [])

  const copyUserId = async () => {
    if (!user) return

    try {
      await navigator.clipboard.writeText(String(user.id))
      alert('User ID copied!')
    } catch {
      setError('Could not copy User ID.')
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-950 text-white flex items-center justify-center">
        Loading profile...
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-slate-950 text-white p-8">
      <div className="max-w-3xl mx-auto">
        <div className="flex justify-between items-center mb-8">
          <div>
            <h1 className="text-3xl font-bold">My Profile</h1>
            <p className="text-slate-400 mt-2">
              View your account information.
            </p>
          </div>

          <Link
            to="/dashboard"
            className="bg-slate-800 hover:bg-slate-700 px-5 py-3 rounded-xl"
          >
            ← Dashboard
          </Link>
        </div>

        {error && (
          <p className="text-red-400 mb-4">{error}</p>
        )}

        {user && (
          <div className="bg-slate-900 border border-slate-800 rounded-2xl p-8">
            <div className="flex items-center gap-5 mb-8">
              <div className="w-20 h-20 rounded-full bg-indigo-600 flex items-center justify-center text-3xl font-bold">
                {user.username.charAt(0).toUpperCase()}
              </div>

              <div>
                <h2 className="text-2xl font-bold">
                  {user.username}
                </h2>
                <p className="text-slate-400">
                  TaskFlow Member
                </p>
              </div>
            </div>

            <div className="space-y-5">
              <div className="bg-slate-800 rounded-xl p-4">
                <p className="text-slate-400 text-sm mb-1">
                  Username
                </p>
                <p className="font-medium">{user.username}</p>
              </div>

              <div className="bg-slate-800 rounded-xl p-4">
                <p className="text-slate-400 text-sm mb-1">
                  Email
                </p>
                <p className="font-medium">{user.email}</p>
              </div>

              <div className="bg-indigo-600/10 border border-indigo-500/30 rounded-xl p-5">
                <p className="text-indigo-300 text-sm mb-2">
                  Your User ID
                </p>

                <div className="flex justify-between items-center gap-3">
                  <p className="text-3xl font-bold">
                    {user.id}
                  </p>

                  <button
                    onClick={copyUserId}
                    className="bg-indigo-600 hover:bg-indigo-500 px-4 py-2 rounded-lg"
                  >
                    Copy ID
                  </button>
                </div>

                <p className="text-slate-400 text-xs mt-3">
                  Share this ID with your workspace administrator
                  to be added to a workspace.
                </p>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
