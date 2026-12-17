
import axios, { AxiosHeaders } from 'axios'

const BASE_URL = 'http://127.0.0.1:8000/api/v1/'

const api = axios.create({
  baseURL: BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Bitta umumiy refresh jarayoni
let refreshPromise: Promise<string> | null = null

// Har bir so'rovga access token qo'shish
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('accessToken')

  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }

  return config
})

// 401 bo'lsa tokenni yangilash
api.interceptors.response.use(
  (response) => response,

  async (error) => {
    const originalRequest = error.config as typeof error.config & {
      _retry?: boolean
    }

    if (
      error.response?.status === 401 &&
      originalRequest &&
      !originalRequest._retry &&
      !originalRequest.url?.includes('auth/token/refresh/')
    ) {
      originalRequest._retry = true

      const refreshToken = localStorage.getItem('refreshToken')

      if (!refreshToken) {
        localStorage.removeItem('accessToken')
        localStorage.removeItem('refreshToken')
        window.location.href = '/login'
        return Promise.reject(error)
      }

      // Agar refresh allaqachon boshlangan bo'lsa, uni kutamiz
      if (!refreshPromise) {
        refreshPromise = axios
          .post(`${BASE_URL}auth/token/refresh/`, {
            refresh: refreshToken,
          })
          .then((response) => {
            const newAccessToken = response.data.access
            const newRefreshToken = response.data.refresh

            localStorage.setItem('accessToken', newAccessToken)

            if (newRefreshToken) {
              localStorage.setItem('refreshToken', newRefreshToken)
            }

            console.log('TOKEN REFRESH SUCCESS')

            return newAccessToken
          })
          .catch((refreshError) => {
            console.error('TOKEN REFRESH FAILED')

            localStorage.removeItem('accessToken')
            localStorage.removeItem('refreshToken')

            window.location.href = '/login'

            throw refreshError
          })
          .finally(() => {
            refreshPromise = null
          })
      }

      try {
        const newAccessToken = await refreshPromise

        originalRequest.headers = AxiosHeaders.from(
          originalRequest.headers
        )

        originalRequest.headers.set(
          'Authorization',
          `Bearer ${newAccessToken}`
        )

        // Avvalgi so'rovni qayta yuborish
        return api(originalRequest)
      } catch (refreshError) {
        return Promise.reject(refreshError)
      }
    }

    return Promise.reject(error)
  }
)

export default api
