
import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import {
  getTasks,
  getProjects,
  updateTask,
  type Task,
  type Project,
} from '../services/dashboard'

function EditTask() {
  const { id } = useParams()
  const navigate = useNavigate()
  const token = localStorage.getItem('accessToken') || ''

  const [projects, setProjects] = useState<Project[]>([])
  const [task, setTask] = useState<Task | null>(null)
  const [project, setProject] = useState('')
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [status, setStatus] = useState<Task['status']>('TODO')
  const [priority, setPriority] = useState<Task['priority']>('MEDIUM')
  const [dueDate, setDueDate] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const loadData = async () => {
      try {
        const [projectData, taskData] = await Promise.all([
          getProjects(token),
          getTasks(token),
        ])

        setProjects(projectData)

        const foundTask = taskData.results.find(
          (item: Task) => item.id === Number(id)
        )

        if (!foundTask) {
          setError('Task not found.')
          return
        }

        setTask(foundTask)
        setProject(String(foundTask.project))
        setTitle(foundTask.title)
        setDescription(foundTask.description || '')
        setStatus(foundTask.status)
        setPriority(foundTask.priority)
        setDueDate(foundTask.due_date ? foundTask.due_date.slice(0, 10) : '')
      } catch (err: any) {
        console.error('LOAD TASK ERROR:', err.response?.data || err.message)
        setError('Could not load task.')
      } finally {
        setLoading(false)
      }
    }

    loadData()
  }, [token, id])

  const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    if (!id) return

    setError('')

    try {
      await updateTask(token, Number(id), {
        project: Number(project),
        title,
        description,
        status,
        priority,
        due_date: dueDate || null,
      })

      navigate('/tasks')
    } catch (err: any) {
      console.error('UPDATE TASK ERROR:', err.response?.data || err.message)
      setError(
        err.response?.data?.detail || 'Could not update task.'
      )
    }
  }

  if (loading) {
    return <div className="min-h-screen bg-slate-950 p-8 text-white">Loading task...</div>
  }

  return (
    <div className="min-h-screen bg-slate-950 p-8 text-white">
      <div className="mx-auto max-w-2xl">
        <Link to="/tasks" className="text-indigo-400 hover:text-indigo-300">
          ← Back to Tasks
        </Link>

        <h1 className="mb-8 mt-6 text-3xl font-bold">Edit Task</h1>

        {error && (
          <p className="mb-5 rounded-lg bg-red-500/10 p-3 text-red-400">
            {error}
          </p>
        )}

        {task && (
          <form onSubmit={handleSubmit} className="space-y-5 rounded-2xl border border-slate-800 bg-slate-900 p-8">
            <div>
              <label className="mb-2 block text-sm text-slate-300">Project</label>
              <select
                required
                value={project}
                onChange={(e) => setProject(e.target.value)}
                className="w-full rounded-lg border border-slate-700 bg-slate-800 p-3"
              >
                {projects.map((p) => (
                  <option key={p.id} value={p.id}>{p.name}</option>
                ))}
              </select>
            </div>

            <div>
              <label className="mb-2 block text-sm text-slate-300">Title</label>
              <input
                required
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                className="w-full rounded-lg border border-slate-700 bg-slate-800 p-3"
              />
            </div>

            <div>
              <label className="mb-2 block text-sm text-slate-300">Description</label>
              <textarea
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                rows={4}
                className="w-full rounded-lg border border-slate-700 bg-slate-800 p-3"
              />
            </div>

            <div className="grid gap-5 sm:grid-cols-2">
              <div>
                <label className="mb-2 block text-sm text-slate-300">Status</label>
                <select
                  value={status}
                  onChange={(e) => setStatus(e.target.value as Task['status'])}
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
                  onChange={(e) => setPriority(e.target.value as Task['priority'])}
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
              className="w-full rounded-lg bg-indigo-600 p-3 font-semibold hover:bg-indigo-500"
            >
              Save Changes
            </button>
          </form>
        )}
      </div>
    </div>
  )
}

export default EditTask
