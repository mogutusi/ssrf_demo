import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import App from './App.vue'
import BlogList from './components/BlogList.vue'
import BlogDetail from './components/BlogDetail.vue'
import BlogCreate from './components/BlogCreate.vue'

const routes = [
  { path: '/', component: BlogList },
  { path: '/blog/:id', component: BlogDetail, props: true },
  { path: '/create', component: BlogCreate }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

const app = createApp(App)
app.use(router)
app.mount('#app')

