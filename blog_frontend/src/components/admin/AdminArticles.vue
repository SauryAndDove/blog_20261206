<script setup>
import { onMounted, reactive, ref, watch } from 'vue'
import { MdEditor } from 'md-editor-v3'
import { api } from '@/api/client'
import { showToast } from '@/store/site'
import { formatDate } from '@/utils/markdown'
import DoodleButton from '@/components/doodle/DoodleButton.vue'

const statusTab = ref('all')
const loading = ref(false)
const articles = ref([])
const total = ref(0)
const page = ref(1)
const keyword = ref('')

const editing = ref(false)
const saving = ref(false)
const uploadingCover = ref(false)
const editingId = ref('')
const tagsInput = ref('')

const form = reactive({
  title: '',
  summary: '',
  content: '',
  cover_image: '',
  category: '默认分类',
  is_published: true,
})

const statusTabs = [
  { key: 'all', label: '全部' },
  { key: 'published', label: '已发布' },
  { key: 'draft', label: '草稿' },
  { key: 'trash', label: '回收站' },
]

async function fetchList() {
  loading.value = true
  try {
    const params = { status: statusTab.value, page: page.value, per_page: 12 }
    if (keyword.value.trim()) params.q = keyword.value.trim()
    const res = await api.getAdminArticles(params)
    articles.value = res.data.items || []
    total.value = res.data.total || 0
  } catch (err) {
    showToast(err.message, 'error')
  } finally {
    loading.value = false
  }
}

function openCreate() {
  editingId.value = ''
  form.title = ''
  form.summary = ''
  form.content = ''
  form.cover_image = ''
  form.category = '默认分类'
  form.is_published = true
  tagsInput.value = ''
  editing.value = true
}

async function openEdit(id) {
  try {
    const res = await api.getAdminArticleDetail(id)
    const a = res.data
    editingId.value = a._id
    form.title = a.title || ''
    form.summary = a.summary || ''
    form.content = a.content || ''
    form.cover_image = a.cover_image || ''
    form.category = a.category || '默认分类'
    form.is_published = Boolean(a.is_published)
    tagsInput.value = (a.tags || []).join(', ')
    editing.value = true
  } catch (err) {
    showToast(err.message, 'error')
  }
}

async function handleSave(publishFlag) {
  if (!form.title.trim()) {
    showToast('标题不能为空', 'error')
    return
  }
  saving.value = true
  try {
    const tags = tagsInput.value
      .split(/[,，]/)
      .map((s) => s.trim())
      .filter(Boolean)

    const payload = {
      title: form.title.trim(),
      summary: form.summary.trim(),
      content: form.content,
      cover_image: form.cover_image.trim(),
      category: form.category.trim() || '默认分类',
      tags,
      is_published: publishFlag,
    }

    if (editingId.value) {
      await api.updateArticle(editingId.value, payload)
      showToast('文章已更新')
    } else {
      await api.createArticle(payload)
      showToast(publishFlag ? '文章已发布' : '草稿已保存')
    }
    editing.value = false
    fetchList()
  } catch (err) {
    showToast(err.message, 'error')
  } finally {
    saving.value = false
  }
}

async function handleCoverUpload(event) {
  const file = event.target.files?.[0]
  if (!file) return
  uploadingCover.value = true
  try {
    const res = await api.uploadImage(file)
    form.cover_image = res.data.url
    showToast('封面上传成功')
  } catch (err) {
    showToast(err.message, 'error')
  } finally {
    uploadingCover.value = false
    event.target.value = ''
  }
}

async function handleEditorUploadImg(files, callback) {
  try {
    const urls = []
    for (const file of files) {
      const res = await api.uploadImage(file)
      urls.push(res.data.url)
    }
    callback(urls)
  } catch (err) {
    showToast(err.message || '图片上传失败', 'error')
  }
}

async function handleSoftDelete(id) {
  if (!window.confirm('移入回收站？')) return
  try {
    await api.deleteArticle(id)
    showToast('已移入回收站')
    fetchList()
  } catch (err) {
    showToast(err.message, 'error')
  }
}

async function handleRestore(id) {
  try {
    await api.restoreArticle(id)
    showToast('已恢复文章')
    fetchList()
  } catch (err) {
    showToast(err.message, 'error')
  }
}

async function handlePermanentDelete(id) {
  if (!window.confirm('彻底删除后不可恢复，确认继续？')) return
  try {
    await api.permanentDeleteArticle(id)
    showToast('已彻底删除')
    fetchList()
  } catch (err) {
    showToast(err.message, 'error')
  }
}

watch([statusTab, page], fetchList)
onMounted(fetchList)
</script>

