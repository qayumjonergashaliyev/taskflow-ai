import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'

import Login from './pages/Login'
import Register from './pages/Register'
import Dashboard from './pages/Dashboard'
import Projects from './pages/Projects'
import CreateProject from './pages/CreateProject'
import EditProject from './pages/EditProject'
import Tasks from './pages/Tasks'
import CreateTask from './pages/CreateTask'
import EditTask from './pages/EditTask'
import Notifications from './pages/Notifications'
import Workspaces from './pages/Workspaces'
import WorkspaceMembers from './pages/WorkspaceMembers'
import Comments from './pages/Comments'
import TaskAttachments from './pages/TaskAttachments'
import Analytics from './pages/Analytics'
import AIAssistant from './pages/AIAssistant'
import Profile from './pages/Profile'

import ProtectedRoute from './components/ProtectedRoute'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Navigate to="/dashboard" replace />} />

        {/* Public routes */}
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />

        {/* Protected routes */}
        <Route element={<ProtectedRoute />}>
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/projects" element={<Projects />} />
          <Route path="/projects/create" element={<CreateProject />} />
          <Route path="/projects/:id/edit" element={<EditProject />} />
          <Route path="/tasks" element={<Tasks />} />
          <Route path="/tasks/create" element={<CreateTask />} />
          <Route path="/tasks/:id/edit" element={<EditTask />} />
          <Route path="/notifications" element={<Notifications />} />
          <Route path="/workspaces" element={<Workspaces />} />
          <Route path="/workspaces/:id/members" element={<WorkspaceMembers />} />
          <Route path="/tasks/:id/comments" element={<Comments />} />
          <Route path="/tasks/:id/attachments" element={<TaskAttachments />} />
          <Route path="/analytics" element={<Analytics />} />
          <Route path="/ai-assistant" element={<AIAssistant />} />
          <Route path="/profile" element={<Profile />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

export default App
