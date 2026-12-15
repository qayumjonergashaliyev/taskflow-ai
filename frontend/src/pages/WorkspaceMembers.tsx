import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import {
  getWorkspaceMembers,
  addWorkspaceMember,
  updateWorkspaceMemberRole,
  type WorkspaceMember,
} from '../services/workspaces'

export default function WorkspaceMembers() {
  const { id } = useParams()
  const workspaceId = Number(id)

  const [members, setMembers] = useState<WorkspaceMember[]>([])
  const [userId, setUserId] = useState('')
  const [loading, setLoading] = useState(true)
  const [adding, setAdding] = useState(false)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  const token = localStorage.getItem('accessToken')

  const loadMembers = async () => {
    if (!token || !workspaceId) {
      setError('Invalid workspace or login session.')
      setLoading(false)
      return
    }

    try {
      const data = await getWorkspaceMembers(token, workspaceId)
      setMembers(data)
    } catch {
      setError('Failed to load workspace members.')
    } finally {
      setLoading(false)
    }
  }

  const handleRoleChange = async (
    memberId: number,
    role: 'ADMIN' | 'MEMBER'
    ) => {
    if (!token || !workspaceId) return

    try {
        await updateWorkspaceMemberRole(
        token,
        workspaceId,
        memberId,
        role
        )

        await loadMembers()
        setMessage('Member role updated successfully.')
        setError('')
    } catch (err: any) {
        setError(
        err.response?.data?.detail || 'Failed to update role.'
        )
        setMessage('')
    }
    }


  useEffect(() => {
    loadMembers()
  }, [id])

  const handleAddMember = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!token || !userId.trim()) return

    setAdding(true)
    setError('')
    setMessage('')

    try {
      await addWorkspaceMember(token, workspaceId, Number(userId))
      setUserId('')
      setMessage('Member added successfully.')
      await loadMembers()
    } catch (err: any) {
      setError(
        err.response?.data?.detail || 'Failed to add member.'
      )
    } finally {
      setAdding(false)
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 text-white p-8">
      <div className="max-w-5xl mx-auto">
        <div className="flex justify-between items-center mb-8">
          <div>
            <h1 className="text-3xl font-bold">Workspace Members</h1>
            <p className="text-slate-400 mt-2">
              Manage your workspace team.
            </p>
          </div>

          <Link
            to="/workspaces"
            className="text-indigo-400 hover:text-indigo-300"
          >
            Back to Workspaces
          </Link>
        </div>

        <form
          onSubmit={handleAddMember}
          className="bg-slate-900 border border-slate-800 rounded-xl p-6 mb-8 flex gap-3"
        >
          <input
            type="number"
            min="1"
            value={userId}
            onChange={(e) => setUserId(e.target.value)}
            placeholder="Enter user ID"
            className="flex-1 bg-slate-800 border border-slate-700 rounded-lg px-4 py-3 outline-none focus:border-indigo-500"
            required
          />

          <button
            type="submit"
            disabled={adding}
            className="bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 px-5 py-3 rounded-lg"
          >
            {adding ? 'Adding...' : 'Add Member'}
          </button>
        </form>

        {error && <p className="text-red-400 mb-4">{error}</p>}
        {message && <p className="text-green-400 mb-4">{message}</p>}

        <div className="bg-slate-900 border border-slate-800 rounded-xl p-6">
          <h2 className="text-xl font-semibold mb-5">
            Team Members ({members.length})
          </h2>

          {loading ? (
            <p className="text-slate-400">Loading members...</p>
          ) : members.length === 0 ? (
            <p className="text-slate-400">No members found.</p>
          ) : (
            <div className="space-y-3">
              {members.map((member) => (
                <div
                  key={member.id}
                  className="flex justify-between items-center bg-slate-800 rounded-lg p-4"
                >
                  <div>
                    <p className="font-medium">{member.username}</p>
                    <p className="text-slate-500 text-sm">
                      User ID: {member.user}
                    </p>
                  </div>

                  <select
                    value={member.role}
                    onChange={(e) =>
                        handleRoleChange(
                        member.id,
                        e.target.value as 'ADMIN' | 'MEMBER'
                        )
                    }
                    className="bg-slate-700 border border-slate-600 rounded-lg px-3 py-2 text-sm"
                    >
                    <option value="ADMIN">Admin</option>
                    <option value="MEMBER">Member</option>
                  </select>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
