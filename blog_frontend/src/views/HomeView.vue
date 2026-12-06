<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '@/api/client'
import { formatDate } from '@/utils/markdown'
import DoodleCard from '@/components/doodle/DoodleCard.vue'
import DoodleButton from '@/components/doodle/DoodleButton.vue'

const route = useRoute()
const router = useRouter()

const loading = ref(true)
const articles = ref([])
const total = ref(0)
const meta = reactive({
  categories: [],
  tags: [],
})

const filters = reactive({
  q: typeof route.query.q === 'string' ? route.query.q : '',
  category: '',
  tag: '',
  page: 1,
  per_page: 8,
})

const totalPages = computed(() => Math.max(1, Math.ceil(total.value / filters.per_page)))
const hasActiveFilter = computed(() => Boolean(filters.q || filters.category || filters.tag))

function cardDecoration(index) {
  const presets = [
    { tape: 'left', pin: 'none', clip: false, tilt: 'left', shadow: 'yellow' },
    { tape: 'none', pin: 'red', clip: false, tilt: 'right', shadow: 'teal' },
    { tape: 'right', pin: 'none', clip: false, tilt: 'none', shadow: 'yellow' },
    { tape: 'none', pin: 'none', clip: true, tilt: 'left', shadow: 'yellow' },
    { tape: 'center', pin: 'none', clip: false, tilt: 'none', shadow: 'teal' },
    { tape: 'none', pin: 'teal', clip: false, tilt: 'none', shadow: 'yellow' },
  ]
  const base = presets[index % presets.length]
  // 同屏最多 3 张带旋转（仅前 4 张里最多 3 张倾斜）
  return {
    ...base,
    tilt: index > 3 ? 'none' : base.tilt,
  }
}

async function fetchMeta() {
  try {
    const res = await api.getArticlesMeta()
    meta.categories = res.data.categories || []
    meta.tags = res.data.tags || []
  } catch {
    // 忽略统计加载失败
  }
}

async function fetchArticles() {
  loading.value = true
  try {
    const params = { page: filters.page, per_page: filters.per_page }
    if (filters.category) params.category = filters.category
    if (filters.tag) params.tag = filters.tag
    if (filters.q) params.q = filters.q

    const res = await api.getArticles(params)
    articles.value = res.data.items || []
    total.value = res.data.total || 0
  } finally {
    loading.value = false
  }
}

function selectCategory(name) {
  filters.category = filters.category === name ? '' : name
  filters.page = 1
}

function selectTag(name) {
  filters.tag = filters.tag === name ? '' : name
  filters.page = 1
}

function clearAllFilters() {
  filters.category = ''
  filters.tag = ''
  filters.q = ''
  filters.page = 1
  if (route.query.q) {
    router.replace({ path: '/' })
  }
}

watch(
  () => route.query.q,
  (val) => {
    filters.q = typeof val === 'string' ? val : ''
    filters.page = 1
  }
)

watch(
  () => [filters.q, filters.category, filters.tag, filters.page],
  () => fetchArticles()
)

onMounted(() => {
  fetchMeta()
  fetchArticles()
})
</script>

