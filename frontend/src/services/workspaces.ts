import api from './api'

export interface Workspace {
  id: number
  name: string
  owner: number
  created_at: string
}

export interface WorkspaceMember {
  id: number
  user: number
  username: string
  role: string
  joined_at: string
}

export const getWorkspaces = async (token: string) => {
  const response = await api.get('workspaces/', {
    headers: { Authorization: `Bearer ${token}` },
  })
  return response.data
}

export const createWorkspace = async (
  token: string,
  data: { name: string }
) => {
  const response = await api.post('workspaces/', data, {
    headers: { Authorization: `Bearer ${token}` },
  })
  return response.data
}

export const getWorkspaceMembers = async (
  token: string,
  workspaceId: number
) => {
  const response = await api.get(
    `workspaces/${workspaceId}/members/`,
    {
      headers: { Authorization: `Bearer ${token}` },
    }
  )
  return response.data
}


export const addWorkspaceMember = async (
  token: string,
  workspaceId: number,
  userId: number
) => {
  const response = await api.post(
    `workspaces/${workspaceId}/members/`,
    { user: userId },
    {
      headers: { Authorization: `Bearer ${token}` },
    }
  )

  return response.data
}


export const updateWorkspaceMemberRole = async (
  token: string,
  workspaceId: number,
  memberId: number,
  role: 'ADMIN' | 'MEMBER'
) => {
  const response = await api.patch(
    `workspaces/${workspaceId}/members/${memberId}/role/`,
    { role },
    {
      headers: { Authorization: `Bearer ${token}` },
    }
  )

  return response.data
}
