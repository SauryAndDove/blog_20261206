<script setup>
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '@/api/client'
import { setAuth, showToast } from '@/store/site'
import DoodleCard from '@/components/doodle/DoodleCard.vue'
import DoodleButton from '@/components/doodle/DoodleButton.vue'

const route = useRoute()
const router = useRouter()

const form = reactive({
  username: 'admin',
  password: '',
})
const submitting = ref(false)
const error = ref('')

async function handleLogin() {
  if (!form.username.trim() || !form.password) {
    error.value = '请输入用户名和密码'
    return
  }
  submitting.value = true
  error.value = ''
  try {
    const res = await api.login({
      username: form.username.trim(),
      password: form.password,
    })
    setAuth(res.data.token, res.data.user)
    showToast('登录成功')
    const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : '/admin'
    router.replace(redirect)
  } catch (err) {
    error.value = err.message || '登录失败'
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div class="login-page">
    <DoodleCard tape="center" pin="red" :interactive="false">
      <h1 class="doodle-heading-skew login-title">管理员登录</h1>

      <form class="login-form" @submit.prevent="handleLogin">
        <label class="field">
          <span class="doodle-label">用户名</span>
          <input v-model="form.username" type="text" class="scribble-input" autocomplete="username" />
        </label>

        <label class="field">
          <span class="doodle-label">密码</span>
          <input
            v-model="form.password"
            type="password"
            class="scribble-input"
            autocomplete="current-password"
            placeholder="请输入密码"
          />
        </label>

        <p v-if="error" class="error-text">{{ error }}</p>

        <div class="actions">
          <DoodleButton type="submit" variant="yellow" :disabled="submitting">
            {{ submitting ? '验证中…' : '进入后台 →' }}
          </DoodleButton>
        </div>
      </form>
    </DoodleCard>
  </div>
</template>

<style scoped>
.login-page {
  max-width: 480px;
  margin: 48px auto 0;
}

.login-title {
  font-size: var(--text-heading);
  margin-bottom: 28px;
}

.login-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.error-text {
  margin: 0;
  color: var(--color-marker-red);
  font-family: var(--font-sans);
  font-weight: 600;
}

.actions {
  margin-top: 8px;
}
</style>
