import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { getProjects, deleteProject, type Project } from '../services/dashboard'


function Projects() {
  const [projects, setProjects] = useState<Project[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [filter, setFilter] = useState('ALL')
  const handleDelete = async (projectId: number) => {
    const confirmed = window.confirm(
        'Are you sure you want to delete this project?'
    )

    if (!confirmed) return

    const token = localStorage.getItem('accessToken')

    if (!token) {
        setError('Please log in first.')
        return
    }

    try {
        await deleteProject(token, projectId)

        setProjects(prev =>
        prev.filter(project => project.id !== projectId)
        )
    } catch (err: any) {
        console.error('DELETE PROJECT ERROR:', err.response?.data || err.message)
        setError('Could not delete project.')
    }
    }

  useEffect(() => {
    const loadProjects = async () => {
      const token = localStorage.getItem('accessToken')

      if (!token) {
        setError('Please log in first.')
        setLoading(false)
        return
      }

      try {
        const data = await getProjects(token)
        setProjects(data)
      } catch {
        setError('Could not load projects.')
      } finally {
        setLoading(false)
      }
    }

    loadProjects()
  }, [])

  const filteredProjects =
    filter === 'ALL'
      ? projects
      : projects.filter(project => project.status === filter)

  return (
    <div className="min-h-screen bg-slate-950 p-8 text-white">
      <div className="mx-auto max-w-6xl">
        <div className="mb-8 flex items-center justify-between">
        <div>
            <h1 className="text-3xl font-bold">Projects</h1>
            <p className="mt-2 text-slate-400">
            Manage and track your projects.
            </p>
        </div>

        <div className="flex gap-3">
            <Link
            to="/dashboard"
            className="rounded-lg bg-slate-800 px-4 py-2 hover:bg-slate-700"
            >
            Back to Dashboard
            </Link>

            <Link
            to="/projects/create"
            className="rounded-lg bg-indigo-600 px-4 py-2 font-medium hover:bg-indigo-500"
            >
            + New Project
            </Link>
        </div>
        </div>

        <div className="mb-6 flex gap-3">
          {['ALL', 'ACTIVE', 'COMPLETED', 'ARCHIVED'].map(status => (
            <button
              key={status}
              onClick={() => setFilter(status)}
              className={`rounded-lg px-4 py-2 text-sm ${
                filter === status
                  ? 'bg-indigo-600 text-white'
                  : 'bg-slate-800 text-slate-300'
              }`}
            >
              {status}
            </button>
          ))}
        </div>

        {loading ? (
          <p className="text-slate-400">Loading projects...</p>
        ) : error ? (
          <p className="text-red-400">{error}</p>
        ) : filteredProjects.length === 0 ? (
          <div className="rounded-xl border border-slate-800 bg-slate-900 p-8 text-center">
            <p className="text-slate-300">No projects found.</p>
          </div>
        ) : (
          <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
            {filteredProjects.map(project => (
              <div
                key={project.id}
                className="rounded-xl border border-slate-800 bg-slate-900 p-6"
              >
                <div className="mb-4 flex items-center justify-between">
                  <span className="text-xs text-indigo-400">
                    PROJECT #{project.id}
                  </span>
                  <span className="rounded-full bg-slate-800 px-3 py-1 text-xs">
                    {project.status}
                  </span>
                </div>

                <h2 className="text-xl font-semibold">
                  {project.name}
                </h2>

                <p className="mt-2 min-h-12 text-sm text-slate-400">
                  {project.description || 'No description provided.'}
                </p>

                <p className="mt-5 text-xs text-slate-500">
                  Created: {new Date(project.created_at).toLocaleDateString()}
                </p>
                <Link
                    to={`/projects/${project.id}/edit`}
                    className="mt-4 inline-block rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium hover:bg-indigo-500"
                    >
                    Edit Project
                </Link>
                <button
                    onClick={() => handleDelete(project.id)}
                    className="mt-4 ml-3 rounded-lg bg-red-600 px-4 py-2 text-sm font-medium hover:bg-red-500"
                    >
                    Delete Project
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default Projects