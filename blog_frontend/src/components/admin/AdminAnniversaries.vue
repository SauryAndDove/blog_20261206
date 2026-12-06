<script setup>
import { onMounted, reactive, ref } from 'vue'
import { api } from '@/api/client'
import { showToast } from '@/store/site'
import DoodleButton from '@/components/doodle/DoodleButton.vue'

const items = ref([])
const loading = ref(false)
const editingId = ref('')

const form = reactive({
  title: '',
  date: '',
  mode: 'countup',
  description: '',
  is_pinned: false,
})

function resetForm() {
  editingId.value = ''
  form.title = ''
  form.date = ''
  form.mode = 'countup'
  form.description = ''
  form.is_pinned = false
}

async function fetchList() {
  loading.value = true
  try {
    const res = await api.getAnniversaries()
    items.value = res.data.items || []
  } finally {
    loading.value = false
  }
}

function startEdit(item) {
  editingId.value = item._id
  form.title = item.title
  form.date = item.date
  form.mode = item.mode || 'countup'
  form.description = item.description || ''
  form.is_pinned = Boolean(item.is_pinned)
}

async function handleSubmit() {
  if (!form.title.trim() || !form.date) {
    showToast('标题和日期不能为空', 'error')
    return
  }
  try {
    const payload = { ...form }
    if (editingId.value) {
      await api.updateAnniversary(editingId.value, payload)
      showToast('纪念日已更新')
    } else {
      await api.createAnniversary(payload)
      showToast('纪念日已添加')
    }
    resetForm()
    fetchList()
  } catch (err) {
    showToast(err.message, 'error')
  }
}

async function handleDelete(id) {
  if (!window.confirm('确认删除这条纪念日？')) return
  try {
    await api.deleteAnniversary(id)
    showToast('已删除')
    fetchList()
  } catch (err) {
    showToast(err.message, 'error')
  }
}

onMounted(fetchList)
</script>

<template>
  <div class="admin-panel">
    <form class="form-grid" @submit.prevent="handleSubmit">
      <input v-model="form.title" class="scribble-input" placeholder="纪念日名称（必填）" />
      <input v-model="form.date" type="date" class="scribble-input" />
      <select v-model="form.mode" class="scribble-select">
        <option value="countup">正计时（已过去多少天）</option>
        <option value="countdown">倒计时（距离那天还有多少天）</option>
        <option value="annual">每年纪念（自动算下一次周年）</option>
      </select>
      <label class="pin-check">
        <input v-model="form.is_pinned" type="checkbox" />
        <span class="doodle-label">置顶显示</span>
      </label>
      <input v-model="form.description" class="scribble-input span-2" placeholder="备注说明（可选）" />
      <div class="form-actions span-2">
        <DoodleButton type="submit" size="sm" variant="yellow">
          {{ editingId ? '保存修改' : '+ 添加纪念日' }}
        </DoodleButton>
        <DoodleButton v-if="editingId" size="sm" @click="resetForm">取消编辑</DoodleButton>
      </div>
    </form>

    <div v-if="loading" class="doodle-empty">加载中…</div>
    <div v-else-if="!items.length" class="doodle-empty">暂无纪念日</div>

    <div v-else class="list">
      <div v-for="item in items" :key="item._id" class="row">
        <div>
          <div class="row-title">
            {{ item.title }}
            <span v-if="item.is_pinned" class="doodle-meta">[置顶]</span>
          </div>
          <div class="doodle-meta">{{ item.date }} · {{ item.mode }}</div>
        </div>
        <div class="row-actions">
          <DoodleButton size="sm" variant="teal" @click="startEdit(item)">编辑</DoodleButton>
          <DoodleButton size="sm" variant="danger" @click="handleDelete(item._id)">删除</DoodleButton>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.form-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 14px;
  padding-bottom: 28px;
  border-bottom: 2px dashed var(--color-ink);
  margin-bottom: 24px;
}

.span-2 {
  grid-column: span 2;
}

.pin-check {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 0 8px;
}

.form-actions {
  display: flex;
  gap: 12px;
}

.row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  padding: 16px 0;
  border-bottom: 2px dashed var(--color-ink);
}

.row-title {
  font-family: var(--font-sans);
  font-weight: 800;
  font-size: 18px;
}

.row-actions {
  display: flex;
  gap: 10px;
}

@media (max-width: 640px) {
  .form-grid {
    grid-template-columns: 1fr;
  }
  .span-2 {
    grid-column: span 1;
  }
}
</style>
