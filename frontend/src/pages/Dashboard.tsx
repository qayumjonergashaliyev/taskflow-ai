
import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { getCurrentUser } from '../services/auth'
import { getProjects, getTasks } from '../services/dashboard'
import type { Project, Task } from '../services/dashboard'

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
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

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

  const completedTasks = tasks.filter(task => task.status === 'DONE').length
  const pendingTasks = tasks.filter(task => task.status === 'TODO').length

  const statistics = [
    { title: 'Total Projects', value: projects.length },
    { title: 'Total Tasks', value: tasks.length },
    { title: 'Completed Tasks', value: completedTasks },
    { title: 'Pending Tasks', value: pendingTasks },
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
      <aside className="w-64 bg-slate-900 border-r border-slate-800 p-6 hidden md:block">
        <h1 className="text-2xl font-bold mb-10">
          TaskFlow <span className="text-indigo-500">AI</span>
        </h1>

        <nav className="space-y-3">
          <a href="/dashboard" className="block rounded-lg bg-indigo-600 px-4 py-3">
            Dashboard
          </a>
          <a href="#" className="block rounded-lg px-4 py-3 text-slate-400 hover:bg-slate-800">
            Projects
          </a>
          <a href="#" className="block rounded-lg px-4 py-3 text-slate-400 hover:bg-slate-800">
            My Tasks
          </a>
          <a href="#" className="block rounded-lg px-4 py-3 text-slate-400 hover:bg-slate-800">
            Calendar
          </a>
          <a href="#" className="block rounded-lg px-4 py-3 text-slate-400 hover:bg-slate-800">
            Notifications
          </a>
          <a href="#" className="block rounded-lg px-4 py-3 text-slate-400 hover:bg-slate-800">
            AI Assistant
          </a>
        </nav>

        <button
          onClick={handleLogout}
          className="mt-12 w-full rounded-lg border border-slate-700 px-4 py-3 text-slate-300 hover:bg-slate-800"
        >
          Logout
        </button>
      </aside>

      {/* Main Content */}
      <main className="flex-1 p-6 md:p-10">

        {/* Topbar */}
        <header className="flex justify-between items-center mb-10">
          <div>
            <h2 className="text-2xl font-bold">Dashboard</h2>
            <p className="text-slate-400 text-sm mt-1">
              Manage your work and track your progress.
            </p>
          </div>

          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-full bg-indigo-600 flex items-center justify-center font-bold">
              {user?.username.charAt(0).toUpperCase()}
            </div>
            <span className="text-slate-300 hidden sm:block">
              {user?.username}
            </span>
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
              <h3 className="text-3xl font-bold mt-3">{item.value}</h3>
            </div>
          ))}
        </section>

        {/* Recent Projects */}
        <section className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
          <div className="flex justify-between items-center mb-6">
            <h3 className="text-xl font-semibold">Recent Projects</h3>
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
                  className="flex justify-between items-center border-b border-slate-800 pb-4 last:border-0"
                >
                  <div>
                    <h4 className="font-medium">{project.name}</h4>
                    <p className="text-sm text-slate-400 mt-1">
                      {project.description || 'No description'}
                    </p>
                  </div>

                  <span className="text-xs rounded-full bg-indigo-500/10 text-indigo-400 px-3 py-1">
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