<template>
  <div class="home-page">
    <!-- 分类 & 标签贴纸筛选条 -->
    <section v-if="meta.categories.length || meta.tags.length || hasActiveFilter" class="filter-bar">
      <div v-if="filters.q" class="search-badge">
        <span class="doodle-label">检索：“{{ filters.q }}”</span>
        <DoodleButton size="sm" variant="danger" @click="clearAllFilters">清除</DoodleButton>
      </div>

      <div v-if="meta.categories.length" class="chip-row">
        <button
          type="button"
          class="doodle-chip"
          :class="{ 'doodle-chip--active': !filters.category }"
          @click="filters.category = ''; filters.page = 1"
        >
          全部帖子
        </button>
        <button
          v-for="cat in meta.categories"
          :key="cat.name"
          type="button"
          class="doodle-chip"
          :class="{ 'doodle-chip--active': filters.category === cat.name }"
          @click="selectCategory(cat.name)"
        >
          {{ cat.name }} ({{ cat.count }})
        </button>
      </div>

      <div v-if="meta.tags.length" class="chip-row">
        <button
          v-for="tag in meta.tags"
          :key="tag.name"
          type="button"
          class="doodle-chip"
          :class="{ 'doodle-chip--teal': filters.tag === tag.name }"
          @click="selectTag(tag.name)"
        >
          #{{ tag.name }}
        </button>
        <button
          v-if="hasActiveFilter"
          type="button"
          class="doodle-chip"
          @click="clearAllFilters"
        >
          重置筛选 ×
        </button>
      </div>
    </section>

    <!-- 2 列便签帖子网格 -->
    <section class="posts-section">
      <div v-if="loading" class="doodle-empty">正在翻开笔记本…</div>
      <div v-else-if="!articles.length" class="doodle-empty">还没有找到匹配的帖子</div>

      <div v-else class="posts-grid">
        <DoodleCard
          v-for="(item, idx) in articles"
          :key="item._id"
          v-bind="cardDecoration(idx)"
          class="post-card"
        >
          <div class="post-top">
            <span class="doodle-chip doodle-chip--olive post-cat" @click="selectCategory(item.category)">
              {{ item.category || '随笔' }}
            </span>
            <span class="doodle-meta">{{ formatDate(item.created_at) }} · {{ item.views || 0 }} 阅读</span>
          </div>

          <router-link :to="`/article/${item._id}`" class="post-title-link">
            <h2 class="doodle-heading-skew post-title">{{ item.title }}</h2>
          </router-link>

          <router-link v-if="item.cover_image" :to="`/article/${item._id}`" class="post-cover">
            <img :src="item.cover_image" :alt="item.title" loading="lazy" />
          </router-link>

          <p v-if="item.summary" class="post-summary">{{ item.summary }}</p>

          <div class="post-bottom">
            <div v-if="item.tags?.length" class="post-tags">
              <button
                v-for="t in item.tags"
                :key="t"
                type="button"
                class="mini-tag"
                @click="selectTag(t)"
              >
                #{{ t }}
              </button>
            </div>

            <router-link :to="`/article/${item._id}`" class="read-more-link">
              <DoodleButton size="sm" variant="teal">阅读全文 →</DoodleButton>
            </router-link>
          </div>
        </DoodleCard>
      </div>

      <div v-if="totalPages > 1" class="pagination">
        <DoodleButton size="sm" :disabled="filters.page <= 1" @click="filters.page--">
          ← 上一页
        </DoodleButton>
        <span class="doodle-label page-num">{{ filters.page }} / {{ totalPages }}</span>
        <DoodleButton size="sm" :disabled="filters.page >= totalPages" @click="filters.page++">
          下一页 →
        </DoodleButton>
      </div>
    </section>
  </div>
</template>

<style scoped>
.filter-bar {
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding-bottom: 32px;
  margin-bottom: 40px;
  border-bottom: 2px dashed var(--color-ink);
}

.search-badge {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 16px;
  background: var(--color-marker-yellow);
  border: 2px dashed var(--color-ink);
  width: fit-content;
}

.chip-row {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.posts-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 36px 32px;
  align-items: start;
}

.post-card {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.post-top {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.post-cat {
  padding: 3px 10px;
  font-size: 13px;
}

.post-title-link {
  display: block;
}

.post-title {
  font-size: 28px;
  line-height: 1.2;
}

.post-card:hover .post-title {
  transform: skewX(0deg);
}

.post-cover {
  display: block;
  border: 2px dashed var(--color-ink);
  padding: 6px;
  background: var(--color-cream);
}

.post-summary {
  margin: 0;
  color: rgba(44, 44, 44, 0.85);
}

.post-bottom {
  margin-top: 8px;
  padding-top: 16px;
  border-top: 2px dashed rgba(44, 44, 44, 0.25);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.post-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.mini-tag {
  background: none;
  border: none;
  padding: 2px 6px;
  font-family: var(--font-sans);
  font-weight: 600;
  font-size: 13px;
  color: var(--color-olive);
  cursor: pointer;
  border-bottom: 2px dashed var(--color-marker-yellow);
  transition: background-color 150ms linear;
}

.mini-tag:hover {
  background: var(--color-marker-yellow);
}

.pagination {
  margin-top: 64px;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 24px;
}

@media (max-width: 780px) {
  .posts-grid {
    grid-template-columns: 1fr;
  }
}
</style>
