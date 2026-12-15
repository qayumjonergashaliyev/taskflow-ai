
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  getTasks,
  updateTaskStatus,
  deleteTask,
  type Task,
} from '../services/dashboard'

function Tasks() {
  const [tasks, setTasks] = useState<Task[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [statusFilter, setStatusFilter] = useState('ALL')
  const [priorityFilter, setPriorityFilter] = useState('ALL')

  useEffect(() => {
    const loadTasks = async () => {
      const token = localStorage.getItem('accessToken')

      if (!token) {
        setError('Please log in first.')
        setLoading(false)
        return
      }

      try {
        const data = await getTasks(token)
        setTasks(data.results)
      } catch {
        setError('Could not load tasks.')
      } finally {
        setLoading(false)
      }
    }

    loadTasks()
  }, [])

  const handleDelete = async (taskId: number) => {
    const confirmed = window.confirm(
        'Are you sure you want to delete this task?'
    )

    if (!confirmed) return

    const token = localStorage.getItem('accessToken')
    if (!token) return

    try {
        await deleteTask(token, taskId)

        setTasks(prev => prev.filter(task => task.id !== taskId))
    } catch (err: any) {
        console.error('DELETE TASK ERROR:', err.response?.data || err.message)
        setError('Could not delete task.')
    }
    }

  const handleStatusChange = async (
    taskId: number,
    newStatus: Task['status']
    ) => {
    const token = localStorage.getItem('accessToken')
    if (!token) return

    try {
        await updateTaskStatus(token, taskId, newStatus)

        setTasks(prev =>
        prev.map(task =>
            task.id === taskId
            ? { ...task, status: newStatus }
            : task
        )
        )
    } catch (err: any) {
        console.error('STATUS UPDATE ERROR:', err.response?.data || err.message)
        setError('Could not update task status.')
    }
    }

  const filteredTasks = tasks.filter(task => {
    const matchesStatus =
      statusFilter === 'ALL' || task.status === statusFilter

    const matchesPriority =
      priorityFilter === 'ALL' || task.priority === priorityFilter

    return matchesStatus && matchesPriority
  })

  const statusColors: Record<string, string> = {
    TODO: 'bg-slate-700 text-slate-200',
    IN_PROGRESS: 'bg-blue-500/20 text-blue-400',
    REVIEW: 'bg-yellow-500/20 text-yellow-400',
    DONE: 'bg-green-500/20 text-green-400',
  }

  const priorityColors: Record<string, string> = {
    LOW: 'text-slate-400',
    MEDIUM: 'text-blue-400',
    HIGH: 'text-orange-400',
    URGENT: 'text-red-400',
  }

  return (
    <div className="min-h-screen bg-slate-950 p-8 text-white">
      <div className="mx-auto max-w-7xl">

        <div className="mb-8 flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold">Tasks</h1>
            <p className="mt-2 text-slate-400">
              Manage and track your tasks.
            </p>
          </div>

          <div className="flex gap-3">
            <Link
              to="/dashboard"
              className="rounded-lg bg-slate-800 px-4 py-2 hover:bg-slate-700"
            >
              Dashboard
            </Link>

            <Link
              to="/tasks/create"
              className="rounded-lg bg-indigo-600 px-4 py-2 hover:bg-indigo-500"
            >
              + New Task
            </Link>
          </div>
        </div>

        <div className="mb-6 flex flex-wrap gap-4">
          <select
            value={statusFilter}
            onChange={e => setStatusFilter(e.target.value)}
            className="rounded-lg border border-slate-700 bg-slate-900 px-4 py-3"
          >
            <option value="ALL">All Statuses</option>
            <option value="TODO">To Do</option>
            <option value="IN_PROGRESS">In Progress</option>
            <option value="REVIEW">Review</option>
            <option value="DONE">Done</option>
          </select>

          <select
            value={priorityFilter}
            onChange={e => setPriorityFilter(e.target.value)}
            className="rounded-lg border border-slate-700 bg-slate-900 px-4 py-3"
          >
            <option value="ALL">All Priorities</option>
            <option value="LOW">Low</option>
            <option value="MEDIUM">Medium</option>
            <option value="HIGH">High</option>
            <option value="URGENT">Urgent</option>
          </select>
        </div>

        {loading ? (
          <p className="text-slate-400">Loading tasks...</p>
        ) : error ? (
          <p className="text-red-400">{error}</p>
        ) : filteredTasks.length === 0 ? (
          <div className="rounded-xl border border-slate-800 bg-slate-900 p-8 text-center">
            <p className="text-slate-300">No tasks found.</p>
          </div>
        ) : (
          <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-900">
            <table className="w-full text-left">
              <thead className="border-b border-slate-800 text-sm text-slate-400">
                <tr>
                  <th className="p-4">Task</th>
                  <th className="p-4">Project</th>
                  <th className="p-4">Status</th>
                  <th className="p-4">Priority</th>
                  <th className="p-4">Due Date</th>
                </tr>
              </thead>

              <tbody>
                {filteredTasks.map(task => (
                    <tr
                    key={task.id}
                    className="border-b border-slate-800 last:border-0 hover:bg-slate-800/50"
                    >
                    <td className="p-4 font-medium">
                        {task.title}
                    </td>

                    <td className="p-4 text-slate-400">
                        {task.project_name}
                    </td>

                    <td className="p-4">
                    <select
                        value={task.status}
                        onChange={e =>
                        handleStatusChange(task.id, e.target.value as Task['status'])
                        }
                        className={`rounded-lg border border-slate-700 bg-slate-800 px-3 py-2 text-xs ${statusColors[task.status]}`}
                    >
                        <option value="TODO">To Do</option>
                        <option value="IN_PROGRESS">In Progress</option>
                        <option value="REVIEW">Review</option>
                        <option value="DONE">Done</option>
                    </select>
                    </td>

                    <td className={`p-4 text-sm font-medium ${priorityColors[task.priority]}`}>
                        {task.priority}
                    </td>

                    <td className="p-4 text-sm text-slate-400">
                        {task.due_date
                        ? new Date(task.due_date).toLocaleDateString()
                        : 'No deadline'}
                    </td>

                    <td className="p-4">
                    <div className="flex items-center gap-3">
                        <Link to={`/tasks/${task.id}/attachments`}>
                          Attachments
                        </Link>
                        <Link
                        to={`/tasks/${task.id}/comments`}
                        className="text-indigo-400 hover:text-indigo-300"
                        >
                        Comments
                        </Link>
                        <Link
                        to={`/tasks/${task.id}/edit`}
                        className="rounded-lg bg-indigo-600/10 px-3 py-2 text-sm font-medium text-indigo-400 hover:bg-indigo-600/20"
                        >
                        Edit
                        </Link>

                        <button
                        onClick={() => handleDelete(task.id)}
                        className="rounded-lg bg-red-600/10 px-3 py-2 text-sm font-medium text-red-400 hover:bg-red-600/20"
                        >
                        Delete
                        </button>
                    </div>
                    </td>
                    </tr>
                ))}
                </tbody>
            </table>
          </div>
        )}

      </div>
    </div>
  )
}

export default Tasks
