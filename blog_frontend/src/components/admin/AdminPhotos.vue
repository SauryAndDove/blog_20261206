<script setup>
import { onMounted, reactive, ref } from 'vue'
import { api } from '@/api/client'
import { showToast } from '@/store/site'
import DoodleButton from '@/components/doodle/DoodleButton.vue'

const items = ref([])
const loading = ref(false)
const uploading = ref(false)
const editingId = ref('')
const urlInput = ref('')

const form = reactive({
  urls: [],
  title: '',
  album: '默认相册',
  taken_at: new Date().toISOString().slice(0, 10),
  description: '',
})

function resetForm() {
  editingId.value = ''
  urlInput.value = ''
  form.urls = []
  form.title = ''
  form.album = '默认相册'
  form.taken_at = new Date().toISOString().slice(0, 10)
  form.description = ''
}

async function fetchList() {
  loading.value = true
  try {
    const res = await api.getPhotos({ page: 1, per_page: 50 })
    items.value = res.data.items || []
  } finally {
    loading.value = false
  }
}

async function handleFilesUpload(event) {
  const files = Array.from(event.target.files || [])
  if (!files.length) return
  uploading.value = true
  let okCount = 0
  try {
    for (const file of files) {
      const res = await api.uploadImage(file)
      form.urls.push(res.data.url)
      okCount++
    }
    if (!form.title && files[0]) {
      form.title = files[0].name.replace(/\.[^.]+$/, '')
    }
    showToast(`已上传 ${okCount} 张图片`)
  } catch (err) {
    showToast(err.message || '部分图片上传失败', 'error')
  } finally {
    uploading.value = false
    event.target.value = ''
  }
}

function addManualUrl() {
  const val = urlInput.value.trim()
  if (!val) return
  form.urls.push(val)
  urlInput.value = ''
}

function removePhotoUrl(idx) {
  form.urls.splice(idx, 1)
}

function movePhotoUrl(idx, delta) {
  const target = idx + delta
  if (target < 0 || target >= form.urls.length) return
  const [moved] = form.urls.splice(idx, 1)
  form.urls.splice(target, 0, moved)
}

function startEdit(item) {
  editingId.value = item._id
  form.urls = Array.isArray(item.urls) && item.urls.length ? [...item.urls] : item.url ? [item.url] : []
  form.title = item.title || ''
  form.album = item.album || '默认相册'
  form.taken_at = item.taken_at || ''
  form.description = item.description || ''
}

async function handleSubmit() {
  if (!form.urls.length) {
    showToast('请至少上传一张图片', 'error')
    return
  }
  try {
    const payload = {
      urls: [...form.urls],
      title: form.title,
      album: form.album,
      taken_at: form.taken_at,
      description: form.description,
    }
    if (editingId.value) {
      await api.updatePhoto(editingId.value, payload)
      showToast('照片组已更新')
    } else {
      await api.createPhoto(payload)
      showToast('照片组已贴上照片墙')
    }
    resetForm()
    fetchList()
  } catch (err) {
    showToast(err.message, 'error')
  }
}

