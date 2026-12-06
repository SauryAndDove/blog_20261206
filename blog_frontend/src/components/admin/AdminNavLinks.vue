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
  url: '',
  category: '常用',
  description: '',
  icon: '',
  sort_order: 0,
})

function resetForm() {
  editingId.value = ''
  form.title = ''
  form.url = ''
  form.category = '常用'
  form.description = ''
  form.icon = ''
  form.sort_order = 0
}

async function fetchList() {
  loading.value = true
  try {
    const res = await api.getNavLinks()
    items.value = res.data.items || []
  } finally {
    loading.value = false
  }
}

function startEdit(item) {
  editingId.value = item._id
  form.title = item.title
  form.url = item.url
  form.category = item.category || '常用'
  form.description = item.description || ''
  form.icon = item.icon || ''
  form.sort_order = item.sort_order || 0
}

async function handleSubmit() {
  if (!form.title.trim() || !form.url.trim()) {
    showToast('名称和链接不能为空', 'error')
    return
  }
  try {
    const payload = { ...form }
    if (editingId.value) {
      await api.updateNavLink(editingId.value, payload)
      showToast('导航已更新')
    } else {
      await api.createNavLink(payload)
      showToast('导航已添加')
    }
    resetForm()
    fetchList()
  } catch (err) {
    showToast(err.message, 'error')
  }
}

async function handleDelete(id) {
  if (!window.confirm('确认删除该导航链接？')) return
  try {
    await api.deleteNavLink(id)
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
      <input v-model="form.title" class="scribble-input" placeholder="网站名称（必填）" />
      <input v-model="form.url" class="scribble-input" placeholder="链接地址 https://...（必填）" />
      <input v-model="form.category" class="scribble-input" placeholder="分类（如：开发工具）" />
      <input v-model="form.icon" class="scribble-input" placeholder="图标 URL（可选）" />
      <input v-model="form.description" class="scribble-input span-2" placeholder="一句话简介（可选）" />
      <div class="form-actions span-2">
        <input
          v-model.number="form.sort_order"
          type="number"
          class="scribble-input order-input"
          placeholder="排序"
        />
        <DoodleButton type="submit" size="sm" variant="yellow">
          {{ editingId ? '保存修改' : '+ 添加导航' }}
        </DoodleButton>
        <DoodleButton v-if="editingId" size="sm" @click="resetForm">取消编辑</DoodleButton>
      </div>
    </form>

    <div v-if="loading" class="doodle-empty">加载中…</div>
    <div v-else-if="!items.length" class="doodle-empty">暂无导航链接</div>

    <div v-else class="list">
      <div v-for="item in items" :key="item._id" class="row">
        <div>
          <div class="row-title">
            {{ item.title }}
            <span class="doodle-meta">[{{ item.category }}]</span>
          </div>
          <div class="doodle-meta">{{ item.url }}</div>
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

.form-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
}

.order-input {
  width: 120px;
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
