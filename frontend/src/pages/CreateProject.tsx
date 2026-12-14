import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  getWorkspaces,
  createProject,
  type Workspace,
} from '../services/dashboard'

function CreateProject() {
  const navigate = useNavigate()

  const [workspaces, setWorkspaces] = useState<Workspace[]>([])
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [workspace, setWorkspace] = useState('')
  const [status, setStatus] = useState<'ACTIVE' | 'COMPLETED' | 'ARCHIVED'>('ACTIVE')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    const loadWorkspaces = async () => {
      const token = localStorage.getItem('accessToken')

      if (!token) {
        navigate('/login')
        return
      }

      try {
        const data = await getWorkspaces(token)
        setWorkspaces(data)

        if (data.length > 0) {
          setWorkspace(String(data[0].id))
        }
      } catch {
        setError('Could not load workspaces.')
      }
    }

    loadWorkspaces()
  }, [navigate])

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    setError('')

    const token = localStorage.getItem('accessToken')

    if (!token) {
      navigate('/login')
      return
    }

    if (!workspace) {
      setError('Please select a workspace.')
      return
    }

    setLoading(true)

    try {
      await createProject(token, {
        name,
        description,
        workspace: Number(workspace),
        status,
      })

      navigate('/projects')
    } catch (err: any) {
      console.error('CREATE PROJECT ERROR:', err.response?.data || err.message)
      setError(
        err.response?.data?.detail ||
        'Could not create project. Please check your information.'
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 p-8 text-white">
      <div className="mx-auto max-w-2xl">
        <button
          onClick={() => navigate('/projects')}
          className="mb-6 text-sm text-slate-400 hover:text-white"
        >
          ← Back to Projects
        </button>

        <div className="rounded-2xl border border-slate-800 bg-slate-900 p-8">
          <h1 className="mb-2 text-3xl font-bold">Create Project</h1>
          <p className="mb-8 text-slate-400">
            Add a new project to your workspace.
          </p>

          {error && (
            <div className="mb-5 rounded-lg bg-red-500/10 p-3 text-sm text-red-400">
              {error}
            </div>
          )}

          {workspaces.length === 0 ? (
            <div className="rounded-lg bg-slate-800 p-4 text-slate-300">
              No workspaces found. Create a workspace before creating a project.
            </div>
          ) : (
            <form onSubmit={handleSubmit} className="space-y-6">
              <div>
                <label className="mb-2 block text-sm text-slate-300">
                  Project Name
                </label>
                <input
                  required
                  value={name}
                  onChange={e => setName(e.target.value)}
                  placeholder="Enter project name"
                  className="w-full rounded-lg border border-slate-700 bg-slate-800 px-4 py-3 outline-none focus:border-indigo-500"
                />
              </div>

              <div>
                <label className="mb-2 block text-sm text-slate-300">
                  Description
                </label>
                <textarea
                  value={description}
                  onChange={e => setDescription(e.target.value)}
                  placeholder="Describe your project"
                  rows={4}
                  className="w-full rounded-lg border border-slate-700 bg-slate-800 px-4 py-3 outline-none focus:border-indigo-500"
                />
              </div>

              <div>
                <label className="mb-2 block text-sm text-slate-300">
                  Workspace
                </label>
                <select
                  required
                  value={workspace}
                  onChange={e => setWorkspace(e.target.value)}
                  className="w-full rounded-lg border border-slate-700 bg-slate-800 px-4 py-3 outline-none focus:border-indigo-500"
                >
                  {workspaces.map(item => (
                    <option key={item.id} value={item.id}>
                      {item.name}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="mb-2 block text-sm text-slate-300">
                  Status
                </label>
                <select
                  value={status}
                  onChange={e => setStatus(e.target.value as typeof status)}
                  className="w-full rounded-lg border border-slate-700 bg-slate-800 px-4 py-3 outline-none focus:border-indigo-500"
                >
                  <option value="ACTIVE">Active</option>
                  <option value="COMPLETED">Completed</option>
                  <option value="ARCHIVED">Archived</option>
                </select>
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full rounded-lg bg-indigo-600 py-3 font-semibold transition hover:bg-indigo-500 disabled:opacity-50"
              >
                {loading ? 'Creating...' : 'Create Project'}
              </button>
            </form>
          )}
        </div>
      </div>
    </div>
  )
}

export default CreateProject