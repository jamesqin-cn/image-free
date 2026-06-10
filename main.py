import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from config import load_config, is_configured
from log_config import logging  # noqa: F401 — 初始化日志

load_config()

app = FastAPI(title="Image Free", version="0.1.0")

from tasks.db import _init_db  # noqa: E402


@app.on_event("startup")
async def on_startup():
    await _init_db()

# 静态文件
app.mount("/static", StaticFiles(directory="static"), name="static")

# API 路由
from api import router as api_router  # noqa: E402
app.include_router(api_router, prefix="/api")


@app.get("/")
async def index():
    if not is_configured():
        return FileResponse("static/setup.html", media_type="text/html")
    return FileResponse("static/index.html", media_type="text/html")


@app.get("/setup")
async def setup_page():
    """配置页面"""
    return FileResponse("static/setup.html", media_type="text/html")


@app.post("/api/setup")
async def save_setup(data: dict):
    """保存配置"""
    from pathlib import Path
    from dotenv import set_key

    env_path = Path(__file__).parent / ".env"
    for key, value in data.items():
        set_key(str(env_path), key, str(value))
        os.environ[key] = str(value)

    return {"code": 0, "message": "配置已保存", "data": None}


@app.get("/api/config")
async def get_config_status():
    from models import ApiResponse
    return {"code": 0, "message": "ok", "data": {"configured": is_configured()}}


@app.get("/api/task/{task_id}")
async def get_task_status(task_id: str):
    from tasks.background_tasks import get_task

    task = get_task(task_id)
    if not task:
        return {"code": 1, "message": "任务不存在", "data": {
            "task_id": task_id, "status": "failed", "error": "任务不存在"}}

    return {"code": 0, "message": "ok", "data": {
        "task_id": task["task_id"],
        "status": task["status"],
        "image_url": task.get("image_url"),
        "error": task.get("error"),
    }}


@app.post("/api/enhance-prompt")
async def enhance_prompt(req: dict):
    """增强提示词"""
    prompt = req.get("prompt", "").strip()
    if not prompt:
        return {"code": 1, "message": "请输入提示词", "data": None}

    try:
        from services.agnes import enhance_prompt as _enhance
        result = await _enhance(prompt)
        return {"code": 0, "message": "ok", "data": {"prompt": result}}
    except Exception as e:
        return {"code": 1, "message": str(e) or "增强失败", "data": None}
