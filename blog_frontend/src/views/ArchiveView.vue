<script setup>
import { onMounted, ref } from 'vue'
import { api } from '@/api/client'
import { formatDate } from '@/utils/markdown'
import DoodleCard from '@/components/doodle/DoodleCard.vue'

const loading = ref(true)
const groups = ref([])

async function fetchArchive() {
  loading.value = true
  try {
    const res = await api.getArticlesArchive()
    groups.value = res.data || []
  } finally {
    loading.value = false
  }
}

onMounted(fetchArchive)
</script>

<template>
  <div class="archive-page">
    <h1 class="doodle-heading-skew page-title">归档时间轴</h1>

    <div v-if="loading" class="doodle-empty">正在整理时间线…</div>
    <div v-else-if="!groups.length" class="doodle-empty">暂无归档文章</div>

    <div v-else class="timeline">
      <DoodleCard
        v-for="(group, idx) in groups"
        :key="group.month"
        :tape="idx % 2 === 0 ? 'left' : 'none'"
        :pin="idx % 2 === 1 ? 'teal' : 'none'"
        :shadow="idx % 2 === 0 ? 'yellow' : 'teal'"
        :interactive="false"
        class="month-card"
      >
        <div class="month-header">
          <h2 class="doodle-heading-skew month-title">{{ group.month }}</h2>
          <span class="doodle-chip doodle-chip--olive">{{ group.articles.length }} 篇</span>
        </div>

        <ul class="month-list">
          <li v-for="item in group.articles" :key="item._id" class="month-row">
            <span class="doodle-meta row-date">{{ formatDate(item.created_at) }}</span>
            <router-link :to="`/article/${item._id}`" class="row-link">
              {{ item.title }}
            </router-link>
            <span class="doodle-label row-cat">{{ item.category }}</span>
          </li>
        </ul>
      </DoodleCard>
    </div>
  </div>
</template>

<style scoped>
.page-title {
  margin-bottom: 40px;
}

.timeline {
  display: flex;
  flex-direction: column;
  gap: 40px;
  padding-left: 24px;
  border-left: 3px dashed var(--color-ink);
}

.month-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding-bottom: 16px;
  margin-bottom: 16px;
  border-bottom: 2px dashed var(--color-ink);
}

.month-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.month-row {
  display: grid;
  grid-template-columns: 100px 1fr auto;
  align-items: center;
  gap: 16px;
  padding: 10px 12px;
  border: 2px dashed transparent;
  transition: transform 150ms linear, background-color 150ms linear, border-color 150ms linear;
}

.month-row:hover {
  background: var(--color-marker-yellow);
  border-color: var(--color-ink);
  transform: translateX(4px);
}

.row-link {
  font-family: var(--font-sans);
  font-weight: var(--font-weight-semibold);
  font-size: 18px;
}

.row-cat {
  color: var(--color-olive);
}

@media (max-width: 640px) {
  .timeline {
    padding-left: 12px;
  }
  .month-row {
    grid-template-columns: 1fr;
    gap: 4px;
  }
}
</style>
