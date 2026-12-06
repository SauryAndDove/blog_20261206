import { reactive } from 'vue'
import { api } from '@/api/client'

const TOKEN_KEY = 'zen_blog_token'

export const siteStore = reactive({
  token: localStorage.getItem(TOKEN_KEY) || '',
  user: null,
  settings: {
    blog_name: '秋刀鱼的博客站',
    author_bio: '',
    github_url: '',
    notice: '',
    email: '',
    icp: '',
  },
  toast: {
    visible: false,
    message: '',
    type: 'info',
  },
})

let toastTimer = null

export function showToast(message, type = 'info') {
  siteStore.toast.message = message
  siteStore.toast.type = type
  siteStore.toast.visible = true
  clearTimeout(toastTimer)
  toastTimer = setTimeout(() => {
    siteStore.toast.visible = false
  }, 2600)
}

export async function loadSettings() {
  try {
    const res = await api.getSettings()
    if (res.data) {
      Object.assign(siteStore.settings, res.data)
      if (res.data.blog_name) {
        document.title = res.data.blog_name
      }
    }
  } catch {
    // 保留默认站点设置
  }
}

export async function loadCurrentUser() {
  if (!siteStore.token) return
  try {
    const res = await api.getMe()
    siteStore.user = res.data
  } catch {
    clearAuth()
  }
}

export function setAuth(token, user) {
  siteStore.token = token
  siteStore.user = user
  localStorage.setItem(TOKEN_KEY, token)
}

export function clearAuth() {
  siteStore.token = ''
  siteStore.user = null
  localStorage.removeItem(TOKEN_KEY)
}

window.addEventListener('auth:expired', () => {
  clearAuth()
})
