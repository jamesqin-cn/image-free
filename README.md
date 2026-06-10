# Image Free — AI 图片生成器

凭空造物 · 免费 · 无需注册

基于 FastAPI + Agnes Image 2.1 Flash 的 AI 图片生成 Web 应用，支持提示词增强、多种画幅比例和自定义像素尺寸。

## 功能

- **AI 图片生成** — 调用 Agnes Image 2.1 Flash 模型生成高质量图片
- **提示词增强** — 使用文本模型自动扩写简短描述为详细画面描述
- **画幅比例** — 1:1 / 3:4 / 4:3 / 9:16 / 16:9 一键切换
- **自定义尺寸** — 输入宽 × 高的像素尺寸
- **暗色画廊 UI** — 深色美学界面，作品展示式图片预览
- **异步任务管理** — 内存 + SQLite 双层任务状态持久化

## 快速开始

```bash
# 一键启动（创建 venv、安装依赖、启动服务）
bash scripts/start.sh

# 或手动启动
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8003
```

访问 `http://localhost:8003`，填写 API Key 后即可开始使用。

```bash
# 停止服务
bash scripts/stop.sh
```

## 配置

复制 `.env.example` 为 `.env` 并填入你的 API Key：

```bash
cp .env.example .env
```

环境变量说明：

| 变量 | 默认值 | 说明 |
|---|---|---|
| `LLM_BASE_URL` | `https://apihub.agnes-ai.com/v1` | 大模型 API 地址 |
| `LLM_API_KEY` | *(必填)* | API 认证密钥 |
| `LLM_TEXT_MODEL` | `agnes-2.0-flash` | 文本增强模型 |
| `LLM_IMAGE_MODEL` | `agnes-image-2.1-flash` | 图片生成模型 |
| `APP_PORT` | `8003` | 服务端口 |

## 项目结构

```
image-free/
├── api/              # API 路由（image, video）
├── services/         # 业务服务层（Agnes 图片生成器）
├── tasks/            # 异步任务管理 + SQLite 持久化
├── static/           # 前端（HTML / CSS / JS）
├── config.py         # 配置加载与环境变量
├── main.py           # FastAPI 应用入口
├── models.py         # 数据模型
├── scripts/          # 启停脚本
└── requirements.txt  # 依赖
```

## 依赖

- fastapi + uvicorn
- aiohttp
- pydantic
- python-dotenv
- aiosqlite

## License

零限制 · 真正免费 · 无需注册
