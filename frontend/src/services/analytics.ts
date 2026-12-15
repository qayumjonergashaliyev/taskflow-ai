import api from './api'

export interface TaskStatistics {
  total: number
  todo: number
  in_progress: number
  review: number
  completed: number
}

export interface ProjectStatistics {
  total: number
  active: number
  completed: number
  archived: number
}

export interface AnalyticsOverview {
  tasks: TaskStatistics
  projects: ProjectStatistics
  completion_rate: number
}

export const getAnalyticsOverview = async (
  token: string,
  workspaceId?: number
): Promise<AnalyticsOverview> => {
  const response = await api.get('analytics/overview/', {
    headers: {
      Authorization: `Bearer ${token}`,
    },
    params: workspaceId ? { workspace_id: workspaceId } : {},
  })

  return response.data
}
