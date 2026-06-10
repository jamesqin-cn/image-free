# CLAUDE.md

本项目的 AI 图片生成器 Web 应用，基于 FastAPI + Agnes Image 2.1 Flash。

## 项目结构

- `main.py` — FastAPI 应用入口，路由定义
- `config.py` — 配置加载（`.env`），环境变量访问
- `api/` — API 路由：`image.py`（图片生成）、`video.py`（视频生成）
- `services/` — 业务逻辑：`agnes.py`（图片生成器实现）、`base.py`（接口基类）、`factory.py`（工厂）
- `tasks/` — 异步任务管理 + SQLite 持久化
- `static/` — 前端页面（HTML / CSS / JS）

## 技术栈

- **框架**: FastAPI + uvicorn
- **HTTP**: aiohttp（异步 API 客户端）
- **数据库**: aiosqlite（SQLite 异步 ORM）
- **配置**: python-dotenv
- **API**: Agnes Image 2.1 Flash（图片生成）+ Agnes 2.0 Flash（文本增强）

## 关键约定

- 所有 API 响应格式：`{"code": 0, "message": "...", "data": ...}`，`code=0` 表示成功
- 任务状态使用内存缓存（`_task_cache`）+ SQLite 双层持久化
- 图片生成器通过 `services/agnes.py` 调用 OpenAI 兼容接口（`/images/generations`）
- 提示词增强通过 `/chat/completions` 调用文本模型
- 静态文件由 `app.mount("/static", ...)` 提供
- 使用 `certifi` 修复 macOS Python SSL 证书问题

## 启停

```bash
bash scripts/start.sh    # 创建 venv、安装依赖、启动服务（端口 8003）
bash scripts/stop.sh     # 停止服务
```
