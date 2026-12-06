import { createApp } from 'vue'
import 'highlight.js/styles/github.css'
import 'md-editor-v3/lib/style.css'
import './styles/doodle.css'

import App from './App.vue'
import router from './router'

createApp(App).use(router).mount('#app')
