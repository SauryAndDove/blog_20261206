<script setup>
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { siteStore, clearAuth, showToast } from '@/store/site'
import DoodleButton from './DoodleButton.vue'

const route = useRoute()
const router = useRouter()

const searchText = ref(typeof route.query.q === 'string' ? route.query.q : '')

const navItems = [
  { to: '/', label: '文章', color: '#ff6b6b', exact: true },
  { to: '/archive', label: '归档', color: '#4ecdc4', exact: false },
  { to: '/nav', label: '导航', color: '#ffd93d', exact: false },
  { to: '/anniversaries', label: '纪念日', color: '#ff6b6b', exact: false },
  { to: '/photos', label: '照片墙', color: '#4ecdc4', exact: false },
]

watch(
  () => route.query.q,
  (val) => {
    searchText.value = typeof val === 'string' ? val : ''
  }
)

function submitSearch() {
  const q = searchText.value.trim()
  router.push({ path: '/', query: q ? { q } : {} })
}

function clearSearch() {
  searchText.value = ''
  if (route.path === '/' && route.query.q) {
    router.push({ path: '/' })
  }
}

function handleLogout() {
  clearAuth()
  showToast('已退出登录')
  if (route.meta.requiresAuth) {
    router.push('/')
  }
}
</script>

<template>
  <header class="navbar-wrap">
    <div class="doodle-container navbar-inner">
      <router-link to="/" class="brand-link" aria-label="秋刀鱼的博客站">
        <span class="brand-text">{{ siteStore.settings.blog_name || '秋刀鱼的博客站' }}</span>
        <!-- 稀缺椭圆手绘圈注：全站仅此处使用一次 -->
        <svg class="brand-ellipse" viewBox="0 0 240 62" fill="none" aria-hidden="true">
          <path
            d="M22 14 C72 2, 198 4, 228 24 C244 38, 206 58, 118 57 C42 56, 6 44, 14 25"
            stroke="#ff6b6b"
            stroke-width="2.5"
            stroke-linecap="round"
          />
        </svg>
      </router-link>

      <nav class="nav-links" aria-label="主导航">
        <router-link
          v-for="item in navItems"
          :key="item.to"
          :to="item.to"
          class="nav-item"
          :exact-active-class="item.exact ? 'nav-item--active' : ''"
          :active-class="item.exact ? '' : 'nav-item--active'"
        >
          <span>{{ item.label }}</span>
          <svg class="nav-wave" viewBox="0 0 64 10" preserveAspectRatio="none" aria-hidden="true">
            <path
              d="M2 6 Q18 1, 32 6 T62 5"
              :stroke="item.color"
              stroke-width="2.4"
              fill="none"
              stroke-linecap="round"
            />
          </svg>
        </router-link>
      </nav>

      <div class="nav-right">
        <form class="nav-search" @submit.prevent="submitSearch">
          <input
            v-model="searchText"
            type="text"
            class="scribble-input nav-search-input"
            placeholder="搜文章..."
            aria-label="搜索文章"
          />
          <button
            v-if="searchText"
            type="button"
            class="search-clear"
            aria-label="清空搜索"
            @click="clearSearch"
          >
            ×
          </button>
          <DoodleButton type="submit" size="sm" variant="teal">搜</DoodleButton>
        </form>

        <template v-if="siteStore.token">
          <router-link to="/admin">
            <DoodleButton size="sm" variant="yellow">管理</DoodleButton>
          </router-link>
          <DoodleButton size="sm" variant="danger" @click="handleLogout">退出</DoodleButton>
        </template>
      </div>
    </div>
  </header>
</template>

<style scoped>
.navbar-wrap {
  position: sticky;
  top: 0;
  z-index: 800;
  background: var(--color-cream);
  border-bottom: 3px dashed var(--color-ink);
  box-shadow: 0 5px 0 var(--color-marker-yellow);
}

.navbar-inner {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 16px 24px;
  padding-top: 16px;
  padding-bottom: 16px;
}

.brand-link {
  position: relative;
  display: inline-flex;
  align-items: center;
  padding: 6px 14px;
  transform: skewX(-3deg);
  transition: transform 150ms linear;
}

.brand-link:hover {
  transform: skewX(0deg) rotate(-1deg);
}

.brand-text {
  font-family: var(--font-sans);
  font-weight: var(--font-weight-extrabold);
  font-size: 24px;
  line-height: 1.1;
  letter-spacing: 0.03em;
  color: var(--color-ink);
}

.brand-ellipse {
  position: absolute;
  inset: -6px -8px;
  width: calc(100% + 16px);
  height: calc(100% + 12px);
  transform: rotate(6deg);
  pointer-events: none;
}

.nav-links {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 24px;
}

.nav-item {
  position: relative;
  display: inline-flex;
  flex-direction: column;
  align-items: center;
  padding: 4px 2px 8px;
  font-family: var(--font-sans);
  font-weight: var(--font-weight-extrabold);
  font-size: 16px;
  letter-spacing: 0.06em;
  color: var(--color-ink);
  transition: transform 150ms linear;
}

.nav-item:hover {
  transform: translateY(-2px) rotate(-1deg);
}

.nav-wave {
  position: absolute;
  left: -3%;
  bottom: 0;
  width: 106%;
  height: 8px;
  opacity: 0;
  transform: scaleX(0.4);
  transition: opacity 150ms linear, transform 150ms linear;
  pointer-events: none;
}

.nav-item:hover .nav-wave,
.nav-item--active .nav-wave {
  opacity: 1;
  transform: scaleX(1);
}

.nav-right {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
}

.nav-search {
  position: relative;
  display: flex;
  align-items: center;
  gap: 8px;
}

.nav-search-input {
  width: 175px;
  padding: 7px 28px 7px 12px;
  font-size: 14px;
}

.search-clear {
  position: absolute;
  right: 54px;
  background: none;
  border: none;
  color: var(--color-ink);
  font-family: var(--font-sans);
  font-weight: 800;
  font-size: 18px;
  cursor: pointer;
  padding: 2px 6px;
}

@media (max-width: 860px) {
  .navbar-inner {
    justify-content: center;
  }
  .nav-search-input {
    width: 150px;
  }
}
</style>
