<template>
  <div class="blog-detail">
    <div v-if="loading" class="loading">加载中...</div>
    <div v-else-if="blog">
      <button @click="$router.back()" class="btn-back">← 返回</button>
      
      <article class="blog-article">
        <h1 class="article-title">{{ blog.title }}</h1>
        <div class="article-meta">
          <span>📅 {{ formatDate(blog.created_at) }}</span>
        </div>
        
        <div class="article-content" v-html="renderedContent"></div>
      </article>
    </div>
    <div v-else class="error">博客不存在</div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import axios from 'axios'

interface Blog {
  id: string
  title: string
  content: string
  image_urls: string[]
  created_at: string
}

const route = useRoute()
const blog = ref<Blog | null>(null)
const loading = ref(true)

// 转义HTML，防止XSS
const escapeHtml = (text: string): string => {
  const div = document.createElement('div')
  div.textContent = text
  return div.innerHTML
}

// 渲染内容，将 [[url]] 格式转换为图片
const renderedContent = computed(() => {
  if (!blog.value) return ''
  
  let content = blog.value.content
  
  // 先处理 [[url]] 格式，避免被转义
  const pattern = /\[\[([^\]]+)\]\]/g
  const imagePlaceholders: string[] = []
  
  content = content.replace(pattern, (match, url) => {
    const placeholder = `__IMAGE_PLACEHOLDER_${imagePlaceholders.length}__`
    const escapedUrl = escapeHtml(url)
    const proxyUrl = getImageProxyUrl(url)
    const escapedProxyUrl = escapeHtml(proxyUrl)
    
    const placeholderId = `img-placeholder-${imagePlaceholders.length}`
    imagePlaceholders.push(`<span class="inline-image-wrapper" data-url="${escapedUrl}" data-proxy-url="${escapedProxyUrl}" id="${placeholderId}" title="${escapedUrl}">
      <img 
        src="${escapedProxyUrl}" 
        alt="图片" 
        class="inline-image-inline"
        onload="this.parentElement.classList.add('image-loaded')"
        onerror="loadAsText(this.parentElement)"
      />
    </span>`)
    return placeholder
  })
  
  // 转义剩余的HTML，防止XSS
  content = escapeHtml(content)
  
  // 恢复图片占位符
  imagePlaceholders.forEach((html, index) => {
    content = content.replace(`__IMAGE_PLACEHOLDER_${index}__`, html)
  })
  
  // 将换行符转换为 <br>
  content = content.replace(/\n/g, '<br>')
  
  // 将连续多个 <br> 转换为段落
  content = content.replace(/(<br>){2,}/g, '</p><p>')
  content = '<p>' + content + '</p>'
  
  return content
})

// 转义HTML的辅助函数（需要在全局作用域可用）
const escapeHtmlGlobal = (text: string): string => {
  const div = document.createElement('div')
  div.textContent = text
  return div.innerHTML
}

// 当图片加载失败时，尝试加载为文本内容（用于SSRF演示）
const loadAsText = async (element: HTMLElement) => {
  const proxyUrl = element.getAttribute('data-proxy-url')
  const originalUrl = element.getAttribute('data-url')
  
  if (!proxyUrl) return
  
  try {
    // 尝试获取响应内容
    const response = await fetch(proxyUrl)
    const contentType = response.headers.get('content-type') || ''
    let content: string
    
    if (contentType.includes('application/json')) {
      const json = await response.json()
      content = JSON.stringify(json, null, 2)
    } else {
      content = await response.text()
    }
    
    // 转义HTML，防止XSS
    const escapedContent = escapeHtmlGlobal(content)
    const escapedUrl = escapeHtmlGlobal(originalUrl || '')
    
    // 显示响应内容
    element.classList.add('image-error', 'content-display')
    element.innerHTML = `
      <div class="response-content">
        <div class="response-header">响应内容 (${escapedUrl})</div>
        <pre class="response-text">${escapedContent}</pre>
      </div>
    `
  } catch (error) {
    element.classList.add('image-error')
    element.innerHTML = '<span class="error-text">[加载失败]</span>'
  }
}

// 在全局作用域暴露函数，供内联事件处理使用
if (typeof window !== 'undefined') {
  (window as any).loadAsText = loadAsText
}

