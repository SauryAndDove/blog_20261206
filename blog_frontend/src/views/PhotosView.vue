<script setup>
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { api } from '@/api/client'
import DoodleCard from '@/components/doodle/DoodleCard.vue'
import DoodleButton from '@/components/doodle/DoodleButton.vue'

const loading = ref(true)
const items = ref([])
const albums = ref([])
const total = ref(0)

// 每张拍立得卡片当前的轮播索引：{ [photoId]: index }
const slideMap = reactive({})

// 灯箱状态：{ postIndex, slideIndex }
const lightbox = reactive({
  open: false,
  postIndex: -1,
  slideIndex: 0,
})

const query = reactive({
  album: '',
  page: 1,
  per_page: 12,
})

let touchStartX = 0

const totalPages = computed(() => Math.max(1, Math.ceil(total.value / query.per_page)))
const activePost = computed(() => (lightbox.open ? items.value[lightbox.postIndex] : null))
const activePostUrls = computed(() => (activePost.value ? getUrls(activePost.value) : []))

function getUrls(photo) {
  if (Array.isArray(photo?.urls) && photo.urls.length) return photo.urls
  return photo?.url ? [photo.url] : []
}

function getSlideIndex(photo) {
  return slideMap[photo._id] || 0
}

function setSlide(photo, idx) {
  const len = getUrls(photo).length
  if (!len) return
  slideMap[photo._id] = ((idx % len) + len) % len
}

function stepSlide(photo, delta) {
  setSlide(photo, getSlideIndex(photo) + delta)
}

function onTouchStart(e) {
  touchStartX = e.changedTouches?.[0]?.clientX || 0
}

function onTouchEnd(photo, e) {
  const endX = e.changedTouches?.[0]?.clientX || 0
  const diff = endX - touchStartX
  if (Math.abs(diff) > 36 && getUrls(photo).length > 1) {
    stepSlide(photo, diff < 0 ? 1 : -1)
  }
}

function openLightbox(postIdx, photo) {
  lightbox.postIndex = postIdx
  lightbox.slideIndex = getSlideIndex(photo)
  lightbox.open = true
}

function stepLightbox(delta) {
  const len = activePostUrls.value.length
  if (len > 1) {
    lightbox.slideIndex = ((lightbox.slideIndex + delta) % len + len) % len
    if (activePost.value) {
      slideMap[activePost.value._id] = lightbox.slideIndex
    }
    return
  }
  if (items.value.length > 1) {
    lightbox.postIndex = ((lightbox.postIndex + delta) % items.value.length + items.value.length) % items.value.length
    lightbox.slideIndex = 0
  }
}

function onKeydown(e) {
  if (!lightbox.open) return
  if (e.key === 'Escape') lightbox.open = false
  if (e.key === 'ArrowLeft') stepLightbox(-1)
  if (e.key === 'ArrowRight') stepLightbox(1)
}

async function fetchPhotos() {
  loading.value = true
  try {
    const params = { page: query.page, per_page: query.per_page }
    if (query.album) params.album = query.album
    const res = await api.getPhotos(params)
    items.value = res.data.items || []
    albums.value = res.data.albums || []
    total.value = res.data.total || 0
  } finally {
    loading.value = false
  }
}

function selectAlbum(name) {
  query.album = name
  query.page = 1
}

watch(() => [query.album, query.page], fetchPhotos)
onMounted(() => {
  fetchPhotos()
  window.addEventListener('keydown', onKeydown)
})
onBeforeUnmount(() => {
  window.removeEventListener('keydown', onKeydown)
})
</script>

