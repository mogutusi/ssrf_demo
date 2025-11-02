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
  
  // 先将内容按 [[url]] 分割
  const pattern = /\[\[([^\]]+)\]\]/g
  const parts: Array<{ type: 'text' | 'image', content: string, url?: string }> = []
  let lastIndex = 0
  let match
  
  // 找到所有 [[url]] 的位置
  const matches: Array<{ start: number, end: number, url: string }> = []
  while ((match = pattern.exec(content)) !== null) {
    matches.push({
      start: match.index,
      end: match.index + match[0].length,
      url: match[1]
    })
  }
  
  // 按顺序处理文本和图片
  for (let i = 0; i <= matches.length; i++) {
    const matchStart = i === 0 ? 0 : matches[i - 1].end
    const matchEnd = i < matches.length ? matches[i].start : content.length
    
    // 添加文本部分
    if (matchStart < matchEnd) {
      const text = content.substring(matchStart, matchEnd)
      if (text) {
        parts.push({ type: 'text', content: text })
      }
    }
    
    // 添加图片部分
    if (i < matches.length) {
      parts.push({ type: 'image', content: '', url: matches[i].url })
    }
  }
  
  // 构建HTML
  let html = ''
  for (const part of parts) {
    if (part.type === 'text') {
      // 转义文本内容
      const escapedText = escapeHtml(part.content)
      // 将换行符转换为 <br>
      const withBreaks = escapedText.replace(/\n/g, '<br>')
      html += withBreaks
    } else if (part.type === 'image' && part.url) {
      // 生成图片HTML
      const escapedUrl = escapeHtml(part.url)
      const proxyUrl = getImageProxyUrl(part.url)
      const escapedProxyUrl = escapeHtml(proxyUrl)
      
      html += `<span class="inline-image-wrapper" data-url="${escapedUrl}" data-proxy-url="${escapedProxyUrl}" title="${escapedUrl}">
        <img 
          src="${escapedProxyUrl}" 
          alt="图片" 
          class="inline-image-inline"
          loading="lazy"
          onload="this.parentElement.classList.add('image-loaded'); this.onerror=null; adjustImageSize(this);"
          onerror="if(window.loadAsText){window.loadAsText(this.parentElement);}else{setTimeout(function(){if(window.loadAsText)window.loadAsText(this.parentElement);}.bind(this),100);}"
        />
      </span>`
    }
  }
  
  // 将连续多个 <br> 转换为段落
  html = html.replace(/(<br>){3,}/g, '</p><p>')
  html = '<p>' + html + '</p>'
  
  return html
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

// 调整图片大小的函数
const adjustImageSize = (img: HTMLImageElement) => {
  const wrapper = img.parentElement as HTMLElement
  if (!wrapper) return
  
  // 如果图片实际尺寸较大，调整为块级显示
  const naturalWidth = img.naturalWidth
  const naturalHeight = img.naturalHeight
  const maxInlineWidth = 300
  const maxInlineHeight = 100
  
  if (naturalWidth > maxInlineWidth || naturalHeight > maxInlineHeight) {
    wrapper.classList.add('image-large')
    img.style.maxWidth = '100%'
    img.style.maxHeight = '500px'
    img.style.width = 'auto'
    img.style.height = 'auto'
  }
}

// 在全局作用域暴露函数，供内联事件处理使用
// 立即暴露函数，不等待组件挂载
if (typeof window !== 'undefined') {
  (window as any).loadAsText = loadAsText
  ;(window as any).adjustImageSize = adjustImageSize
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
  // 确保全局函数在组件挂载时可用
  if (typeof window !== 'undefined') {
    (window as any).loadAsText = loadAsText
  }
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
  max-width: 100%;
  box-sizing: border-box;
}

.inline-image-wrapper:hover {
  border-color: #667eea;
  background: rgba(102, 126, 234, 0.05);
}

.inline-image-inline {
  max-height: 2em;
  max-width: min(300px, 100%);
  width: auto;
  height: auto;
  vertical-align: middle;
  display: inline-block;
  object-fit: contain;
  border-radius: 2px;
  background: white;
  box-sizing: border-box;
}

/* 如果图片很大，自动显示为块级元素 */
.inline-image-wrapper.image-loaded {
  display: inline-block;
}

.inline-image-wrapper.image-loaded img {
  max-height: 2em;
}

/* 当图片宽度超过容器时，显示为块级 */
@media (max-width: 768px) {
  .inline-image-inline {
    max-width: 100%;
    max-height: 300px;
  }
  
  .inline-image-wrapper {
    display: block;
    margin: 0.5rem 0;
    text-align: center;
  }
}

/* 大图片自动适应：如果图片很大，显示为块级 */
.inline-image-wrapper.image-large {
  display: block !important;
  margin: 1rem 0 !important;
  text-align: center;
  max-width: 100%;
}

.inline-image-wrapper.image-large .inline-image-inline {
  max-width: 100% !important;
  max-height: 500px !important;
  width: auto;
  height: auto;
  display: block;
  margin: 0 auto;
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

