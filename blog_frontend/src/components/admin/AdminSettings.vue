<script setup>
import { onMounted, reactive, ref } from 'vue'
import { api } from '@/api/client'
import { loadSettings, showToast } from '@/store/site'
import DoodleButton from '@/components/doodle/DoodleButton.vue'

const savingSettings = ref(false)
const savingPassword = ref(false)

const settingsForm = reactive({
  blog_name: '秋刀鱼的博客站',
})

const pwForm = reactive({
  old_password: '',
  new_password: '',
  confirm_password: '',
})

async function fetchSettings() {
  const res = await api.getSettings()
  if (res.data?.blog_name) {
    settingsForm.blog_name = res.data.blog_name
  }
}

async function handleSaveSettings() {
  savingSettings.value = true
  try {
    await api.updateSettings({ blog_name: settingsForm.blog_name })
    await loadSettings()
    showToast('站点标题已保存')
  } catch (err) {
    showToast(err.message, 'error')
  } finally {
    savingSettings.value = false
  }
}

async function handleChangePassword() {
  if (!pwForm.old_password || !pwForm.new_password) {
    showToast('请填写原密码和新密码', 'error')
    return
  }
  if (pwForm.new_password !== pwForm.confirm_password) {
    showToast('两次输入的新密码不一致', 'error')
    return
  }
  savingPassword.value = true
  try {
    await api.changePassword({
      old_password: pwForm.old_password,
      new_password: pwForm.new_password,
    })
    pwForm.old_password = ''
    pwForm.new_password = ''
    pwForm.confirm_password = ''
    showToast('密码修改成功')
  } catch (err) {
    showToast(err.message, 'error')
  } finally {
    savingPassword.value = false
  }
}

onMounted(fetchSettings)
</script>

<template>
  <div class="settings-panel">
    <section class="settings-block">
      <h2 class="doodle-heading-skew">站点标题</h2>
      <form class="form-stack" @submit.prevent="handleSaveSettings">
        <label class="field">
          <span class="doodle-label">博客名称</span>
          <input v-model="settingsForm.blog_name" class="scribble-input" />
        </label>
        <div>
          <DoodleButton type="submit" size="sm" variant="yellow" :disabled="savingSettings">
            {{ savingSettings ? '保存中…' : '保存标题' }}
          </DoodleButton>
        </div>
      </form>
    </section>

    <section class="settings-block">
      <h2 class="doodle-heading-skew">修改密码</h2>
      <form class="form-stack" @submit.prevent="handleChangePassword">
        <label class="field">
          <span class="doodle-label">原密码</span>
          <input v-model="pwForm.old_password" type="password" class="scribble-input" />
        </label>
        <label class="field">
          <span class="doodle-label">新密码（至少 6 位）</span>
          <input v-model="pwForm.new_password" type="password" class="scribble-input" />
        </label>
        <label class="field">
          <span class="doodle-label">确认新密码</span>
          <input v-model="pwForm.confirm_password" type="password" class="scribble-input" />
        </label>
        <div>
          <DoodleButton type="submit" size="sm" variant="teal" :disabled="savingPassword">
            {{ savingPassword ? '提交中…' : '更新密码' }}
          </DoodleButton>
        </div>
      </form>
    </section>
  </div>
</template>

<style scoped>
.settings-panel {
  display: flex;
  flex-direction: column;
  gap: 48px;
  max-width: 520px;
}

.settings-block h2 {
  font-size: var(--text-subheading);
  margin-bottom: 20px;
  padding-bottom: 8px;
  border-bottom: 2px dashed var(--color-ink);
}

.form-stack {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
</style>
