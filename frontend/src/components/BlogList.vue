<template>
  <div class="blog-list">
    <div class="page-header">
      <h2>所有博客</h2>
      <router-link to="/create" class="btn btn-primary">写新博客</router-link>
    </div>
    
    <div v-if="loading" class="loading">加载中...</div>
    <div v-else-if="blogs.length === 0" class="empty">
      还没有博客，<router-link to="/create">创建第一篇</router-link>吧！
    </div>
    <div v-else class="blogs-grid">
      <div 
        v-for="blog in blogs" 
        :key="blog.id" 
        class="blog-card"
        @click="$router.push(`/blog/${blog.id}`)"
      >
        <h3 class="blog-title">{{ blog.title }}</h3>
        <p class="blog-content">{{ truncate(blog.content, 150) }}</p>
        <div class="blog-meta">
          <span class="blog-date">{{ formatDate(blog.created_at) }}</span>
          <span v-if="blog.image_urls && blog.image_urls.length > 0" class="blog-images">
            📷 {{ blog.image_urls.length }} 张图片
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import axios from 'axios'

interface Blog {
  id: string
  title: string
  content: string
  image_urls: string[]
  created_at: string
}

const blogs = ref<Blog[]>([])
const loading = ref(true)

const fetchBlogs = async () => {
  try {
    loading.value = true
    const response = await axios.get('/api/blogs')
    blogs.value = response.data.blogs || []
  } catch (error) {
    console.error('Failed to fetch blogs:', error)
  } finally {
    loading.value = false
  }
}

const truncate = (text: string, length: number): string => {
  if (text.length <= length) return text
  return text.substring(0, length) + '...'
}

const formatDate = (dateString: string): string => {
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

onMounted(() => {
  fetchBlogs()
})
</script>

<style scoped>
.blog-list {
  padding: 2rem 0;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.page-header h2 {
  font-size: 2rem;
  color: #333;
}

.btn {
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  text-decoration: none;
  display: inline-block;
  font-size: 1rem;
  transition: transform 0.2s, box-shadow 0.2s;
}

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(102, 126, 234, 0.3);
}

.loading, .empty {
  text-align: center;
  padding: 3rem;
  color: #666;
  font-size: 1.1rem;
}

.empty a {
  color: #667eea;
  text-decoration: none;
}

.blogs-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.5rem;
}

.blog-card {
  background: white;
  border-radius: 8px;
  padding: 1.5rem;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.blog-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
}

.blog-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: #333;
  margin-bottom: 0.75rem;
}

.blog-content {
  color: #666;
  line-height: 1.6;
  margin-bottom: 1rem;
}

.blog-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 0.875rem;
  color: #999;
  padding-top: 0.75rem;
  border-top: 1px solid #eee;
}

.blog-images {
  color: #667eea;
}
</style>

