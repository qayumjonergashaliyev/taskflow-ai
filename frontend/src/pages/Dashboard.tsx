
import { Link, useNavigate } from 'react-router-dom'
import { useEffect, useState } from 'react'

import { getCurrentUser } from '../services/auth'
import { getProjects, getTasks } from '../services/dashboard'
import type { Project, Task } from '../services/dashboard'
import { getUnreadNotifications } from '../services/notifications'

import {
  getAnalyticsOverview,
  type AnalyticsOverview,
} from '../services/analytics'

interface User {
  id: number
  username: string
  email: string
  avatar: string | null
}

function Dashboard() {
  const navigate = useNavigate()

  const [user, setUser] = useState<User | null>(null)
  const [projects, setProjects] = useState<Project[]>([])
  const [tasks, setTasks] = useState<Task[]>([])
  const [analytics, setAnalytics] = useState<AnalyticsOverview | null>(null)

  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [unreadCount, setUnreadCount] = useState(0)

  useEffect(() => {
    const fetchDashboard = async () => {
      const token = localStorage.getItem('accessToken')

      if (!token) {
        navigate('/login')
        return
      }

      try {
        const [userData, projectData, taskData] = await Promise.all([
          getCurrentUser(token),
          getProjects(token),
          getTasks(token),
        ])

        setUser(userData)
        setProjects(projectData)
        setTasks(taskData.results)

        // Analytics is optional so its failure won't log the user out.
        try {
          const analyticsData = await getAnalyticsOverview(token)
          setAnalytics(analyticsData)
        } catch (analyticsError) {
          console.error('Analytics error:', analyticsError)
        }

      } catch (err) {
        console.error('Dashboard error:', err)
        setError('Unable to load dashboard data.')

        localStorage.removeItem('accessToken')
        localStorage.removeItem('refreshToken')
        navigate('/login')
      } finally {
        setLoading(false)
      }
    }

    fetchDashboard()
  }, [navigate])

  useEffect(() => {
    const token = localStorage.getItem('accessToken')

    if (!token) return

    getUnreadNotifications(token)
      .then(data => {
        const notifications = Array.isArray(data)
          ? data
          : data.results || []

        setUnreadCount(notifications.length)
      })
      .catch(err => {
        console.error('NOTIFICATION COUNT ERROR:', err)
      })
  }, [])

  const handleLogout = () => {
    localStorage.removeItem('accessToken')
    localStorage.removeItem('refreshToken')
    navigate('/login')
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-950 flex items-center justify-center text-white">
        Loading dashboard...
      </div>
    )
  }

  if (error) {
    return (
      <div className="min-h-screen bg-slate-950 flex items-center justify-center text-red-400">
        {error}
      </div>
    )
  }

  const completedTasks = tasks.filter(
    task => task.status === 'DONE'
  ).length

  const pendingTasks = tasks.filter(
    task => task.status === 'TODO'
  ).length

  const totalTasks = analytics?.tasks.total ?? tasks.length

  const completionRate = analytics?.completion_rate ??
    (tasks.length > 0
      ? (completedTasks / tasks.length) * 100
      : 0)

  const statistics = [
    {
      title: 'Total Projects',
      value: analytics?.projects.total ?? projects.length,
    },
    {
      title: 'Total Tasks',
      value: totalTasks,
    },
    {
      title: 'Completed Tasks',
      value: analytics?.tasks.completed ?? completedTasks,
    },
    {
      title: 'Pending Tasks',
      value: analytics?.tasks.todo ?? pendingTasks,
    },
  ]

  const taskStatus = [
    {
      label: 'To Do',
      value: analytics?.tasks.todo ??
        tasks.filter(task => task.status === 'TODO').length,
      color: 'bg-slate-400',
    },
    {
      label: 'In Progress',
      value: analytics?.tasks.in_progress ??
        tasks.filter(task => task.status === 'IN_PROGRESS').length,
      color: 'bg-blue-500',
    },
    {
      label: 'Review',
      value: analytics?.tasks.review ??
        tasks.filter(task => task.status === 'REVIEW').length,
      color: 'bg-amber-500',
    },
    {
      label: 'Completed',
      value: analytics?.tasks.completed ?? completedTasks,
      color: 'bg-emerald-500',
    },
  ]

  const recentProjects = [...projects]
    .sort(
      (a, b) =>
        new Date(b.created_at).getTime() -
        new Date(a.created_at).getTime()
    )
    .slice(0, 5)

  return (
    <div className="min-h-screen bg-slate-950 text-white flex">

      {/* Sidebar */}
      <aside className="w-64 bg-slate-900 border-r border-slate-800 p-6 hidden md:block shrink-0">
        <h1 className="text-2xl font-bold mb-10">
          TaskFlow <span className="text-indigo-500">AI</span>
        </h1>

        <nav className="space-y-3">
          <Link
            to="/dashboard"
            className="block rounded-lg bg-indigo-600 px-4 py-3"
          >
            Dashboard
          </Link>

          <Link
            to="/projects"
            className="block rounded-lg px-4 py-3 text-slate-400 hover:bg-slate-800 hover:text-white"
          >
            Projects
          </Link>

          <Link
            to="/tasks"
            className="block rounded-lg px-4 py-3 text-slate-400 hover:bg-slate-800 hover:text-white"
          >
            My Tasks
          </Link>

          <Link
            to="/notifications"
            className="block rounded-lg px-4 py-3 text-slate-400 hover:bg-slate-800 hover:text-white"
          >
            Notifications
          </Link>

          <Link
            to="/analytics"
            className="block rounded-lg px-4 py-3 text-slate-400 hover:bg-slate-800 hover:text-white"
          >
            Analytics
          </Link>
          <Link
            to="/ai-assistant"
            className="flex items-center gap-3 px-4 py-3 rounded-xl text-slate-300 hover:bg-slate-800 hover:text-white transition"
          >
            <span>🤖</span>
            <span>AI Assistant</span>
          </Link>

          <Link
            to="/workspaces"
            className="block rounded-lg px-4 py-3 text-slate-400 hover:bg-slate-800 hover:text-white"
          >
            Workspaces
          </Link>
        </nav>

        <button
          onClick={handleLogout}
          className="mt-12 w-full rounded-lg border border-slate-700 px-4 py-3 text-slate-300 hover:bg-slate-800"
        >
          Logout
        </button>
      </aside>

      {/* Main Content */}
      <main className="flex-1 min-w-0 p-6 md:p-10">

        {/* Topbar */}
        <header className="flex justify-between items-center mb-10">
          <div>
            <h2 className="text-2xl font-bold">Dashboard</h2>
            <p className="mt-1 text-sm text-slate-400">
              Manage your work and track your progress.
            </p>
          </div>

          <div className="flex items-center gap-5">

            <Link
              to="/notifications"
              className="relative rounded-lg bg-slate-800 p-3 text-slate-300 transition hover:bg-slate-700 hover:text-white"
              title="Notifications"
            >
              <svg
                xmlns="http://www.w3.org/2000/svg"
                width="22"
                height="22"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9" />
                <path d="M10 21h4" />
              </svg>

              {unreadCount > 0 && (
                <span className="absolute -right-1 -top-1 flex h-5 min-w-5 items-center justify-center rounded-full bg-red-500 px-1 text-xs font-bold text-white">
                  {unreadCount > 9 ? '9+' : unreadCount}
                </span>
              )}
            </Link>

            <Link
              to="/profile"
              className="flex items-center gap-3 rounded-xl p-2 hover:bg-slate-800 transition"
            >
              <div className="flex h-10 w-10 items-center justify-center rounded-full bg-indigo-600 font-bold">
                {user?.username.charAt(0).toUpperCase()}
              </div>

              <span className="hidden text-slate-300 sm:block">
                {user?.username}
              </span>
            </Link>

          </div>
        </header>

        {/* Welcome */}
        <section className="mb-10">
          <h2 className="text-3xl font-bold">
            Welcome back, {user?.username}!
          </h2>
          <p className="text-slate-400 mt-2">
            Here's what's happening with your projects today.
          </p>
        </section>

        {/* Statistics */}
        <section className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-5 mb-10">
          {statistics.map((item) => (
            <div
              key={item.title}
              className="rounded-2xl border border-slate-800 bg-slate-900 p-6"
            >
              <p className="text-slate-400 text-sm">{item.title}</p>
              <h3 className="text-3xl font-bold mt-3">
                {item.value}
              </h3>
            </div>
          ))}
        </section>

        {/* Analytics Overview */}
        <section className="grid grid-cols-1 lg:grid-cols-2 gap-5 mb-10">

          {/* Completion Rate */}
          <div className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
            <div className="flex justify-between items-center gap-4">
              <div>
                <h3 className="text-xl font-semibold">
                  Task Progress
                </h3>
                <p className="text-sm text-slate-400 mt-1">
                  Overall completion rate
                </p>
              </div>

              <span className="text-3xl font-bold text-indigo-400">
                {completionRate.toFixed(1)}%
              </span>
            </div>

            <div className="mt-6 h-3 rounded-full bg-slate-800 overflow-hidden">
              <div
                className="h-full rounded-full bg-indigo-500 transition-all"
                style={{
                  width: `${Math.min(100, Math.max(0, completionRate))}%`,
                }}
              />
            </div>

            <p className="mt-3 text-sm text-slate-400">
              {analytics?.tasks.completed ?? completedTasks} of {totalTasks} tasks completed
            </p>
          </div>

          {/* Task Status */}
          <div className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
            <h3 className="text-xl font-semibold mb-5">
              Task Status
            </h3>

            <div className="space-y-4">
              {taskStatus.map(item => (
                <div key={item.label}>
                  <div className="flex justify-between text-sm mb-2">
                    <span className="text-slate-400">
                      {item.label}
                    </span>
                    <span className="font-semibold">
                      {item.value}
                    </span>
                  </div>

                  <div className="h-2 rounded-full bg-slate-800 overflow-hidden">
                    <div
                      className={`h-full rounded-full ${item.color}`}
                      style={{
                        width: `${
                          totalTasks > 0
                            ? (item.value / totalTasks) * 100
                            : 0
                        }%`,
                      }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>

        </section>

        {/* Detailed Analytics Link */}
        <section className="mb-10">
          <Link
            to="/analytics"
            className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-indigo-700"
          >
            View Detailed Analytics →
          </Link>
        </section>

        {/* Recent Projects */}
        <section className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
          <div className="flex justify-between items-center mb-6">
            <h3 className="text-xl font-semibold">
              Recent Projects
            </h3>

            <Link
              to="/projects"
              className="text-sm text-indigo-400 hover:text-indigo-300"
            >
              View all →
            </Link>
          </div>

          {recentProjects.length === 0 ? (
            <p className="text-slate-400 text-sm">
              No projects found. Create your first project!
            </p>
          ) : (
            <div className="space-y-4">
              {recentProjects.map((project) => (
                <div
                  key={project.id}
                  className="flex justify-between items-center gap-4 border-b border-slate-800 pb-4 last:border-0"
                >
                  <div className="min-w-0">
                    <h4 className="font-medium">
                      {project.name}
                    </h4>
                    <p className="text-sm text-slate-400 mt-1">
                      {project.description || 'No description'}
                    </p>
                  </div>

                  <span className="shrink-0 text-xs rounded-full bg-indigo-500/10 text-indigo-400 px-3 py-1">
                    {project.status}
                  </span>
                </div>
              ))}
            </div>
          )}
        </section>

      </main>
    </div>
  )
}

export default Dashboard
