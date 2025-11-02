# SSRF 漏洞演示项目

这是一个用于演示SSRF（Server-Side Request Forgery）漏洞的完整演示项目。

## 项目结构

```
ssrf_demo/
├── service/          # 后端服务
│   ├── blog.py      # 外网博客服务（包含SSRF漏洞）
│   ├── code.py      # 内网打卡码服务
│   └── blogs/       # 博客存储目录
└── frontend/        # Vue + TypeScript 前端
```

## 场景说明

1. **内网打卡系统** (`code.py`): 

   - 提供打卡码获取接口
   - 正常情况下只有内网机器才能访问

2. **外网博客系统** (`blog.py`):

   - 允许用户创建和查看技术博客
   - 支持图片URL解析功能
   - **SSRF漏洞点**: `/image` 接口未对URL进行验证，允许请求内网地址

3. **攻击方式**:
   - 在创建博客时，在图片URL字段输入内网打卡服务的地址
   - 前端会自动通过 `/api/image?url=...` 请求该URL
   - 后端会代理请求并返回响应内容
   - 从而实现从外网访问内网服务，获取打卡码

## 安装和运行

### 后端服务

```bash
cd service

# 安装依赖（如果使用poetry）
poetry install

# 启动内网打卡服务（终端1）
python code.py

# 启动外网博客服务（终端2）
python blog.py
```

### 前端服务

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```
访问 http://localhost:3000 查看前端界面


## 注意事项

⚠️ 此项目仅用于安全研究和教学目的，请勿用于非法用途。

