
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { getAnalyticsOverview, type AnalyticsOverview } from '../services/analytics'
import { getWorkspaces, type Workspace } from '../services/dashboard'

export default function Analytics() {
  const token = localStorage.getItem('accessToken') || ''

  const [data, setData] = useState<AnalyticsOverview | null>(null)
  const [workspaces, setWorkspaces] = useState<Workspace[]>([])
  const [workspaceId, setWorkspaceId] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    getWorkspaces(token)
      .then(setWorkspaces)
      .catch(() => setError('Could not load workspaces.'))
  }, [])

  useEffect(() => {
    setLoading(true)
    setError('')

    getAnalyticsOverview(
      token,
      workspaceId ? Number(workspaceId) : undefined
    )
      .then(setData)
      .catch(() => setError('Could not load analytics data.'))
      .finally(() => setLoading(false))
  }, [workspaceId])

  const taskStats = [
    { label: 'To Do', value: data?.tasks.todo ?? 0, color: 'bg-slate-400' },
    { label: 'In Progress', value: data?.tasks.in_progress ?? 0, color: 'bg-blue-500' },
    { label: 'Review', value: data?.tasks.review ?? 0, color: 'bg-amber-500' },
    { label: 'Completed', value: data?.tasks.completed ?? 0, color: 'bg-emerald-500' },
  ]

  const projectStats = [
    { label: 'Active', value: data?.projects.active ?? 0, color: 'bg-blue-500' },
    { label: 'Completed', value: data?.projects.completed ?? 0, color: 'bg-emerald-500' },
    { label: 'Archived', value: data?.projects.archived ?? 0, color: 'bg-slate-400' },
  ]

  const StatCard = ({ title, value, icon, description }: {
    title: string
    value: number
    icon: string
    description: string
  }) => (
    <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="flex items-center justify-between">
        <p className="text-sm font-medium text-slate-500">{title}</p>
        <span className="text-2xl">{icon}</span>
      </div>
      <p className="mt-4 text-3xl font-bold text-slate-900">{value}</p>
      <p className="mt-1 text-xs text-slate-400">{description}</p>
    </div>
  )

  const totalTasks = data?.tasks.total ?? 0
  const completionRate = data?.completion_rate ?? 0

  return (
    <div className="min-h-screen bg-slate-50 px-4 py-8 sm:px-8">
      <div className="mx-auto max-w-6xl">
        <Link to="/dashboard" className="mb-6 inline-block text-sm text-slate-500 hover:text-blue-600">
          ← Back to Dashboard
        </Link>

        <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
          <div>
            <p className="text-sm font-semibold text-blue-600">WORKSPACE INSIGHTS</p>
            <h1 className="mt-2 text-3xl font-bold text-slate-900">Analytics</h1>
            <p className="mt-2 text-sm text-slate-500">
              Track your tasks, projects and productivity.
            </p>
          </div>

          <select
            value={workspaceId}
            onChange={(e) => setWorkspaceId(e.target.value)}
            className="rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-700 outline-none focus:border-blue-500"
          >
            <option value="">All workspaces</option>
            {workspaces.map((workspace) => (
              <option key={workspace.id} value={workspace.id}>
                {workspace.name}
              </option>
            ))}
          </select>
        </div>

        {error && (
          <p className="mb-5 rounded-xl bg-red-50 p-4 text-sm text-red-600">
            {error}
          </p>
        )}

        {loading ? (
          <div className="rounded-2xl bg-white p-12 text-center text-slate-500">
            Loading analytics...
          </div>
        ) : data && (
          <>
            <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
              <StatCard title="Total Tasks" value={data.tasks.total} icon="📋" description="All tasks in scope" />
              <StatCard title="Completed Tasks" value={data.tasks.completed} icon="✅" description="Successfully completed" />
              <StatCard title="Total Projects" value={data.projects.total} icon="📁" description="Projects in scope" />
              <StatCard title="Completion Rate" value={completionRate} icon="📈" description="Percentage of completed tasks" />
            </div>

            <div className="mt-6 grid gap-6 lg:grid-cols-2">
              <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                <h2 className="text-lg font-bold text-slate-900">Task statistics</h2>
                <p className="mt-1 text-sm text-slate-500">Task status breakdown</p>

                <div className="mt-6 space-y-5">
                  {taskStats.map((item) => {
                    const percent = totalTasks
                      ? (item.value / totalTasks) * 100
                      : 0

                    return (
                      <div key={item.label}>
                        <div className="mb-2 flex justify-between text-sm">
                          <span className="font-medium text-slate-600">{item.label}</span>
                          <span className="font-semibold text-slate-900">{item.value}</span>
                        </div>
                        <div className="h-2.5 overflow-hidden rounded-full bg-slate-100">
                          <div
                            className={`h-full rounded-full ${item.color}`}
                            style={{ width: `${percent}%` }}
                          />
                        </div>
                      </div>
                    )
                  })}
                </div>
              </div>

              <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                <h2 className="text-lg font-bold text-slate-900">Project statistics</h2>
                <p className="mt-1 text-sm text-slate-500">Project status breakdown</p>

                <div className="mt-6 space-y-5">
                  {projectStats.map((item) => {
                    const total = data.projects.total
                    const percent = total ? (item.value / total) * 100 : 0

                    return (
                      <div key={item.label}>
                        <div className="mb-2 flex justify-between text-sm">
                          <span className="font-medium text-slate-600">{item.label}</span>
                          <span className="font-semibold text-slate-900">{item.value}</span>
                        </div>
                        <div className="h-2.5 overflow-hidden rounded-full bg-slate-100">
                          <div
                            className={`h-full rounded-full ${item.color}`}
                            style={{ width: `${percent}%` }}
                          />
                        </div>
                      </div>
                    )
                  })}
                </div>
              </div>
            </div>

            <div className="mt-6 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
              <div className="flex flex-wrap items-center justify-between gap-4">
                <div>
                  <h2 className="text-lg font-bold text-slate-900">Overall completion</h2>
                  <p className="mt-1 text-sm text-slate-500">
                    Completed tasks compared to total tasks.
                  </p>
                </div>
                <p className="text-3xl font-bold text-emerald-600">
                  {completionRate.toFixed(2)}%
                </p>
              </div>

              <div className="mt-5 h-4 overflow-hidden rounded-full bg-slate-100">
                <div
                  className="h-full rounded-full bg-emerald-500 transition-all"
                  style={{ width: `${Math.min(100, Math.max(0, completionRate))}%` }}
                />
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  )
}
