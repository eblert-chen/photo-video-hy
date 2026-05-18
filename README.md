# 华阳 AI 创作平台

AI 驱动的多媒体创作平台，支持 AI 对话、图像生成和视频生成。

## 项目结构

```
photo-video-hy/
├── frontend/                 # Next.js 前端界面
├── main-backend/             # FastAPI 主业务后端
├── gpu-inference-server/     # GPU 推理节点 (生图/生视频)
├── setup.bat                 # Windows 一键安装脚本
└── docker-compose.yml        # Docker 全栈部署
```

## 快速开始

### 前置要求

- **Python 3.11+** ([下载](https://www.python.org/downloads/))
- **Node.js 20+** ([下载](https://nodejs.org/))
- **PostgreSQL 16+** ([下载](https://www.postgresql.org/download/))
- **Redis 7+** ([下载](https://redis.io/download/))
- **Ollama**（LLM 对话）([下载](https://ollama.com/download))
- **NVIDIA GPU + CUDA 12.4+**（生图/生视频需要）

### 一键安装 (Windows)

```bash
setup.bat
```

### 手动安装

```bash
# 1. 主后端
cd main-backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env   # 编辑 .env 配置数据库等

# 2. GPU 推理服务 (需要 NVIDIA GPU)
cd gpu-inference-server
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env

# 3. 前端
cd frontend
npm install
```

### 启动服务

依次启动三个服务（每个在独立终端）：

```bash
# 终端 1: GPU 推理服务 (端口 5090)
cd gpu-inference-server
.venv\Scripts\activate
uvicorn server:app --host 0.0.0.0 --port 5090

# 终端 2: 主业务后端 (端口 8001)
cd main-backend
.venv\Scripts\activate
uvicorn app.main:app --host 0.0.0.0 --port 8001

# 终端 3: 前端界面 (端口 3000)
cd frontend
npm run dev
```

浏览器打开 **http://localhost:3000**

### Docker 部署 (需要 GPU)

```bash
docker-compose --profile gpu up -d
```

## 模型准备

### LLM 对话模型

```bash
ollama pull qwen2.5:14b
```

### 图像生成模型

将 HuggingFace Diffusers 格式的模型放到 `gpu-inference-server/models/flux/`:

```bash
huggingface-cli download black-forest-labs/FLUX.1-dev --local-dir ./models/flux
```

### 视频生成模型

将模型放到 `gpu-inference-server/models/wan2.1/`:

```bash
huggingface-cli download Wan-AI/Wan2.1-T2V-14B --local-dir ./models/wan2.1
```

## 验证 CUDA 环境

```bash
nvidia-smi
python -c "import torch; print(torch.cuda.is_available())"
# 必须输出: True
```

## 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `DATABASE_URL` | PostgreSQL 连接 | `postgresql+asyncpg://...` |
| `REDIS_URL` | Redis 连接 | `redis://localhost:6379/0` |
| `SECRET_KEY` | JWT 密钥 | 生产环境务必更换 |
| `API_KEY` | GPU 服务认证密钥 | 前后端需一致 |
| `OLLAMA_BASE_URL` | Ollama 地址 | `http://localhost:11434` |
| `GPU_SERVER_URL` | GPU 推理节点地址 | `http://localhost:5090` |
