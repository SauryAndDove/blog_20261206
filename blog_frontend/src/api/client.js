import axios from 'axios'

const TOKEN_KEY = 'zen_blog_token'

export const http = axios.create({
  baseURL: '/api',
  timeout: 15000,
})

http.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY)
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

http.interceptors.response.use(
  (res) => res.data,
  (err) => {
    const status = err.response?.status
    const message = err.response?.data?.message || err.message || '请求失败'
    if (status === 401) {
      localStorage.removeItem(TOKEN_KEY)
      window.dispatchEvent(new CustomEvent('auth:expired'))
    }
    return Promise.reject(new Error(message))
  }
)

export const api = {
  // Auth
  login: (payload) => http.post('/auth/login', payload),
  getMe: () => http.get('/auth/me'),
  changePassword: (payload) => http.put('/auth/password', payload),
  updateProfile: (payload) => http.put('/auth/profile', payload),

  // Settings
  getSettings: () => http.get('/settings'),
  updateSettings: (payload) => http.put('/settings', payload),

  // Articles
  getArticles: (params) => http.get('/articles', { params }),
  getArticlesMeta: () => http.get('/articles/meta'),
  getArticlesArchive: () => http.get('/articles/archive'),
  getArticleDetail: (id) => http.get(`/articles/${id}`),
  getAdminArticles: (params) => http.get('/articles/admin', { params }),
  getAdminArticleDetail: (id) => http.get(`/articles/admin/${id}`),
  createArticle: (payload) => http.post('/articles', payload),
  updateArticle: (id, payload) => http.put(`/articles/${id}`, payload),
  deleteArticle: (id) => http.delete(`/articles/${id}`),
  restoreArticle: (id) => http.post(`/articles/${id}/restore`),
  permanentDeleteArticle: (id) => http.delete(`/articles/${id}/permanent`),

  // Upload
  uploadImage: (file) => {
    const form = new FormData()
    form.append('file', file)
    return http.post('/upload/image', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },

  // Nav Links
  getNavLinks: (params) => http.get('/nav-links', { params }),
  createNavLink: (payload) => http.post('/nav-links', payload),
  updateNavLink: (id, payload) => http.put(`/nav-links/${id}`, payload),
  deleteNavLink: (id) => http.delete(`/nav-links/${id}`),

  // Anniversaries
  getAnniversaries: () => http.get('/anniversaries'),
  createAnniversary: (payload) => http.post('/anniversaries', payload),
  updateAnniversary: (id, payload) => http.put(`/anniversaries/${id}`, payload),
  deleteAnniversary: (id) => http.delete(`/anniversaries/${id}`),

  // Photos
  getPhotos: (params) => http.get('/photos', { params }),
  createPhoto: (payload) => http.post('/photos', payload),
  updatePhoto: (id, payload) => http.put(`/photos/${id}`, payload),
  deletePhoto: (id) => http.delete(`/photos/${id}`),
}
