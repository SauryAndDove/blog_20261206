import { createRouter, createWebHistory } from 'vue-router'
import { siteStore } from '@/store/site'

import HomeView from '@/views/HomeView.vue'
import ArticleDetailView from '@/views/ArticleDetailView.vue'
import ArchiveView from '@/views/ArchiveView.vue'
import NavLinksView from '@/views/NavLinksView.vue'
import AnniversariesView from '@/views/AnniversariesView.vue'
import PhotosView from '@/views/PhotosView.vue'
import LoginView from '@/views/LoginView.vue'

const routes = [
  { path: '/', name: 'home', component: HomeView },
  { path: '/article/:id', name: 'article', component: ArticleDetailView },
  { path: '/archive', name: 'archive', component: ArchiveView },
  { path: '/nav', name: 'nav', component: NavLinksView },
  { path: '/anniversaries', name: 'anniversaries', component: AnniversariesView },
  { path: '/photos', name: 'photos', component: PhotosView },
  { path: '/login', name: 'login', component: LoginView },
  {
    path: '/admin',
    name: 'admin',
    component: () => import('@/views/AdminView.vue'),
    meta: { requiresAuth: true, wide: true },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }
  },
})

router.beforeEach((to) => {
  if (to.meta.requiresAuth && !siteStore.token) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
})

export default router
