<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '@/api/client'
import { formatDate, renderMarkdown } from '@/utils/markdown'
import DoodleCard from '@/components/doodle/DoodleCard.vue'
import DoodleButton from '@/components/doodle/DoodleButton.vue'

const route = useRoute()
const loading = ref(true)
const error = ref('')
const article = ref(null)

const renderedHtml = computed(() => renderMarkdown(article.value?.content || ''))

async function fetchDetail() {
  loading.value = true
  error.value = ''
  try {
    const res = await api.getArticleDetail(route.params.id)
    article.value = res.data
    if (article.value?.title) {
      document.title = `${article.value.title} - 秋刀鱼的博客站`
    }
  } catch (err) {
    error.value = err.message || '文章不存在'
  } finally {
    loading.value = false
  }
}

onMounted(fetchDetail)
</script>

<template>
  <div class="detail-page">
    <div class="back-bar">
      <router-link to="/">
        <DoodleButton size="sm" variant="yellow">← 返回文章</DoodleButton>
      </router-link>
    </div>

    <div v-if="loading" class="doodle-empty">正在展开文稿…</div>
    <div v-else-if="error" class="doodle-empty">{{ error }}</div>

    <DoodleCard
      v-else-if="article"
      tape="center"
      pin="red"
      :interactive="false"
      class="detail-card"
    >
      <header class="detail-header">
        <div class="detail-meta-row">
          <span class="doodle-chip doodle-chip--olive">{{ article.category || '随笔' }}</span>
          <span class="doodle-meta">{{ formatDate(article.created_at) }}</span>
          <span class="doodle-meta">· {{ article.views || 0 }} 次阅读</span>
        </div>

        <h1 class="doodle-heading-skew detail-title">{{ article.title }}</h1>

        <p v-if="article.summary" class="detail-summary">{{ article.summary }}</p>

        <div v-if="article.tags?.length" class="detail-tags">
          <span v-for="tag in article.tags" :key="tag" class="doodle-chip doodle-chip--teal">
            #{{ tag }}
          </span>
        </div>
      </header>

      <figure v-if="article.cover_image" class="detail-cover">
        <img :src="article.cover_image" :alt="article.title" />
      </figure>

      <div class="doodle-prose" v-html="renderedHtml"></div>
    </DoodleCard>
  </div>
</template>

<style scoped>
.detail-page {
  max-width: 820px;
  margin: 0 auto;
}

.back-bar {
  margin-bottom: 32px;
}

.detail-header {
  display: flex;
  flex-direction: column;
  gap: 18px;
  padding-bottom: 28px;
  margin-bottom: 32px;
  border-bottom: 3px dashed var(--color-ink);
}

.detail-meta-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
}

.detail-title {
  font-size: var(--text-display);
}

.detail-summary {
  margin: 0;
  font-size: var(--text-body-lg);
  color: rgba(44, 44, 44, 0.8);
}

.detail-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.detail-cover {
  margin: 0 0 36px;
  padding: 10px;
  border: 2px dashed var(--color-ink);
  box-shadow: 5px 5px 0 var(--color-marker-teal);
}
</style>
