<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { siteStore, loadSettings, loadCurrentUser } from '@/store/site'
import DoodleNavbar from '@/components/doodle/DoodleNavbar.vue'

const showTop = ref(false)

function onScroll() {
  showTop.value = window.scrollY > 360
}

function scrollToTop() {
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

onMounted(() => {
  loadSettings()
  loadCurrentUser()
  window.addEventListener('scroll', onScroll, { passive: true })
})

onBeforeUnmount(() => {
  window.removeEventListener('scroll', onScroll)
})
</script>

<template>
  <div class="doodle-app">
    <DoodleNavbar />

    <main class="doodle-container doodle-main">
      <router-view />
    </main>

    <button
      v-if="showTop"
      type="button"
      class="back-to-top"
      aria-label="回到顶部"
      @click="scrollToTop"
    >
      ↑
    </button>

    <div
      v-if="siteStore.toast.visible"
      class="doodle-toast"
      :class="{ 'doodle-toast--error': siteStore.toast.type === 'error' }"
    >
      {{ siteStore.toast.message }}
    </div>
  </div>
</template>
