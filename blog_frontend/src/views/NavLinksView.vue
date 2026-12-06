<script setup>
import { computed, onMounted, ref } from 'vue'
import { api } from '@/api/client'
import DoodleCard from '@/components/doodle/DoodleCard.vue'

const loading = ref(true)
const items = ref([])
const categories = ref([])
const activeCategory = ref('')
// 0 = 原始 icon；1 = 自动 favicon 回退；2 = 显示首字徽章
const iconStage = ref({})

function getIconSrc(link) {
  const stage = iconStage.value[link._id] || 0
  const host = extractHost(link.url)
  if (stage === 0 && link.icon) return link.icon
  if (stage <= 1 && host) return `https://favicon.im/${host}`
  return ''
}

function handleIconError(link) {
  const cur = iconStage.value[link._id] || 0
  if (cur === 0 && link.icon) {
    iconStage.value[link._id] = 1
  } else {
    iconStage.value[link._id] = 2
  }
}

const grouped = computed(() => {
  const list = activeCategory.value
    ? items.value.filter((i) => i.category === activeCategory.value)
    : items.value

  const map = new Map()
  for (const item of list) {
    const key = item.category || '常用'
    if (!map.has(key)) map.set(key, [])
    map.get(key).push(item)
  }
  return Array.from(map.entries())
})

function normalizeUrl(url) {
  const raw = (url || '').trim()
  if (!raw) return '#'
  return /^https?:\/\//i.test(raw) ? raw : `https://${raw}`
}

function extractHost(url) {
  try {
    return new URL(normalizeUrl(url)).hostname.replace(/^www\./, '')
  } catch {
    return url
  }
}

async function fetchNavLinks() {
  loading.value = true
  try {
    const res = await api.getNavLinks()
    items.value = res.data.items || []
    categories.value = res.data.categories || []
  } finally {
    loading.value = false
  }
}

onMounted(fetchNavLinks)
</script>

<template>
  <div class="nav-page">
    <div class="page-head">
      <h1 class="doodle-heading-skew">常用导航</h1>

      <div v-if="categories.length" class="cat-tabs">
        <button
          type="button"
          class="doodle-chip"
          :class="{ 'doodle-chip--active': activeCategory === '' }"
          @click="activeCategory = ''"
        >
          全部
        </button>
        <button
          v-for="cat in categories"
          :key="cat"
          type="button"
          class="doodle-chip"
          :class="{ 'doodle-chip--active': activeCategory === cat }"
          @click="activeCategory = cat"
        >
          {{ cat }}
        </button>
      </div>
    </div>

    <div v-if="loading" class="doodle-empty">正在翻找书签…</div>
    <div v-else-if="!grouped.length" class="doodle-empty">暂无导航站点</div>

    <div v-else class="nav-groups">
      <section v-for="[cat, links] in grouped" :key="cat" class="nav-group">
        <h2 class="doodle-heading-skew group-title">{{ cat }}</h2>
        <div class="nav-grid">
          <a
            v-for="(link, idx) in links"
            :key="link._id"
            :href="normalizeUrl(link.url)"
            target="_blank"
            rel="noopener noreferrer"
            class="nav-card-link"
          >
            <DoodleCard
              compact
              :tape="idx % 3 === 0 ? 'right' : 'none'"
              :pin="idx % 3 === 1 ? 'teal' : 'none'"
              :shadow="idx % 2 === 0 ? 'yellow' : 'teal'"
              class="nav-card"
            >
              <div class="link-head">
                <span v-if="getIconSrc(link)" class="link-icon-wrap">
                  <img
                    :src="getIconSrc(link)"
                    :alt="link.title"
                    referrerpolicy="no-referrer"
                    class="link-icon"
                    @error="handleIconError(link)"
                  />
                </span>
                <span v-else class="link-badge">{{ link.title.slice(0, 1) }}</span>
                <span class="link-name">{{ link.title }}</span>
                <span class="link-arrow">↗</span>
              </div>
              <p v-if="link.description" class="link-desc">{{ link.description }}</p>
              <div class="doodle-meta link-host">{{ extractHost(link.url) }}</div>
            </DoodleCard>
          </a>
        </div>
      </section>
    </div>
  </div>
</template>

<style scoped>
.page-head {
  display: flex;
  flex-direction: column;
  gap: 24px;
  margin-bottom: 48px;
}

.cat-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.nav-groups {
  display: flex;
  flex-direction: column;
  gap: 64px;
}

.group-title {
  margin-bottom: 24px;
  padding-bottom: 8px;
  border-bottom: 2px dashed var(--color-ink);
}

.nav-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 24px;
}

.nav-card {
  height: 100%;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.link-head {
  display: flex;
  align-items: center;
  gap: 10px;
}

.link-icon-wrap {
  min-width: 36px;
  max-width: 110px;
  height: 36px;
  padding: 4px 6px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: #ffffff;
  border-radius: var(--radius-cards);
  flex-shrink: 0;
}

.link-icon {
  width: auto;
  height: auto;
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
  image-rendering: -webkit-optimize-contrast;
}

.link-badge {
  width: 28px;
  height: 28px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: var(--color-marker-yellow);
  color: var(--color-olive);
  border: 2px dashed var(--color-ink);
  border-radius: var(--radius-doodles);
  font-family: var(--font-sans);
  font-weight: 800;
  font-size: 14px;
  flex-shrink: 0;
}

.link-name {
  font-family: var(--font-sans);
  font-weight: 800;
  font-size: 18px;
}

.link-arrow {
  margin-left: auto;
  font-family: var(--font-sans);
  font-weight: 800;
  color: var(--color-marker-red);
}

.link-desc {
  margin: 0;
  font-size: 14px;
  color: rgba(44, 44, 44, 0.8);
}

.link-host {
  margin-top: auto;
}

@media (max-width: 860px) {
  .nav-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 560px) {
  .nav-grid {
    grid-template-columns: 1fr;
  }
}
</style>
