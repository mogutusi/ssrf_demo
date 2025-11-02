<template>
  <div class="blog-create">
    <div class="page-header">
      <h2>写新博客</h2>
      <router-link to="/" class="btn btn-secondary">取消</router-link>
    </div>
    
    <form @submit.prevent="submitBlog" class="blog-form">
      <div class="form-group">
        <label for="title">标题</label>
        <input 
          type="text" 
          id="title" 
          v-model="form.title" 
          required 
          class="form-input"
          placeholder="输入博客标题"
        />
      </div>
      
      <div class="form-group">
        <label for="content">内容</label>
        <div class="info-box">
          💡 提示：在内容中使用 <code>[[URL]]</code> 格式插入图片，例如：这是一段文字，这里有一张图片<code>[[http://example.com/image.jpg]]</code><br>
          ⚠️ SSRF测试：可以通过 <code>[[http://127.0.0.1:6127/?id=test]]</code> 来测试SSRF漏洞
        </div>
        <textarea 
          id="content" 
          v-model="form.content" 
          required 
          class="form-textarea"
          rows="15"
          placeholder="输入博客内容...&#10;&#10;可以使用 [[URL]] 格式插入图片，例如：&#10;这是一段文字，这里有一张图片 [[http://example.com/image.jpg]]，然后继续文字。"
        ></textarea>
        <div v-if="parsedImageUrls.length > 0" class="image-preview">
          <div class="preview-title">检测到的图片URL：</div>
          <div 
            v-for="(url, index) in parsedImageUrls" 
            :key="index"
            class="image-url-item"
          >
            {{ url }}
          </div>
        </div>
      </div>
      
      <div class="form-actions">
        <button type="submit" class="btn btn-primary" :disabled="submitting">
          {{ submitting ? '发布中...' : '发布博客' }}
        </button>
      </div>
    </form>
    
    <div v-if="success" class="success-message">
      ✅ 博客发布成功！<router-link to="/">查看博客列表</router-link>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()

const form = ref({
  title: '',
  content: ''
})

const submitting = ref(false)
const success = ref(false)

// 从内容中提取 [[url]] 格式的图片URL
const parsedImageUrls = computed(() => {
  const content = form.value.content
  const pattern = /\[\[([^\]]+)\]\]/g
  const matches: string[] = []
  let match
  while ((match = pattern.exec(content)) !== null) {
    matches.push(match[1])
  }
  return matches
})

const submitBlog = async () => {
  try {
    submitting.value = true
    success.value = false
    
    const blogData = {
      title: form.value.title,
      content: form.value.content
    }
    
    await axios.post('/api/blogs', blogData)
    
    success.value = true
    form.value = { title: '', content: '' }
    
    setTimeout(() => {
      router.push('/')
    }, 2000)
  } catch (error) {
    console.error('Failed to create blog:', error)
    alert('发布失败，请重试')
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.blog-create {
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

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(102, 126, 234, 0.3);
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-secondary {
  background: #f5f5f5;
  color: #666;
  border: 1px solid #ddd;
}

.btn-secondary:hover {
  background: #e9e9e9;
}

.blog-form {
  background: white;
  border-radius: 8px;
  padding: 2rem;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.form-group {
  margin-bottom: 1.5rem;
}

.form-group label {
  display: block;
  font-weight: 600;
  margin-bottom: 0.5rem;
  color: #333;
}

.form-input,
.form-textarea {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 1rem;
  font-family: inherit;
  transition: border-color 0.2s;
}

.form-input:focus,
.form-textarea:focus {
  outline: none;
  border-color: #667eea;
}

.form-textarea {
  resize: vertical;
  min-height: 150px;
}

.info-box {
  background: #fff3cd;
  border: 1px solid #ffc107;
  border-radius: 6px;
  padding: 0.75rem;
  margin-bottom: 0.5rem;
  font-size: 0.9rem;
  color: #856404;
  line-height: 1.6;
}

.info-box code {
  background: rgba(0, 0, 0, 0.1);
  padding: 0.2em 0.4em;
  border-radius: 3px;
  font-family: 'Courier New', monospace;
  font-size: 0.9em;
}

.image-preview {
  margin-top: 0.75rem;
  padding-top: 0.75rem;
  border-top: 1px solid #eee;
}

.preview-title {
  font-size: 0.875rem;
  font-weight: 600;
  color: #666;
  margin-bottom: 0.5rem;
}

.image-url-item {
  background: #f5f5f5;
  padding: 0.5rem;
  border-radius: 4px;
  font-size: 0.875rem;
  color: #666;
  word-break: break-all;
  margin-bottom: 0.25rem;
}

.form-actions {
  margin-top: 2rem;
  display: flex;
  justify-content: flex-end;
}

.success-message {
  margin-top: 1rem;
  padding: 1rem;
  background: #d4edda;
  border: 1px solid #c3e6cb;
  border-radius: 6px;
  color: #155724;
  text-align: center;
}

.success-message a {
  color: #155724;
  font-weight: 600;
  text-decoration: underline;
}
</style>

