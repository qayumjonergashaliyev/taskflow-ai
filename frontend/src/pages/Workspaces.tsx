
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  getWorkspaces,
  createWorkspace,
  type Workspace,
} from '../services/workspaces'

export default function Workspaces() {
  const [workspaces, setWorkspaces] = useState<Workspace[]>([])
  const [name, setName] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [creating, setCreating] = useState(false)

  const token = localStorage.getItem('accessToken')

  const loadWorkspaces = async () => {
    if (!token) {
      setError('Please log in first.')
      setLoading(false)
      return
    }

    try {
      const data = await getWorkspaces(token)
      setWorkspaces(Array.isArray(data) ? data : data.results || [])
    } catch {
      setError('Failed to load workspaces.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadWorkspaces()
  }, [])

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!token || !name.trim()) return

    setCreating(true)
    setError('')

    try {
      await createWorkspace(token, { name: name.trim() })
      setName('')
      await loadWorkspaces()
    } catch {
      setError('Failed to create workspace.')
    } finally {
      setCreating(false)
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 text-white p-8">
      <div className="max-w-5xl mx-auto">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold">Workspaces</h1>
            <p className="text-slate-400 mt-2">
              Manage your team workspaces.
            </p>
          </div>

          <Link
            to="/dashboard"
            className="text-indigo-400 hover:text-indigo-300"
          >
            Back to Dashboard
          </Link>
        </div>

        <form
          onSubmit={handleCreate}
          className="bg-slate-900 border border-slate-800 rounded-xl p-6 mb-8 flex gap-3"
        >
          <input
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Workspace name"
            className="flex-1 bg-slate-800 border border-slate-700 rounded-lg px-4 py-3 outline-none focus:border-indigo-500"
            required
          />

          <button
            type="submit"
            disabled={creating}
            className="bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 px-5 py-3 rounded-lg font-medium"
          >
            {creating ? 'Creating...' : 'Create'}
          </button>
        </form>

        {error && (
          <p className="text-red-400 mb-4">{error}</p>
        )}

        {loading ? (
          <p className="text-slate-400">Loading workspaces...</p>
        ) : workspaces.length === 0 ? (
          <p className="text-slate-400">No workspaces yet.</p>
        ) : (
          <div className="grid md:grid-cols-2 gap-4">
            {workspaces.map((workspace) => (
              <div
                key={workspace.id}
                className="bg-slate-900 border border-slate-800 rounded-xl p-6"
              >
                <h2 className="text-xl font-semibold">
                  {workspace.name}
                </h2>
                <p className="text-slate-400 text-sm mt-2">
                  Created: {new Date(workspace.created_at).toLocaleDateString()}
                </p>
                <p className="text-slate-500 text-sm mt-1">
                  Workspace ID: {workspace.id}
                </p>
                <Link
                    to={`/workspaces/${workspace.id}/members`}
                    className="inline-block mt-4 text-indigo-400 hover:text-indigo-300"
                    >
                    View Members →
                </Link>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