<template>
  <div class="photos-page">
    <div class="page-head">
      <h1 class="doodle-heading-skew">照片墙</h1>

      <div v-if="albums.length" class="album-tabs">
        <button
          type="button"
          class="doodle-chip"
          :class="{ 'doodle-chip--active': query.album === '' }"
          @click="selectAlbum('')"
        >
          全部相册
        </button>
        <button
          v-for="alb in albums"
          :key="alb"
          type="button"
          class="doodle-chip"
          :class="{ 'doodle-chip--active': query.album === alb }"
          @click="selectAlbum(alb)"
        >
          {{ alb }}
        </button>
      </div>
    </div>

    <div v-if="loading" class="doodle-empty">正在贴拍立得…</div>
    <div v-else-if="!items.length" class="doodle-empty">暂无照片</div>

    <div v-else class="polaroid-grid">
      <DoodleCard
        v-for="(photo, idx) in items"
        :key="photo._id"
        tape="center"
        compact
        :tilt="idx === 0 ? 'left' : idx === 1 ? 'right' : idx === 2 ? 'left' : 'none'"
        :shadow="idx % 2 === 0 ? 'yellow' : 'teal'"
        class="polaroid-card"
      >
        <div
          class="carousel-stage"
          @touchstart.passive="onTouchStart"
          @touchend.passive="onTouchEnd(photo, $event)"
        >
          <span v-if="getUrls(photo).length > 1" class="slide-counter">
            {{ getSlideIndex(photo) + 1 }} / {{ getUrls(photo).length }}
          </span>

          <img
            :src="getUrls(photo)[getSlideIndex(photo)]"
            :alt="photo.title || '照片'"
            loading="lazy"
            class="polaroid-img"
            @click="openLightbox(idx, photo)"
          />

          <template v-if="getUrls(photo).length > 1">
            <button
              type="button"
              class="carousel-arrow carousel-arrow--prev"
              aria-label="上一张"
              @click.stop="stepSlide(photo, -1)"
            >
              ‹
            </button>
            <button
              type="button"
              class="carousel-arrow carousel-arrow--next"
              aria-label="下一张"
              @click.stop="stepSlide(photo, 1)"
            >
              ›
            </button>
          </template>
        </div>

        <!-- Ins 风格圆点指示器 -->
        <div v-if="getUrls(photo).length > 1" class="carousel-dots">
          <button
            v-for="(_, dotIdx) in getUrls(photo)"
            :key="dotIdx"
            type="button"
            class="carousel-dot"
            :class="{ 'carousel-dot--active': getSlideIndex(photo) === dotIdx }"
            :aria-label="`第 ${dotIdx + 1} 张`"
            @click="setSlide(photo, dotIdx)"
          ></button>
        </div>

        <div class="polaroid-caption">
          <div class="caption-title">{{ photo.title || '无题' }}</div>
          <div class="doodle-meta">{{ photo.taken_at }} · {{ photo.album }}</div>
          <p v-if="photo.description" class="caption-desc">{{ photo.description }}</p>
        </div>
      </DoodleCard>
    </div>

    <div v-if="totalPages > 1" class="pagination">
      <DoodleButton size="sm" :disabled="query.page <= 1" @click="query.page--">← 上一页</DoodleButton>
      <span class="doodle-label">{{ query.page }} / {{ totalPages }}</span>
      <DoodleButton size="sm" :disabled="query.page >= totalPages" @click="query.page++">下一页 →</DoodleButton>
    </div>

    <!-- 大图轮播灯箱 -->
    <div v-if="lightbox.open && activePost" class="lightbox" @click.self="lightbox.open = false">
      <DoodleCard tape="center" :interactive="false" class="lightbox-card">
        <img
          :src="activePostUrls[lightbox.slideIndex]"
          :alt="activePost.title"
          class="lightbox-img"
        />
        <div class="lightbox-footer">
          <div>
            <div class="caption-title">
              {{ activePost.title || '无题' }}
              <span v-if="activePostUrls.length > 1" class="doodle-meta">
                ({{ lightbox.slideIndex + 1 }} / {{ activePostUrls.length }})
              </span>
            </div>
            <div class="doodle-meta">{{ activePost.taken_at }} · {{ activePost.album }}</div>
          </div>
          <div class="lightbox-actions">
            <DoodleButton
              v-if="activePostUrls.length > 1 || items.length > 1"
              size="sm"
              variant="teal"
              @click="stepLightbox(-1)"
            >
              ← 上一张
            </DoodleButton>
            <DoodleButton
              v-if="activePostUrls.length > 1 || items.length > 1"
              size="sm"
              variant="teal"
              @click="stepLightbox(1)"
            >
              下一张 →
            </DoodleButton>
            <DoodleButton size="sm" variant="danger" @click="lightbox.open = false">关闭</DoodleButton>
          </div>
        </div>
      </DoodleCard>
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

.album-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.polaroid-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 40px 32px;
  align-items: start;
}

.polaroid-card {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.carousel-stage {
  position: relative;
  border: 2px dashed var(--color-ink);
  padding: 8px;
  background: var(--color-cream);
  overflow: hidden;
}

.slide-counter {
  position: absolute;
  top: 16px;
  right: 16px;
  z-index: 3;
  padding: 2px 10px;
  background: var(--color-marker-yellow);
  color: var(--color-olive);
  border: 2px dashed var(--color-ink);
  font-family: var(--font-sans);
  font-weight: 800;
  font-size: 13px;
}

.polaroid-img {
  width: 100%;
  aspect-ratio: 4 / 3;
  object-fit: cover;
  border-radius: 2px;
  cursor: zoom-in;
}

.carousel-arrow {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  z-index: 3;
  width: 36px;
  height: 36px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: var(--color-cream);
  color: var(--color-ink);
  border: 2px dashed var(--color-ink);
  border-radius: var(--radius-doodles);
  box-shadow: 3px 3px 0 var(--color-marker-red);
  font-family: var(--font-sans);
  font-weight: 800;
  font-size: 22px;
  line-height: 1;
  cursor: pointer;
  transition: transform 150ms linear, background-color 150ms linear, box-shadow 150ms linear;
}

.carousel-arrow--prev {
  left: 16px;
}

.carousel-arrow--next {
  right: 16px;
}

.carousel-arrow:hover {
  background: var(--color-ink);
  color: var(--color-cream);
  box-shadow: 4px 4px 0 var(--color-marker-teal);
  transform: translateY(-50%) scale(1.06);
}

.carousel-arrow:active {
  transform: translateY(-50%) scale(0.95);
  box-shadow: none;
}

.carousel-dots {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 8px;
}

.carousel-dot {
  width: 10px;
  height: 10px;
  padding: 0;
  background: var(--color-cream);
  border: 2px dashed var(--color-ink);
  border-radius: var(--radius-doodles);
  cursor: pointer;
  transition: transform 150ms linear, background-color 150ms linear;
}

.carousel-dot--active {
  background: var(--color-marker-red);
  transform: scale(1.25);
}

.polaroid-caption {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.caption-title {
  font-family: var(--font-sans);
  font-weight: 800;
  font-size: 20px;
}

.caption-desc {
  margin: 6px 0 0;
  font-size: 14px;
  color: rgba(44, 44, 44, 0.8);
}

.pagination {
  margin-top: 64px;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 24px;
}

.lightbox {
  position: fixed;
  inset: 0;
  z-index: 1500;
  background: rgba(255, 254, 245, 0.94);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
}

.lightbox-card {
  max-width: 90vw;
  max-height: 92vh;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.lightbox-img {
  max-height: 70vh;
  width: auto;
  margin: 0 auto;
  border: 2px dashed var(--color-ink);
}

.lightbox-footer {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
}

.lightbox-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

@media (max-width: 720px) {
  .polaroid-grid {
    grid-template-columns: 1fr;
  }
}
</style>
