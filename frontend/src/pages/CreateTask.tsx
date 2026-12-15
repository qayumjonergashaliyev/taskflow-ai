import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { getProjects, createTask, type Project } from '../services/dashboard'

function CreateTask() {
  const navigate = useNavigate()
  const token = localStorage.getItem('accessToken') || ''

  const [projects, setProjects] = useState<Project[]>([])
  const [project, setProject] = useState('')
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [status, setStatus] = useState<'TODO' | 'IN_PROGRESS' | 'REVIEW' | 'DONE'>('TODO')
  const [priority, setPriority] = useState<'LOW' | 'MEDIUM' | 'HIGH' | 'URGENT'>('MEDIUM')
  const [dueDate, setDueDate] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    getProjects(token)
      .then(setProjects)
      .catch(() => setError('Could not load projects.'))
  }, [token])

  const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      await createTask(token, {
        project: Number(project),
        title,
        description,
        status,
        priority,
        due_date: dueDate || null,
      })

      navigate('/tasks')
    } catch (err: any) {
      console.error('CREATE TASK ERROR:', err.response?.data || err.message)
      setError(
        err.response?.data?.detail || 'Could not create task. Check the console.'
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 p-8 text-white">
      <div className="mx-auto max-w-2xl">
        <Link to="/tasks" className="text-indigo-400 hover:text-indigo-300">
          ← Back to Tasks
        </Link>

        <h1 className="mb-8 mt-6 text-3xl font-bold">Create New Task</h1>

        <form onSubmit={handleSubmit} className="space-y-5 rounded-2xl border border-slate-800 bg-slate-900 p-8">
          {error && (
            <p className="rounded-lg bg-red-500/10 p-3 text-red-400">
              {error}
            </p>
          )}

          <div>
            <label className="mb-2 block text-sm text-slate-300">Project</label>
            <select
              required
              value={project}
              onChange={(e) => setProject(e.target.value)}
              className="w-full rounded-lg border border-slate-700 bg-slate-800 p-3"
            >
              <option value="">Select a project</option>
              {projects.map((p) => (
                <option key={p.id} value={p.id}>{p.name}</option>
              ))}
            </select>
            {projects.length === 0 && (
              <p className="mt-2 text-sm text-amber-400">
                Create a project before adding a task.
              </p>
            )}
          </div>

          <div>
            <label className="mb-2 block text-sm text-slate-300">Title</label>
            <input
              required
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="w-full rounded-lg border border-slate-700 bg-slate-800 p-3"
              placeholder="Enter task title"
            />
          </div>

          <div>
            <label className="mb-2 block text-sm text-slate-300">Description</label>
            <textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="w-full rounded-lg border border-slate-700 bg-slate-800 p-3"
              rows={4}
              placeholder="Describe the task..."
            />
          </div>

          <div className="grid gap-5 sm:grid-cols-2">
            <div>
              <label className="mb-2 block text-sm text-slate-300">Status</label>
              <select
                value={status}
                onChange={(e) => setStatus(e.target.value as typeof status)}
                className="w-full rounded-lg border border-slate-700 bg-slate-800 p-3"
              >
                <option value="TODO">To Do</option>
                <option value="IN_PROGRESS">In Progress</option>
                <option value="REVIEW">Review</option>
                <option value="DONE">Done</option>
              </select>
            </div>

            <div>
              <label className="mb-2 block text-sm text-slate-300">Priority</label>
              <select
                value={priority}
                onChange={(e) => setPriority(e.target.value as typeof priority)}
                className="w-full rounded-lg border border-slate-700 bg-slate-800 p-3"
              >
                <option value="LOW">Low</option>
                <option value="MEDIUM">Medium</option>
                <option value="HIGH">High</option>
                <option value="URGENT">Urgent</option>
              </select>
            </div>
          </div>

          <div>
            <label className="mb-2 block text-sm text-slate-300">Due Date</label>
            <input
              type="date"
              value={dueDate}
              onChange={(e) => setDueDate(e.target.value)}
              className="w-full rounded-lg border border-slate-700 bg-slate-800 p-3"
            />
          </div>

          <button
            type="submit"
            disabled={loading || projects.length === 0}
            className="w-full rounded-lg bg-indigo-600 p-3 font-semibold hover:bg-indigo-500 disabled:opacity-50"
          >
            {loading ? 'Creating...' : 'Create Task'}
          </button>
        </form>
      </div>
    </div>
  )
}

export default CreateTask