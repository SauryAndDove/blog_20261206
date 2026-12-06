<script setup>
import { ref } from 'vue'
import AdminArticles from '@/components/admin/AdminArticles.vue'
import AdminNavLinks from '@/components/admin/AdminNavLinks.vue'
import AdminAnniversaries from '@/components/admin/AdminAnniversaries.vue'
import AdminPhotos from '@/components/admin/AdminPhotos.vue'
import AdminSettings from '@/components/admin/AdminSettings.vue'
import DoodleCard from '@/components/doodle/DoodleCard.vue'

const activeTab = ref('articles')

const tabs = [
  { key: 'articles', label: '文章管理' },
  { key: 'nav', label: '导航管理' },
  { key: 'anniversaries', label: '纪念日' },
  { key: 'photos', label: '照片墙' },
  { key: 'settings', label: '站点设置' },
]
</script>

<template>
  <div class="admin-page">
    <div class="admin-head">
      <h1 class="doodle-heading-skew">后台笔记本</h1>
      <div class="admin-tabs">
        <button
          v-for="tab in tabs"
          :key="tab.key"
          type="button"
          class="doodle-chip"
          :class="{ 'doodle-chip--active': activeTab === tab.key }"
          @click="activeTab = tab.key"
        >
          {{ tab.label }}
        </button>
      </div>
    </div>

    <DoodleCard tape="left" :interactive="false">
      <AdminArticles v-if="activeTab === 'articles'" />
      <AdminNavLinks v-else-if="activeTab === 'nav'" />
      <AdminAnniversaries v-else-if="activeTab === 'anniversaries'" />
      <AdminPhotos v-else-if="activeTab === 'photos'" />
      <AdminSettings v-else-if="activeTab === 'settings'" />
    </DoodleCard>
  </div>
</template>

<style scoped>
.admin-head {
  display: flex;
  flex-direction: column;
  gap: 20px;
  margin-bottom: 36px;
}

.admin-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}
</style>
