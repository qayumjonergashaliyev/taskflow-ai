import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import {
  getProjects,
  updateProject,
  type Project,
} from '../services/dashboard'

function EditProject() {
  const { id } = useParams()
  const navigate = useNavigate()

  const [project, setProject] = useState<Project | null>(null)
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [status, setStatus] = useState<
    'ACTIVE' | 'COMPLETED' | 'ARCHIVED'
  >('ACTIVE')

  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    const loadProject = async () => {
      const token = localStorage.getItem('accessToken')

      if (!token) {
        navigate('/login')
        return
      }

      try {
        const projects = await getProjects(token)
        const found = projects.find(item => item.id === Number(id))

        if (!found) {
          setError('Project not found.')
          return
        }

        setProject(found)
        setName(found.name)
        setDescription(found.description || '')
        setStatus(found.status)
      } catch {
        setError('Could not load project.')
      } finally {
        setLoading(false)
      }
    }

    loadProject()
  }, [id, navigate])

  const handleSubmit = async (
    e: React.FormEvent<HTMLFormElement>
  ) => {
    e.preventDefault()

    const token = localStorage.getItem('accessToken')

    if (!token || !project) {
      navigate('/login')
      return
    }

    setSaving(true)
    setError('')

    try {
      await updateProject(token, project.id, {
        name,
        description,
        status,
      })

      navigate('/projects')
    } catch (err: any) {
      console.error('UPDATE PROJECT ERROR:', err.response?.data || err.message)
      setError(
        err.response?.data?.detail ||
        'Could not update project.'
      )
    } finally {
      setSaving(false)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-950 p-8 text-white">
        Loading project...
      </div>
    )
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
          <h1 className="mb-2 text-3xl font-bold">Edit Project</h1>
          <p className="mb-8 text-slate-400">
            Update your project information.
          </p>

          {error && (
            <p className="mb-5 rounded-lg bg-red-500/10 p-3 text-red-400">
              {error}
            </p>
          )}

          {project && (
            <form onSubmit={handleSubmit} className="space-y-6">
              <div>
                <label className="mb-2 block text-sm text-slate-300">
                  Project Name
                </label>
                <input
                  required
                  value={name}
                  onChange={e => setName(e.target.value)}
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
                  rows={4}
                  className="w-full rounded-lg border border-slate-700 bg-slate-800 px-4 py-3 outline-none focus:border-indigo-500"
                />
              </div>

              <div>
                <label className="mb-2 block text-sm text-slate-300">
                  Status
                </label>
                <select
                  value={status}
                  onChange={e =>
                    setStatus(e.target.value as typeof status)
                  }
                  className="w-full rounded-lg border border-slate-700 bg-slate-800 px-4 py-3 outline-none focus:border-indigo-500"
                >
                  <option value="ACTIVE">Active</option>
                  <option value="COMPLETED">Completed</option>
                  <option value="ARCHIVED">Archived</option>
                </select>
              </div>

              <button
                type="submit"
                disabled={saving}
                className="w-full rounded-lg bg-indigo-600 py-3 font-semibold hover:bg-indigo-500 disabled:opacity-50"
              >
                {saving ? 'Saving...' : 'Save Changes'}
              </button>
            </form>
          )}
        </div>
      </div>
    </div>
  )
}

export default EditProject