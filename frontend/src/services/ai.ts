
import api from './api'

export interface AIConversation {
  id: number
  title: string
  created_at: string
  updated_at: string
}

export interface AIMessage {
  id: number
  role: 'USER' | 'ASSISTANT' | 'SYSTEM' | 'TOOL'
  content: string
  created_at: string
}

export interface AIPlan {
  id: number
  title: string
  description: string
  actions: unknown[]
  status: 'PENDING' | 'APPROVED' | 'REJECTED' | 'EXECUTED'
  created_at: string
  updated_at: string
}

export interface AIActionLog {
  id: number
  action_type: string
  input_data: Record<string, unknown>
  output_data: Record<string, unknown>
  status: 'PENDING' | 'SUCCESS' | 'FAILED'
  error_message: string
  created_at: string
}

const authHeaders = (token: string) => ({
  headers: { Authorization: `Bearer ${token}` },
})

export const getConversations = async (token: string) => {
  const response = await api.get('ai/conversations/', authHeaders(token))
  return response.data.results ?? response.data
}

export const createConversation = async (
  token: string,
  title: string
) => {
  const response = await api.post(
    'ai/conversations/',
    { title },
    authHeaders(token)
  )
  return response.data
}

export const getMessages = async (
  token: string,
  conversationId: number
) => {
  const response = await api.get(
    `ai/conversations/${conversationId}/messages/`,
    authHeaders(token)
  )
  return response.data.results ?? response.data
}

export const sendMessage = async (
  token: string,
  conversationId: number,
  content: string
) => {
  const response = await api.post(
    `ai/conversations/${conversationId}/messages/`,
    { content },
    authHeaders(token)
  )
  return response.data
}

export const generatePlan = async (
  token: string,
  conversationId: number
) => {
  const response = await api.post(
    `ai/conversations/${conversationId}/generate-plan/`,
    {},
    authHeaders(token)
  )
  return response.data
}

export const getPlans = async (token: string) => {
  const response = await api.get('ai/plans/', authHeaders(token))
  return response.data.results ?? response.data
}

export const performPlanAction = async (
  token: string,
  planId: number,
  action: 'approve' | 'reject' | 'execute'
) => {
  const response = await api.post(
    `ai/plans/${planId}/${action}/`,
    {},
    authHeaders(token)
  )
  return response.data
}

export const getActionLogs = async (token: string) => {
  const response = await api.get('ai/action-logs/', authHeaders(token))
  return response.data.results ?? response.data
}
