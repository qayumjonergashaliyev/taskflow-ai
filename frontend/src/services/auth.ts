import api from './api'

interface LoginData {
  username: string
  password: string
}

interface RegisterData {
  username: string
  email: string
  password: string
}

export const loginUser = async (data: LoginData) => {
    
  const response = await api.post('auth/login/', data)
  return response.data
}

export const registerUser = async (data: RegisterData) => {
  const response = await api.post('auth/register/', data)
  return response.data
}

export const getCurrentUser = async (accessToken: string) => {
  const response = await api.get('auth/me/', {
    headers: {
      Authorization: `Bearer ${accessToken}`,
    },
  })

  return response.data
}