async function handleDelete(id) {
  if (!window.confirm('确认删除这组照片？')) return
  try {
    await api.deletePhoto(id)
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
      <div class="upload-row span-2">
        <label class="doodle-chip doodle-chip--teal upload-chip">
          {{ uploading ? '批量上传中…' : '+ 选择多张图片上传' }}
          <input type="file" accept="image/*" multiple hidden @change="handleFilesUpload" />
        </label>
        <input
          v-model="urlInput"
          class="scribble-input"
          placeholder="或粘贴图片链接后点右侧添加"
          @keyup.enter.prevent="addManualUrl"
        />
        <DoodleButton size="sm" variant="teal" @click="addManualUrl">添加链接</DoodleButton>
      </div>

      <!-- 已选图片预览与排序 -->
      <div v-if="form.urls.length" class="selected-strip span-2">
        <div v-for="(u, idx) in form.urls" :key="`${u}-${idx}`" class="selected-item">
          <span class="slide-index">{{ idx + 1 }}</span>
          <img :src="u" alt="预览" class="selected-thumb" />
          <div class="selected-ops">
            <button type="button" class="op-btn" :disabled="idx === 0" @click="movePhotoUrl(idx, -1)">←</button>
            <button
              type="button"
              class="op-btn"
              :disabled="idx === form.urls.length - 1"
              @click="movePhotoUrl(idx, 1)"
            >
              →
            </button>
            <button type="button" class="op-btn op-btn--del" @click="removePhotoUrl(idx)">×</button>
          </div>
        </div>
      </div>

      <input v-model="form.title" class="scribble-input" placeholder="标题 / 这组照片的名称" />
      <input v-model="form.album" class="scribble-input" placeholder="相册分类（如：日常 / 旅行）" />
      <input v-model="form.taken_at" type="date" class="scribble-input" />
      <input v-model="form.description" class="scribble-input" placeholder="简短配文（可选）" />

      <div class="form-actions span-2">
        <DoodleButton type="submit" size="sm" variant="yellow">
          {{ editingId ? '保存修改' : `+ 贴上照片墙（${form.urls.length} 张）` }}
        </DoodleButton>
        <DoodleButton v-if="editingId || form.urls.length" size="sm" @click="resetForm">
          {{ editingId ? '取消编辑' : '清空已选' }}
        </DoodleButton>
      </div>
    </form>

    <div v-if="loading" class="doodle-empty">加载中…</div>
    <div v-else-if="!items.length" class="doodle-empty">暂无照片</div>

    <div v-else class="photo-grid">
      <div v-for="item in items" :key="item._id" class="photo-card">
        <div class="thumb-wrap">
          <img :src="item.urls?.[0] || item.url" :alt="item.title" class="thumb" />
          <span v-if="(item.urls?.length || 1) > 1" class="count-badge">
            {{ item.urls.length }} 张
          </span>
        </div>
        <div class="card-info">
          <div class="card-title">{{ item.title || '无题' }}</div>
          <div class="doodle-meta">{{ item.taken_at }} · {{ item.album }}</div>
          <div class="card-actions">
            <DoodleButton size="sm" variant="teal" @click="startEdit(item)">编辑</DoodleButton>
            <DoodleButton size="sm" variant="danger" @click="handleDelete(item._id)">删除</DoodleButton>
          </div>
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
  margin-bottom: 28px;
}

.span-2 {
  grid-column: span 2;
}

.upload-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
}

.upload-row .scribble-input {
  flex: 1;
  min-width: 180px;
}

.upload-chip {
  white-space: nowrap;
}

.selected-strip {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  padding: 12px;
  border: 2px dashed var(--color-ink);
  background: var(--color-cream);
}

.selected-item {
  position: relative;
  width: 112px;
  border: 2px dashed var(--color-ink);
  background: var(--color-cream);
}

.slide-index {
  position: absolute;
  top: 4px;
  left: 4px;
  padding: 1px 6px;
  background: var(--color-marker-yellow);
  color: var(--color-olive);
  border: 1px dashed var(--color-ink);
  font-family: var(--font-sans);
  font-weight: 800;
  font-size: 12px;
}

.selected-thumb {
  width: 100%;
  height: 82px;
  object-fit: cover;
}

.selected-ops {
  display: flex;
  border-top: 2px dashed var(--color-ink);
}

.op-btn {
  flex: 1;
  background: var(--color-cream);
  border: none;
  padding: 4px 0;
  font-family: var(--font-sans);
  font-weight: 800;
  cursor: pointer;
}

.op-btn:hover:not(:disabled) {
  background: var(--color-marker-yellow);
}

.op-btn:disabled {
  opacity: 0.35;
  cursor: not-allowed;
}

.op-btn--del {
  color: var(--color-marker-red);
}

.form-actions {
  display: flex;
  gap: 12px;
}

.photo-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
}

.photo-card {
  border: 2px dashed var(--color-ink);
  box-shadow: 4px 4px 0 var(--color-marker-yellow);
  background: var(--color-cream);
  display: flex;
  flex-direction: column;
}

.thumb-wrap {
  position: relative;
}

.thumb {
  width: 100%;
  aspect-ratio: 4 / 3;
  object-fit: cover;
  border-bottom: 2px dashed var(--color-ink);
}

.count-badge {
  position: absolute;
  top: 8px;
  right: 8px;
  padding: 2px 8px;
  background: var(--color-marker-yellow);
  color: var(--color-olive);
  border: 2px dashed var(--color-ink);
  font-family: var(--font-sans);
  font-weight: 800;
  font-size: 12px;
}

.card-info {
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.card-title {
  font-family: var(--font-sans);
  font-weight: 800;
}

.card-actions {
  display: flex;
  gap: 8px;
  margin-top: 6px;
}

@media (max-width: 720px) {
  .form-grid {
    grid-template-columns: 1fr;
  }
  .span-2 {
    grid-column: span 1;
  }
  .photo-grid {
    grid-template-columns: 1fr;
  }
}
</style>
