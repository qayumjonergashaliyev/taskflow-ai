import api from './api'

export interface Project {
  id: number
  name: string
  description: string
  status: 'ACTIVE' | 'COMPLETED' | 'ARCHIVED'
  created_at: string
}

export interface Task {
  id: number
  title: string
  status: 'TODO' | 'IN_PROGRESS' | 'REVIEW' | 'DONE'
  priority: 'LOW' | 'MEDIUM' | 'HIGH' | 'URGENT'
  project_name: string
  due_date: string | null
}

export interface Workspace {
  id: number
  name: string
  owner: number
  created_at: string
}

export const getProjects = async (accessToken: string) => {
  const response = await api.get<Project[]>('projects/', {
    headers: {
      Authorization: `Bearer ${accessToken}`,
    },
  })

  return response.data
}

export const getTasks = async (accessToken: string) => {
  const response = await api.get('tasks/', {
    headers: {
      Authorization: `Bearer ${accessToken}`,
    },
    params: {
      page_size: 100,
    },
  })

  return response.data
}

export const getWorkspaces = async (accessToken: string) => {
  const response = await api.get<Workspace[]>('workspaces/', {
    headers: {
      Authorization: `Bearer ${accessToken}`,
    },
  })

  return response.data
}

export const createProject = async (
  accessToken: string,
  data: {
    workspace: number
    name: string
    description: string
    status: 'ACTIVE' | 'COMPLETED' | 'ARCHIVED'
  }
) => {
  const response = await api.post('projects/', data, {
    headers: {
      Authorization: `Bearer ${accessToken}`,
    },
  })

  return response.data
}

export const updateProject = async (
  accessToken: string,
  projectId: number,
  data: {
    name: string
    description: string
    status: 'ACTIVE' | 'COMPLETED' | 'ARCHIVED'
  }
) => {
  const response = await api.patch(
    `projects/${projectId}/`,
    data,
    {
      headers: {
        Authorization: `Bearer ${accessToken}`,
      },
    }
  )

  return response.data
}

export const deleteProject = async (
  accessToken: string,
  projectId: number
) => {
  const response = await api.delete(`projects/${projectId}/`, {
    headers: {
      Authorization: `Bearer ${accessToken}`,
    },
  })

  return response.data
}

export const createTask = async (
  accessToken: string,
  data: {
    project: number
    title: string
    description: string
    status: 'TODO' | 'IN_PROGRESS' | 'REVIEW' | 'DONE'
    priority: 'LOW' | 'MEDIUM' | 'HIGH' | 'URGENT'
    due_date: string | null
  }
) => {
  const response = await api.post('tasks/', data, {
    headers: {
      Authorization: `Bearer ${accessToken}`,
    },
  })

  return response.data
}

export const updateTask = async (
  accessToken: string,
  taskId: number,
  data: {
    project: number
    title: string
    description: string
    status: 'TODO' | 'IN_PROGRESS' | 'REVIEW' | 'DONE'
    priority: 'LOW' | 'MEDIUM' | 'HIGH' | 'URGENT'
    due_date: string | null
  }
) => {
  const response = await api.patch(`tasks/${taskId}/`, data, {
    headers: {
      Authorization: `Bearer ${accessToken}`,
    },
  })

  return response.data
}


export const updateTaskStatus = async (
  accessToken: string,
  taskId: number,
  status: 'TODO' | 'IN_PROGRESS' | 'REVIEW' | 'DONE'
) => {
  const response = await api.patch(
    `tasks/${taskId}/status/`,
    { status },
    {
      headers: {
        Authorization: `Bearer ${accessToken}`,
      },
    }
  )

  return response.data
}


export const deleteTask = async (
  accessToken: string,
  taskId: number
) => {
  const response = await api.delete(`tasks/${taskId}/`, {
    headers: {
      Authorization: `Bearer ${accessToken}`,
    },
  })

  return response.data
}

