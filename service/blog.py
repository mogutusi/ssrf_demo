from fastapi import FastAPI, APIRouter
from fastapi.responses import JSONResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import SQLModel
from typing import List, Optional
import uvicorn
import httpx
import json
import os
import re
from datetime import datetime

blog_route = APIRouter()

# 博客数据模型
class BlogCreate(SQLModel):
    title: str
    content: str

class Blog(SQLModel):
    id: str
    title: str
    content: str
    image_urls: List[str] = []
    created_at: str

def extract_image_urls(content: str) -> List[str]:
    """
    从内容中提取 [[url]] 格式的图片URL
    例如：这是一段文字，这里有一张图片[[http://example.com/image.jpg]]
    """
    pattern = r'\[\[([^\]]+)\]\]'
    matches = re.findall(pattern, content)
    return matches

# 博客存储目录
BLOGS_DIR = "blogs"
os.makedirs(BLOGS_DIR, exist_ok=True)

@blog_route.get("/")
def read_root():
    return {"message": "SSRF Demo Blog Service"}

@blog_route.get("/blogs")
def get_blogs():
    """获取所有博客列表"""
    blogs = []
    if os.path.exists(BLOGS_DIR):
        for filename in os.listdir(BLOGS_DIR):
            if filename.endswith(".json"):
                filepath = os.path.join(BLOGS_DIR, filename)
                with open(filepath, "r", encoding="utf-8") as f:
                    blog_data = json.load(f)
                    blogs.append(blog_data)
    # 按创建时间倒序排列
    blogs.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    return {"blogs": blogs}

@blog_route.get("/blogs/{blog_id}")
def get_blog(blog_id: str):
    """获取单个博客详情"""
    filepath = os.path.join(BLOGS_DIR, f"{blog_id}.json")
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            blog_data = json.load(f)
            return blog_data
    return JSONResponse(status_code=404, content={"error": "Blog not found"})

@blog_route.post("/blogs")
def create_blog(blog: BlogCreate):
    """创建新博客"""
    import uuid
    blog_id = str(uuid.uuid4())
    
    # 从内容中提取图片URL
    image_urls = extract_image_urls(blog.content)
    
    blog_data = {
        "id": blog_id,
        "title": blog.title,
        "content": blog.content,
        "image_urls": image_urls,
        "created_at": datetime.now().isoformat()
    }
    
    filepath = os.path.join(BLOGS_DIR, f"{blog_id}.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(blog_data, f, ensure_ascii=False, indent=2)
    
    return blog_data

@blog_route.get("/image")
async def proxy_image(url: str):
    """
    SSRF漏洞点：图片代理接口
    这个接口会请求用户提供的URL并返回内容，没有对URL进行充分的验证和过滤
    攻击者可以通过这个接口访问内网服务（如打卡码服务）
    """
    try:
        # 漏洞：直接请求用户提供的URL，没有检查是否为内网地址
        async with httpx.AsyncClient(timeout=5.0, follow_redirects=True) as client:
            response = await client.get(url)
            content_type = response.headers.get("content-type", "application/octet-stream")
            
            # 如果是图片类型，确保正确设置content-type
            if not content_type.startswith("image/"):
                # 尝试根据URL或响应内容推断图片类型
                if content_type == "application/octet-stream" or not content_type:
                    # 检查响应内容的魔术字节来判断图片类型
                    content_bytes = response.content[:10]
                    if content_bytes.startswith(b'\xff\xd8\xff'):
                        content_type = "image/jpeg"
                    elif content_bytes.startswith(b'\x89PNG\r\n\x1a\n'):
                        content_type = "image/png"
                    elif content_bytes.startswith(b'GIF87a') or content_bytes.startswith(b'GIF89a'):
                        content_type = "image/gif"
                    elif content_bytes.startswith(b'RIFF') and b'WEBP' in content_bytes:
                        content_type = "image/webp"
            
            # 返回响应内容
            return Response(
                content=response.content,
                media_type=content_type,
                headers={
                    "X-Requested-URL": url,
                    "X-Status-Code": str(response.status_code),
                    "Cache-Control": "public, max-age=3600"
                }
            )
    except httpx.TimeoutException:
        return JSONResponse(
            status_code=504,
            content={"error": "Request timeout", "url": url}
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e), "url": url}
        )

blog_app = FastAPI(title="ssrf_demo_blog", description="ssrf demo blog")

# 添加CORS中间件，允许前端访问
blog_app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

blog_app.include_router(blog_route)

if __name__ == "__main__":
    uvicorn.run(blog_app, host="127.0.0.1", port=6126)