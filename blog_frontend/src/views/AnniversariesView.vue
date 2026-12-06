<script setup>
import { onMounted, ref } from 'vue'
import { api } from '@/api/client'
import { calcAnniversaryDays } from '@/utils/markdown'
import DoodleCard from '@/components/doodle/DoodleCard.vue'

const loading = ref(true)
const items = ref([])

const modeLabels = {
  countup: '正计时',
  countdown: '倒计时',
  annual: '每年纪念',
}

async function fetchAnniversaries() {
  loading.value = true
  try {
    const res = await api.getAnniversaries()
    items.value = res.data.items || []
  } finally {
    loading.value = false
  }
}

onMounted(fetchAnniversaries)
</script>

<template>
  <div class="anniversary-page">
    <h1 class="doodle-heading-skew page-title">纪念日</h1>

    <div v-if="loading" class="doodle-empty">正在翻日历…</div>
    <div v-else-if="!items.length" class="doodle-empty">暂无纪念日</div>

    <div v-else class="ann-grid">
      <DoodleCard
        v-for="(item, idx) in items"
        :key="item._id"
        :pin="item.is_pinned ? 'red' : 'none'"
        :tape="!item.is_pinned ? (idx % 2 === 0 ? 'left' : 'right') : 'none'"
        :tilt="idx === 0 ? 'left' : idx === 1 ? 'right' : 'none'"
        :shadow="item.is_pinned ? 'teal' : 'yellow'"
        class="ann-card"
      >
        <div class="ann-top">
          <span class="doodle-chip doodle-chip--olive">{{ item.date }}</span>
          <span class="doodle-chip" :class="{ 'doodle-chip--teal': item.is_pinned }">
            {{ item.is_pinned ? '★ 置顶 · ' : '' }}{{ modeLabels[item.mode] || item.mode }}
          </span>
        </div>

        <h2 class="doodle-heading-skew ann-title">{{ item.title }}</h2>
        <p v-if="item.description" class="ann-desc">{{ item.description }}</p>

        <div class="ann-counter">
          <span class="doodle-label">{{ calcAnniversaryDays(item.date, item.mode).label }}</span>
          <div class="days-row">
            <span class="days-num">{{ calcAnniversaryDays(item.date, item.mode).days }}</span>
            <span class="doodle-label">天</span>
          </div>
        </div>
      </DoodleCard>
    </div>
  </div>
</template>

<style scoped>
.page-title {
  margin-bottom: 48px;
}

.ann-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 32px;
}

.ann-card {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.ann-top {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.ann-title {
  font-size: 28px;
}

.ann-desc {
  margin: 0;
  color: rgba(44, 44, 44, 0.8);
}

.ann-counter {
  margin-top: auto;
  padding-top: 16px;
  border-top: 2px dashed var(--color-ink);
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 12px;
}

.days-row {
  display: flex;
  align-items: baseline;
  gap: 6px;
}

.days-num {
  font-family: var(--font-sans);
  font-weight: 800;
  font-size: 44px;
  line-height: 1;
  color: var(--color-marker-red);
}

@media (max-width: 720px) {
  .ann-grid {
    grid-template-columns: 1fr;
  }
}
</style>