const fetchBlog = async () => {
  try {
    loading.value = true
    const response = await axios.get(`/api/blogs/${route.params.id}`)
    blog.value = response.data
  } catch (error) {
    console.error('Failed to fetch blog:', error)
  } finally {
    loading.value = false
  }
}

const getImageProxyUrl = (url: string): string => {
  // 通过后端代理接口加载图片（SSRF漏洞利用点）
  return `/api/image?url=${encodeURIComponent(url)}`
}

const handleImageError = (event: Event) => {
  const img = event.target as HTMLImageElement
  img.src = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjAwIiBoZWlnaHQ9IjIwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMjAwIiBoZWlnaHQ9IjIwMCIgZmlsbD0iI2VlZSIvPjx0ZXh0IHg9IjUwJSIgeT0iNTAlIiBmb250LWZhbWlseT0iQXJpYWwiIGZvbnQtc2l6ZT0iMTQiIGZpbGw9IiM5OTkiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGR5PSIuM2VtIj7lm77niYfliqDovb3lpLHotKU8L3RleHQ+PC9zdmc+'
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
  fetchBlog()
})
</script>

<style scoped>
.blog-detail {
  padding: 2rem 0;
}

.btn-back {
  background: white;
  border: 1px solid #ddd;
  padding: 0.5rem 1rem;
  border-radius: 6px;
  cursor: pointer;
  margin-bottom: 1.5rem;
  transition: background-color 0.2s;
}

.btn-back:hover {
  background-color: #f5f5f5;
}

.blog-article {
  background: white;
  border-radius: 8px;
  padding: 2rem;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.article-title {
  font-size: 2.5rem;
  font-weight: 700;
  color: #333;
  margin-bottom: 1rem;
}

.article-meta {
  color: #999;
  font-size: 0.9rem;
  margin-bottom: 2rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid #eee;
}

.article-content {
  line-height: 1.8;
  color: #444;
  font-size: 1.1rem;
  margin-bottom: 2rem;
}

.article-content p {
  margin-bottom: 1rem;
}

/* 内联图片样式 - 在文本中显示 */
.inline-image-wrapper {
  display: inline-block;
  vertical-align: middle;
  margin: 0 0.2em;
  position: relative;
  cursor: pointer;
  border: 1px dashed transparent;
  border-radius: 4px;
  padding: 2px;
  transition: border-color 0.2s;
}

.inline-image-wrapper:hover {
  border-color: #667eea;
  background: rgba(102, 126, 234, 0.05);
}

.inline-image-inline {
  max-height: 1.2em;
  max-width: 200px;
  vertical-align: middle;
  display: inline-block;
  object-fit: contain;
  border-radius: 2px;
  background: white;
}

/* 图片加载成功后，如果图片较高则显示为块级 */
.inline-image-wrapper.image-loaded {
  display: inline-block;
}

.inline-image-wrapper.image-loaded img {
  max-height: 1.2em;
}

/* 如果图片加载失败，显示响应内容 */
.inline-image-wrapper.image-error.content-display {
  display: inline-block;
  min-width: 300px;
  max-width: 600px;
  border: 1px solid #ffc107;
  background: #fff9e6;
  padding: 0.5rem;
  border-radius: 4px;
  margin: 0.5rem 0;
}

.response-content {
  font-size: 0.85em;
}

.response-header {
  font-weight: 600;
  color: #856404;
  margin-bottom: 0.5rem;
  font-size: 0.9em;
}

.response-text {
  background: white;
  padding: 0.5rem;
  border-radius: 4px;
  border: 1px solid #ddd;
  margin: 0;
  overflow-x: auto;
  max-height: 200px;
  overflow-y: auto;
  font-size: 0.85em;
  line-height: 1.4;
  color: #333;
}

.inline-image-wrapper.image-error:not(.content-display)::after {
  content: '[图片加载失败]';
  font-size: 0.85em;
  color: #999;
  font-style: italic;
  margin-left: 0.2em;
}

.error-text {
  font-size: 0.85em;
  color: #e74c3c;
  font-style: italic;
}

.loading, .error {
  text-align: center;
  padding: 3rem;
  color: #666;
  font-size: 1.1rem;
}

.error {
  color: #e74c3c;
}
</style>