<template>
  <div class="admin-articles">
    <template v-if="editing">
      <div class="editor-header">
        <h2 class="doodle-heading-skew">{{ editingId ? '编辑文章' : '写新文章' }}</h2>
        <div class="editor-actions">
          <DoodleButton size="sm" @click="editing = false">返回列表</DoodleButton>
          <DoodleButton size="sm" variant="teal" :disabled="saving" @click="handleSave(false)">
            存草稿
          </DoodleButton>
          <DoodleButton size="sm" variant="yellow" :disabled="saving" @click="handleSave(true)">
            {{ saving ? '保存中…' : '发布文章' }}
          </DoodleButton>
        </div>
      </div>

      <div class="editor-meta-grid">
        <input v-model="form.title" type="text" class="scribble-input" placeholder="文章标题" />
        <input v-model="form.category" type="text" class="scribble-input" placeholder="分类（如：开发日志）" />
        <input v-model="tagsInput" type="text" class="scribble-input" placeholder="标签，用逗号分隔" />
        <div class="cover-row">
          <input v-model="form.cover_image" type="text" class="scribble-input" placeholder="封面图 URL（可选）" />
          <label class="doodle-chip upload-chip">
            {{ uploadingCover ? '上传中…' : '上传封面' }}
            <input type="file" accept="image/*" hidden @change="handleCoverUpload" />
          </label>
        </div>
      </div>

      <textarea
        v-model="form.summary"
        rows="2"
        class="scribble-textarea summary-box"
        placeholder="文章摘要（展示在首页卡片中）"
      ></textarea>

      <div class="md-editor-wrap">
        <MdEditor
          v-model="form.content"
          language="zh-CN"
          theme="light"
          previewTheme="default"
          :style="{ height: '540px' }"
          @onUploadImg="handleEditorUploadImg"
        />
      </div>
    </template>

    <template v-else>
      <div class="toolbar">
        <div class="sub-tabs">
          <button
            v-for="tab in statusTabs"
            :key="tab.key"
            type="button"
            class="doodle-chip"
            :class="{ 'doodle-chip--active': statusTab === tab.key }"
            @click="statusTab = tab.key; page = 1"
          >
            {{ tab.label }}
          </button>
        </div>

        <div class="toolbar-right">
          <input
            v-model="keyword"
            type="text"
            class="scribble-input search-mini"
            placeholder="筛选文章…"
            @keyup.enter="page = 1; fetchList()"
          />
          <DoodleButton size="sm" variant="yellow" @click="openCreate">+ 写新文章</DoodleButton>
        </div>
      </div>

      <div v-if="loading" class="doodle-empty">加载中…</div>
      <div v-else-if="!articles.length" class="doodle-empty">当前列表为空</div>

      <div v-else class="list">
        <div v-for="item in articles" :key="item._id" class="row">
          <div class="row-main">
            <div class="row-title">
              <span>{{ item.title }}</span>
              <span v-if="!item.is_published && statusTab !== 'trash'" class="doodle-chip doodle-chip--olive badge-sm">
                草稿
              </span>
            </div>
            <div class="doodle-meta">
              {{ formatDate(item.updated_at || item.created_at) }} · {{ item.category }} · {{ item.views || 0 }} 阅读
            </div>
          </div>

          <div class="row-actions">
            <template v-if="statusTab === 'trash'">
              <DoodleButton size="sm" variant="teal" @click="handleRestore(item._id)">恢复</DoodleButton>
              <DoodleButton size="sm" variant="danger" @click="handlePermanentDelete(item._id)">
                彻底删除
              </DoodleButton>
            </template>
            <template v-else>
              <DoodleButton size="sm" variant="teal" @click="openEdit(item._id)">编辑</DoodleButton>
              <DoodleButton size="sm" variant="danger" @click="handleSoftDelete(item._id)">删除</DoodleButton>
            </template>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<style scoped>
.toolbar {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  margin-bottom: 28px;
}

.sub-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.toolbar-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.search-mini {
  width: 180px;
  padding: 8px 12px;
}

.list {
  display: flex;
  flex-direction: column;
}

.row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  padding: 18px 0;
  border-bottom: 2px dashed var(--color-ink);
}

.row-title {
  display: flex;
  align-items: center;
  gap: 10px;
  font-family: var(--font-sans);
  font-weight: 800;
  font-size: 18px;
}

.badge-sm {
  padding: 2px 8px;
  font-size: 12px;
}

.row-actions {
  display: flex;
  gap: 10px;
  flex-shrink: 0;
}

.editor-header {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
}

.editor-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.editor-meta-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 14px;
  margin-bottom: 14px;
}

.cover-row {
  display: flex;
  gap: 10px;
  align-items: center;
}

.upload-chip {
  white-space: nowrap;
}

.summary-box {
  margin-bottom: 16px;
}

.md-editor-wrap {
  border: 2px dashed var(--color-ink);
}

@media (max-width: 720px) {
  .editor-meta-grid {
    grid-template-columns: 1fr;
  }
  .row {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
